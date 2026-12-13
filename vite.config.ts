import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import path from 'path';
import fs from 'fs';
import {defineConfig, type Plugin} from 'vite';

function scanBgmDirectory(rootDir: string) {
  const subfolders: Record<'calm' | 'upbeat' | 'instrumental', any[]> = {
    calm: [],
    upbeat: [],
    instrumental: []
  };
  const seen = new Set<string>();

  const folderMappings: Array<{ key: 'calm' | 'upbeat' | 'instrumental'; label: string; aliases: string[] }> = [
    { key: 'calm', label: '1. calm', aliases: ['1. calm', 'calm', '1_calm', '1-calm', '1.calm'] },
    { key: 'upbeat', label: '2. upbeat', aliases: ['2. upbeat', 'upbeat', '2_upbeat', '2-upbeat', '2.upbeat'] },
    { key: 'instrumental', label: '3. instrumental', aliases: ['3. instrumental', 'instrumental', '3_instrumental', '3-instrumental', '3.instrumental'] }
  ];

  const baseCandidates = [
    path.join(rootDir, 'bgm'),
    path.join(rootDir, 'public', 'bgm'),
    path.join(rootDir, 'music'),
    path.join(rootDir, 'audio')
  ];

  for (const baseDir of baseCandidates) {
    if (!fs.existsSync(baseDir)) continue;
    let entries: string[] = [];
    try {
      entries = fs.readdirSync(baseDir);
    } catch {
      continue;
    }

    for (const map of folderMappings) {
      for (const entry of entries) {
        const lowerEntry = entry.trim().toLowerCase();
        const isMatch = map.aliases.includes(lowerEntry) || lowerEntry.includes(map.key);
        if (!isMatch) continue;
        const subDirPath = path.join(baseDir, entry);
        try {
          if (!fs.statSync(subDirPath).isDirectory()) continue;
          const files = fs.readdirSync(subDirPath);
          for (const file of files) {
            // Strictly accept only .flac and .mp3 files
            const extMatch = file.match(/\.(flac|mp3)$/i);
            if (!extMatch) continue;
            const dedupeKey = `${map.key}::${file.toLowerCase()}`;
            if (seen.has(dedupeKey)) continue;
            seen.add(dedupeKey);
            const fullPath = path.join(subDirPath, file);
            const stat = fs.statSync(fullPath);
            const ext = extMatch[1].toLowerCase();
            subfolders[map.key].push({
              id: `${map.key}_${file.replace(/[^a-zA-Z0-9]/g, '_').toLowerCase()}`,
              title: file.replace(/\.(flac|mp3)$/i, '').replace(/[_-]+/g, ' '),
              filename: file,
              subfolder: map.key,
              subfolderLabel: map.label,
              ext: `.${ext}`,
              format: ext.toUpperCase(),
              url: `/bgm/${map.key}/${encodeURIComponent(file)}`,
              duration: 16,
              sizeBytes: stat.size,
              diskPath: fullPath
            });
          }
        } catch {
          // ignore unreadable subfolder
        }
      }
    }
  }

  return {
    rootFolder: 'bgm',
    acceptedExtensions: ['.flac', '.mp3'],
    subfolders
  };
}

function serveRootJsonDatasets(): Plugin {
  return {
    name: 'serve-root-json-datasets',
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const rawUrl = req.url ? req.url.split('?')[0] : '';
        const url = decodeURIComponent(rawUrl);

        if (url === '/api/bgm/list' || url === '/bgm_manifest.json' || url === '/data/bgm_manifest.json') {
          const manifest = scanBgmDirectory(process.cwd());
          res.setHeader('Content-Type', 'application/json; charset=utf-8');
          res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate');
          res.end(JSON.stringify(manifest, null, 2));
          return;
        }

        const bgmAudioMatch = url.match(/^\/bgm\/([^/]+)\/([^/]+\.(?:flac|mp3))$/i);
        if (bgmAudioMatch) {
          const folderRaw = bgmAudioMatch[1].trim().toLowerCase();
          const fileName = bgmAudioMatch[2];
          const cat = folderRaw.includes('calm') ? 'calm' : folderRaw.includes('upbeat') ? 'upbeat' : folderRaw.includes('instrumental') ? 'instrumental' : folderRaw;
          const numbered = cat === 'calm' ? '1. calm' : cat === 'upbeat' ? '2. upbeat' : '3. instrumental';
          const candidatePaths = [
            path.resolve(process.cwd(), 'bgm', folderRaw, fileName),
            path.resolve(process.cwd(), 'bgm', cat, fileName),
            path.resolve(process.cwd(), 'bgm', numbered, fileName),
            path.resolve(process.cwd(), 'public', 'bgm', cat, fileName),
            path.resolve(process.cwd(), 'public', 'bgm', numbered, fileName)
          ];
          for (const candidate of candidatePaths) {
            if (fs.existsSync(candidate) && fs.statSync(candidate).isFile()) {
              const isFlac = fileName.toLowerCase().endsWith('.flac');
              res.setHeader('Content-Type', isFlac ? 'audio/flac' : 'audio/mpeg');
              res.setHeader('Accept-Ranges', 'bytes');
              return fs.createReadStream(candidate).pipe(res);
            }
          }
        }

        if (url.startsWith('/__nimas_fs/')) {
          const isWin = process.platform === 'win32';
          const defaultFolder = isWin ? 'C:\\NimasArcadeSaveFiles' : path.resolve(process.cwd(), 'NimasArcadeSaveFiles');
          const configPtrFile = path.resolve(process.cwd(), '.nimas_assigned_folder.txt');
          const getAssignedFolder = () => {
            try {
              if (fs.existsSync(configPtrFile)) {
                const custom = fs.readFileSync(configPtrFile, 'utf-8').trim();
                if (custom) return custom;
              }
            } catch {}
            return defaultFolder;
          };
          const ensureFolder = (dirPath: string) => {
            try {
              if (!fs.existsSync(dirPath)) {
                fs.mkdirSync(dirPath, { recursive: true });
              }
              return true;
            } catch {
              return false;
            }
          };
          const listSavedFiles = (dirPath: string) => {
            ensureFolder(dirPath);
            try {
              const entries = fs.readdirSync(dirPath);
              const result: Array<{ name: string; size: number; modified: string }> = [];
              for (const name of entries) {
                if (!/\.(json|csv)$/i.test(name) || name.startsWith('.')) continue;
                const fp = path.join(dirPath, name);
                try {
                  const st = fs.statSync(fp);
                  if (st.isFile()) {
                    result.push({
                      name,
                      size: st.size,
                      modified: st.mtime.toISOString().replace('T', ' ').substring(0, 19),
                    });
                  }
                } catch {}
              }
              result.sort((a, b) => b.modified.localeCompare(a.modified));
              return result;
            } catch {
              return [];
            }
          };

          res.setHeader('Content-Type', 'application/json; charset=utf-8');
          res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate');

          if (url === '/__nimas_fs/status') {
            const folderPath = getAssignedFolder();
            const files = listSavedFiles(folderPath);
            res.end(JSON.stringify({ ok: true, folderPath, files }));
            return;
          }

          if (url === '/__nimas_fs/read') {
            const qIdx = req.url ? req.url.indexOf('?') : -1;
            const params = new URLSearchParams(qIdx >= 0 && req.url ? req.url.substring(qIdx + 1) : '');
            const rawName = params.get('name') || '';
            const safeName = path.basename(rawName);
            const folderPath = getAssignedFolder();
            const fullPath = path.join(folderPath, safeName);
            if (!safeName || !fs.existsSync(fullPath)) {
              res.statusCode = 404;
              res.end(JSON.stringify({ ok: false, error: 'File not found in assigned folder' }));
              return;
            }
            const content = fs.readFileSync(fullPath, 'utf-8');
            res.end(JSON.stringify({ ok: true, name: safeName, folderPath, content }));
            return;
          }

          if (url === '/__nimas_fs/delete' && req.method === 'POST') {
            let body = '';
            req.on('data', chunk => { body += chunk; });
            req.on('end', () => {
              try {
                const payload = JSON.parse(body || '{}');
                const safeName = path.basename(String(payload.name || ''));
                const folderPath = getAssignedFolder();
                const fullPath = path.join(folderPath, safeName);
                if (safeName && fs.existsSync(fullPath)) {
                  fs.unlinkSync(fullPath);
                }
                res.end(JSON.stringify({ ok: true, folderPath, files: listSavedFiles(folderPath) }));
              } catch (e: any) {
                res.statusCode = 400;
                res.end(JSON.stringify({ ok: false, error: e?.message || 'Delete failed' }));
              }
            });
            return;
          }

          if (url === '/__nimas_fs/set-folder' && req.method === 'POST') {
            let body = '';
            req.on('data', chunk => { body += chunk; });
            req.on('end', () => {
              try {
                const payload = JSON.parse(body || '{}');
                let nextFolder = String(payload.folderPath || '').trim();
                if (!nextFolder) nextFolder = defaultFolder;
                if (!ensureFolder(nextFolder)) {
                  res.statusCode = 400;
                  res.end(JSON.stringify({ ok: false, error: 'Could not create or access directory: ' + nextFolder }));
                  return;
                }
                fs.writeFileSync(configPtrFile, nextFolder, 'utf-8');
                res.end(JSON.stringify({ ok: true, folderPath: nextFolder, files: listSavedFiles(nextFolder) }));
              } catch (e: any) {
                res.statusCode = 400;
                res.end(JSON.stringify({ ok: false, error: e?.message || 'Invalid folder payload' }));
              }
            });
            return;
          }

          if (url === '/__nimas_fs/save' && req.method === 'POST') {
            let body = '';
            req.on('data', chunk => { body += chunk; });
            req.on('end', () => {
              try {
                const payload = JSON.parse(body || '{}');
                const customFolder = String(payload.folderPath || '').trim();
                const folderPath = customFolder || getAssignedFolder();
                if (!ensureFolder(folderPath)) {
                  res.statusCode = 500;
                  res.end(JSON.stringify({ ok: false, error: 'Cannot write to folder: ' + folderPath }));
                  return;
                }
                const filesToWrite = Array.isArray(payload.files) ? payload.files : [];
                const written: string[] = [];
                for (const f of filesToWrite) {
                  if (!f || !f.name) continue;
                  const safeName = path.basename(String(f.name)).replace(/[<>:"/\\|?*]/g, '_');
                  if (!safeName) continue;
                  const targetPath = path.join(folderPath, safeName);
                  fs.writeFileSync(targetPath, typeof f.content === 'string' ? f.content : JSON.stringify(f.content, null, 2), 'utf-8');
                  written.push(safeName);
                }
                res.end(JSON.stringify({
                  ok: true,
                  folderPath,
                  written,
                  files: listSavedFiles(folderPath),
                }));
              } catch (e: any) {
                res.statusCode = 500;
                res.end(JSON.stringify({ ok: false, error: e?.message || 'Save failed' }));
              }
            });
            return;
          }
        }

        const match = url.match(/^\/(?:data\/)?([a-zA-Z0-9_\-]+\.json)$/);
        if (match) {
          const filename = match[1];
          const rootPath = path.resolve(process.cwd(), filename);
          if (fs.existsSync(rootPath)) {
            res.setHeader('Content-Type', 'application/json; charset=utf-8');
            res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate');
            return fs.createReadStream(rootPath).pipe(res);
          }
        }
        next();
      });
    },
    generateBundle() {
      const jsonFiles = [
        'vocab_bank.json',
        'pytest_questions.json',
        'arena_bank.json',
        'bamboozle_tiles.json',
        'piq_items.json',
        'syntax_questions.json',
        'meteor_targets.json',
        'wheel_sectors.json',
        'classroom_profiles.json',
        'codebreaker_puzzles.json',
        'bgm_manifest.json'
      ];
      for (const file of jsonFiles) {
        const srcPath = path.resolve(process.cwd(), file);
        if (fs.existsSync(srcPath)) {
          const content = fs.readFileSync(srcPath, 'utf-8');
          this.emitFile({
            type: 'asset',
            fileName: file,
            source: content
          });
          this.emitFile({
            type: 'asset',
            fileName: `data/${file}`,
            source: content
          });
        }
      }
    }
  };
}

export default defineConfig(() => {
  return {
    base: './',
    plugins: [react(), tailwindcss(), serveRootJsonDatasets()],
    resolve: {
      alias: {
        '@': path.resolve(process.cwd(), '.'),
      },
    },
    server: {
      // HMR is disabled in AI Studio via DISABLE_HMR env var.
      // Do not modify—file watching is disabled to prevent flickering during agent edits.
      hmr: process.env.DISABLE_HMR !== 'true',
      // Disable file watching when DISABLE_HMR is true to save CPU during agent edits.
      watch: process.env.DISABLE_HMR === 'true' ? null : {},
    },
  };
});

