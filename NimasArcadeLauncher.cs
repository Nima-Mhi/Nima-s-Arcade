using System;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Diagnostics;
using System.Reflection;
using System.Collections.Generic;
using System.IO.Compression;

class NimasArcadeApp
{
    static string rootDir;
    static int port;
    static Dictionary<string, byte[]> embeddedFiles = new Dictionary<string, byte[]>(StringComparer.OrdinalIgnoreCase);
    static bool hasEmbeddedArchive = false;

    static long lastHeartbeatTicks = DateTime.UtcNow.Ticks;
    static volatile bool clientConnectedOnce = false;

    static string defaultSaveFolder = @"C:\NimasArcadeSaveFiles";
    static string folderConfigPtrPath = @"C:\NimasArcadeSaveFiles\.nimas_assigned_folder.txt";

    static Dictionary<string, string> mimeTypes = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
    {
        { ".html",  "text/html; charset=utf-8" },
        { ".js",    "application/javascript; charset=utf-8" },
        { ".mjs",   "application/javascript; charset=utf-8" },
        { ".tsx",   "application/javascript; charset=utf-8" },
        { ".ts",    "application/javascript; charset=utf-8" },
        { ".css",   "text/css; charset=utf-8" },
        { ".json",  "application/json; charset=utf-8" },
        { ".wasm",  "application/wasm" },
        { ".svg",   "image/svg+xml" },
        { ".png",   "image/png" },
        { ".jpg",   "image/jpeg" },
        { ".jpeg",  "image/jpeg" },
        { ".gif",   "image/gif" },
        { ".ico",   "image/x-icon" },
        { ".woff",  "font/woff" },
        { ".woff2", "font/woff2" },
        { ".ttf",   "font/ttf" },
        { ".flac",  "audio/flac" },
        { ".mp3",   "audio/mpeg" },
        { ".wav",   "audio/wav" },
        { ".ogg",   "audio/ogg" }
    };

    [STAThread]
    static void Main(string[] args)
    {
        try
        {
            Directory.CreateDirectory(defaultSaveFolder);
        }
        catch { }

        LoadEmbeddedArchive();

        string baseDir = AppDomain.CurrentDomain.BaseDirectory;
        string distIndex = Path.Combine(baseDir, "dist", "index.html");
        string distAssets = Path.Combine(baseDir, "dist", "assets");
        if (File.Exists(distIndex) && Directory.Exists(distAssets))
        {
            rootDir = Path.Combine(baseDir, "dist");
        }
        else
        {
            rootDir = baseDir;
        }

        // Bind to a deterministic fixed port (45820..45835) so browser localStorage & IndexedDB never reset between launches!
        TcpListener listener = null;
        int[] candidatePorts = new int[] { 45820, 45821, 45822, 45823, 45824, 45825, 0 };
        for (int i = 0; i < candidatePorts.Length; i++)
        {
            try
            {
                TcpListener candidate = new TcpListener(IPAddress.Loopback, candidatePorts[i]);
                candidate.Start();
                listener = candidate;
                port = ((IPEndPoint)listener.LocalEndpoint).Port;
                break;
            }
            catch { }
        }

        if (listener == null) return;

        Thread serverThread = new Thread(delegate()
        {
            while (true)
            {
                try
                {
                    TcpClient client = listener.AcceptTcpClient();
                    ThreadPool.QueueUserWorkItem(new WaitCallback(HandleClient), client);
                }
                catch
                {
                    break;
                }
            }
        });
        serverThread.IsBackground = true;
        serverThread.Start();

        string url = "http://127.0.0.1:" + port + "/index.html";
        Interlocked.Exchange(ref lastHeartbeatTicks, DateTime.UtcNow.Ticks);
        Process browserProc = LaunchAppWindow(url);

        // Watchdog loop: terminates NimasArcade.exe automatically as soon as the app window closes!
        DateTime startTime = DateTime.UtcNow;
        while (true)
        {
            Thread.Sleep(800);

            if (clientConnectedOnce)
            {
                long lastTicks = Interlocked.Read(ref lastHeartbeatTicks);
                double idleSec = (DateTime.UtcNow - new DateTime(lastTicks, DateTimeKind.Utc)).TotalSeconds;
                if (idleSec > 4.5)
                {
                    Environment.Exit(0);
                }
            }
            else
            {
                if ((DateTime.UtcNow - startTime).TotalSeconds > 25.0)
                {
                    if (browserProc == null || browserProc.HasExited)
                    {
                        Environment.Exit(0);
                    }
                }
            }
        }
    }

    static string GetAssignedFolder()
    {
        try
        {
            if (File.Exists(folderConfigPtrPath))
            {
                string custom = File.ReadAllText(folderConfigPtrPath, Encoding.UTF8).Trim();
                if (!string.IsNullOrEmpty(custom))
                {
                    Directory.CreateDirectory(custom);
                    return custom;
                }
            }
        }
        catch { }

        try
        {
            Directory.CreateDirectory(defaultSaveFolder);
            return defaultSaveFolder;
        }
        catch
        {
            string docs = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments), "NimasArcadeSaveFiles");
            try { Directory.CreateDirectory(docs); } catch { }
            return docs;
        }
    }

    static bool SetAssignedFolder(string newFolder)
    {
        try
        {
            if (string.IsNullOrEmpty(newFolder)) newFolder = defaultSaveFolder;
            Directory.CreateDirectory(newFolder);
            Directory.CreateDirectory(defaultSaveFolder);
            File.WriteAllText(folderConfigPtrPath, newFolder, Encoding.UTF8);
            return true;
        }
        catch
        {
            return false;
        }
    }

    static string EscapeJsonString(string s)
    {
        if (s == null) return "";
        StringBuilder sb = new StringBuilder(s.Length + 16);
        for (int i = 0; i < s.Length; i++)
        {
            char c = s[i];
            if (c == '\\') sb.Append("\\\\");
            else if (c == '\"') sb.Append("\\\"");
            else if (c == '\r') sb.Append("\\r");
            else if (c == '\n') sb.Append("\\n");
            else if (c == '\t') sb.Append("\\t");
            else if (c < 32) sb.AppendFormat("\\u{0:x4}", (int)c);
            else sb.Append(c);
        }
        return sb.ToString();
    }

    static string BuildFilesJsonArray(string folderPath)
    {
        StringBuilder sb = new StringBuilder();
        sb.Append("[");
        try
        {
            if (Directory.Exists(folderPath))
            {
                DirectoryInfo di = new DirectoryInfo(folderPath);
                FileInfo[] files = di.GetFiles();
                Array.Sort(files, delegate(FileInfo a, FileInfo b) { return b.LastWriteTimeUtc.CompareTo(a.LastWriteTimeUtc); });
                bool first = true;
                for (int i = 0; i < files.Length; i++)
                {
                    FileInfo fi = files[i];
                    if (fi.Name.StartsWith(".")) continue;
                    string ext = fi.Extension.ToLowerInvariant();
                    if (ext != ".json" && ext != ".csv") continue;
                    if (!first) sb.Append(",");
                    first = false;
                    sb.Append("{\"name\":\"");
                    sb.Append(EscapeJsonString(fi.Name));
                    sb.Append("\",\"size\":");
                    sb.Append(fi.Length);
                    sb.Append(",\"modified\":\"");
                    sb.Append(EscapeJsonString(fi.LastWriteTime.ToString("yyyy-MM-dd HH:mm:ss")));
                    sb.Append("\"}");
                }
            }
        }
        catch { }
        sb.Append("]");
        return sb.ToString();
    }

    static string ExtractJsonStringField(string json, string fieldName, int startFrom)
    {
        if (string.IsNullOrEmpty(json)) return null;
        string pattern = "\"" + fieldName + "\"";
        int idx = json.IndexOf(pattern, startFrom, StringComparison.OrdinalIgnoreCase);
        if (idx < 0) return null;
        int colon = json.IndexOf(':', idx + pattern.Length);
        if (colon < 0) return null;
        int qStart = json.IndexOf('\"', colon + 1);
        if (qStart < 0) return null;
        StringBuilder sb = new StringBuilder();
        for (int i = qStart + 1; i < json.Length; i++)
        {
            char c = json[i];
            if (c == '\\' && i + 1 < json.Length)
            {
                char next = json[++i];
                if (next == 'n') sb.Append('\n');
                else if (next == 'r') sb.Append('\r');
                else if (next == 't') sb.Append('\t');
                else if (next == '\"') sb.Append('\"');
                else if (next == '\\') sb.Append('\\');
                else if (next == '/') sb.Append('/');
                else if (next == 'u' && i + 4 < json.Length)
                {
                    string hex = json.Substring(i + 1, 4);
                    int code;
                    if (int.TryParse(hex, System.Globalization.NumberStyles.HexNumber, null, out code))
                    {
                        sb.Append((char)code);
                        i += 4;
                    }
                }
                else sb.Append(next);
            }
            else if (c == '\"')
            {
                return sb.ToString();
            }
            else
            {
                sb.Append(c);
            }
        }
        return null;
    }

    static void LoadEmbeddedArchive()
    {
        try
        {
            Assembly asm = Assembly.GetExecutingAssembly();
            using (Stream resStream = asm.GetManifestResourceStream("NimasArcadeData"))
            {
                if (resStream == null) return;
                using (ZipArchive archive = new ZipArchive(resStream, ZipArchiveMode.Read))
                {
                    foreach (ZipArchiveEntry entry in archive.Entries)
                    {
                        if (string.IsNullOrEmpty(entry.Name)) continue;
                        string key = "/" + entry.FullName.Replace('\\', '/').TrimStart('/');
                        using (Stream entryStream = entry.Open())
                        using (MemoryStream ms = new MemoryStream())
                        {
                            entryStream.CopyTo(ms);
                            embeddedFiles[key] = ms.ToArray();
                        }
                    }
                }
                hasEmbeddedArchive = embeddedFiles.Count > 0;
            }
        }
        catch { }
    }

    static byte[] InjectStandaloneRuntimeIntoHtml(byte[] htmlBytes)
    {
        try
        {
            string html = Encoding.UTF8.GetString(htmlBytes);
            string injection = @"
<link rel=""stylesheet"" href=""/js/space3d-bundle.css"">
<script>
(function() {
  function sendPing() {
    try { fetch('/__nimas_heartbeat', { method: 'GET', cache: 'no-store', keepalive: true }).catch(function(){}); } catch(e) {}
  }
  sendPing();
  setInterval(sendPing, 1200);
  window.addEventListener('pagehide', function() {
    try {
      if (navigator.sendBeacon) { navigator.sendBeacon('/__nimas_exit'); }
      else { fetch('/__nimas_exit', { method: 'POST', keepalive: true }).catch(function(){}); }
    } catch(e) {}
  });
})();
</script>";
            int headClose = html.IndexOf("</head>", StringComparison.OrdinalIgnoreCase);
            if (headClose >= 0)
            {
                html = html.Substring(0, headClose) + injection + "\n" + html.Substring(headClose);
            }
            else
            {
                html = html + injection;
            }
            return Encoding.UTF8.GetBytes(html);
        }
        catch
        {
            return htmlBytes;
        }
    }

    static byte[] ResolveEmbeddedBytes(string rawPath)
    {
        if (!hasEmbeddedArchive) return null;

        if (rawPath == "/" || string.IsNullOrEmpty(rawPath))
        {
            rawPath = "/index.html";
        }

        string norm = "/" + rawPath.Replace('\\', '/').TrimStart('/');
        byte[] data;

        // 1. Zero-NPM fallback for /src/main.tsx -> pre-compiled Three.js + Rust WASM 3D bundle
        if (norm.Equals("/src/main.tsx", StringComparison.OrdinalIgnoreCase))
        {
            if (embeddedFiles.TryGetValue("/public/js/space3d-bundle.js", out data)) return data;
            if (embeddedFiles.TryGetValue("/js/space3d-bundle.js", out data)) return data;
        }

        // 2. Direct match (e.g. /index.html, /vocab_bank.json, /js/skulpt.min.js)
        if (embeddedFiles.TryGetValue(norm, out data)) return data;

        // 3. Inside /public/... (e.g. /js/skulpt.min.js -> /public/js/skulpt.min.js, /wasm/space_physics.wasm -> /public/wasm/space_physics.wasm)
        if (embeddedFiles.TryGetValue("/public" + norm, out data)) return data;

        // 4. Strip /data/ prefix if requested as /data/vocab_bank.json
        if (norm.StartsWith("/data/", StringComparison.OrdinalIgnoreCase))
        {
            string stripped = norm.Substring(5);
            if (embeddedFiles.TryGetValue(stripped, out data)) return data;
            if (embeddedFiles.TryGetValue("/public/data" + stripped, out data)) return data;
        }

        // 5. Fallback by filename inside /public/assets or /public/fonts
        string fileNameOnly = Path.GetFileName(norm);
        if (!string.IsNullOrEmpty(fileNameOnly))
        {
            if (embeddedFiles.TryGetValue("/public/fonts/" + fileNameOnly, out data)) return data;
            if (embeddedFiles.TryGetValue("/public/js/" + fileNameOnly, out data)) return data;
            if (embeddedFiles.TryGetValue("/public/wasm/" + fileNameOnly, out data)) return data;
        }

        return null;
    }

    static Process LaunchAppWindow(string url)
    {
        string[] candidates = new string[]
        {
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "Microsoft\\Edge\\Application\\msedge.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "Microsoft\\Edge\\Application\\msedge.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles), "Google\\Chrome\\Application\\chrome.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86), "Google\\Chrome\\Application\\chrome.exe"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Google\\Chrome\\Application\\chrome.exe")
        };

        string userProfileDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "NimasArcade_BrowserProfile");
        try { Directory.CreateDirectory(userProfileDir); } catch { userProfileDir = Path.Combine(Path.GetTempPath(), "NimasArcade_AppProfile"); }

        for (int i = 0; i < candidates.Length; i++)
        {
            string exe = candidates[i];
            if (!string.IsNullOrEmpty(exe) && File.Exists(exe))
            {
                try
                {
                    ProcessStartInfo psi = new ProcessStartInfo();
                    psi.FileName = exe;
                    psi.Arguments = "--app=" + url + " --user-data-dir=\"" + userProfileDir + "\" --no-first-run --no-default-browser-check --start-maximized --autoplay-policy=no-user-gesture-required";
                    psi.UseShellExecute = false;
                    return Process.Start(psi);
                }
                catch { }
            }
        }

        try
        {
            ProcessStartInfo fallback = new ProcessStartInfo(url);
            fallback.UseShellExecute = true;
            return Process.Start(fallback);
        }
        catch
        {
            return null;
        }
    }

    static string ResolveLocalFile(string rawPath)
    {
        if (rawPath == "/" || string.IsNullOrEmpty(rawPath))
        {
            rawPath = "/index.html";
        }

        if (rawPath.Equals("/src/main.tsx", StringComparison.OrdinalIgnoreCase))
        {
            string prebuilt = Path.Combine(rootDir, "public", "js", "space3d-bundle.js");
            if (File.Exists(prebuilt)) return prebuilt;
            string prebuiltDirect = Path.Combine(rootDir, "js", "space3d-bundle.js");
            if (File.Exists(prebuiltDirect)) return prebuiltDirect;
            return null;
        }

        string relPath = rawPath.TrimStart('/').Replace('/', Path.DirectorySeparatorChar);
        string candidate1 = Path.GetFullPath(Path.Combine(rootDir, relPath));
        if (File.Exists(candidate1)) return candidate1;

        string candidate2 = Path.GetFullPath(Path.Combine(rootDir, "public", relPath));
        if (File.Exists(candidate2)) return candidate2;

        if (rawPath.StartsWith("/data/", StringComparison.OrdinalIgnoreCase))
        {
            string stripped = rawPath.Substring(6).Replace('/', Path.DirectorySeparatorChar);
            string candidate3 = Path.GetFullPath(Path.Combine(rootDir, stripped));
            if (File.Exists(candidate3)) return candidate3;
            string candidate4 = Path.GetFullPath(Path.Combine(rootDir, "public", "data", stripped));
            if (File.Exists(candidate4)) return candidate4;
        }

        return null;
    }

    static string GetMimeForPath(string path)
    {
        if (path.Equals("/src/main.tsx", StringComparison.OrdinalIgnoreCase))
        {
            return "application/javascript; charset=utf-8";
        }
        string ext = Path.GetExtension(path);
        string mime;
        if (!string.IsNullOrEmpty(ext) && mimeTypes.TryGetValue(ext, out mime))
        {
            return mime;
        }
        return "application/octet-stream";
    }

    // Properly drains ALL HTTP request headers (and any POST body) so Windows TCP stack NEVER sends RST (ERR_CONNECTION_RESET)!
    static string ReadHeadersAndOptionalBody(NetworkStream stream)
    {
        List<byte> headerBuf = new List<byte>();
        int b;
        while ((b = stream.ReadByte()) != -1)
        {
            headerBuf.Add((byte)b);
            int count = headerBuf.Count;
            if (count >= 4 &&
                headerBuf[count - 4] == '\r' &&
                headerBuf[count - 3] == '\n' &&
                headerBuf[count - 2] == '\r' &&
                headerBuf[count - 1] == '\n')
            {
                break;
            }
            if (count >= 2 &&
                headerBuf[count - 2] == '\n' &&
                headerBuf[count - 1] == '\n')
            {
                break;
            }
            if (count > 65536) break;
        }
        string headers = Encoding.ASCII.GetString(headerBuf.ToArray());
        int contentLength = 0;
        string[] lines = headers.Split(new string[] { "\r\n", "\n" }, StringSplitOptions.RemoveEmptyEntries);
        for (int i = 0; i < lines.Length; i++)
        {
            if (lines[i].StartsWith("Content-Length:", StringComparison.OrdinalIgnoreCase))
            {
                string val = lines[i].Substring(15).Trim();
                int.TryParse(val, out contentLength);
            }
        }
        if (contentLength <= 0) return "";
        byte[] bodyBytes = new byte[contentLength];
        int readTotal = 0;
        while (readTotal < contentLength)
        {
            int r = stream.Read(bodyBytes, readTotal, contentLength - readTotal);
            if (r <= 0) break;
            readTotal += r;
        }
        return Encoding.UTF8.GetString(bodyBytes, 0, readTotal);
    }

    static void SendBytesResponse(NetworkStream stream, string status, string contentType, byte[] body)
    {
        WriteHeader(stream, status, contentType, body.Length);
        int offset = 0;
        int chunkSize = 65536;
        while (offset < body.Length)
        {
            int toWrite = Math.Min(chunkSize, body.Length - offset);
            stream.Write(body, offset, toWrite);
            offset += toWrite;
        }
        stream.Flush();
    }

    static void SendJsonResponse(NetworkStream stream, string status, string json)
    {
        byte[] bytes = Encoding.UTF8.GetBytes(json);
        SendBytesResponse(stream, status, "application/json; charset=utf-8", bytes);
    }

    static void HandleClient(object obj)
    {
        TcpClient client = (TcpClient)obj;
        try
        {
            client.NoDelay = true;
            client.SendBufferSize = 262144;
            client.SendTimeout = 15000;
            client.ReceiveTimeout = 15000;

            using (NetworkStream stream = client.GetStream())
            {
                // 1. Read request line
                List<byte> lineBuf = new List<byte>();
                int ch;
                while ((ch = stream.ReadByte()) != -1)
                {
                    if (ch == '\n') break;
                    if (ch != '\r') lineBuf.Add((byte)ch);
                    if (lineBuf.Count > 8192) break;
                }
                if (lineBuf.Count == 0) return;

                string requestLine = Encoding.ASCII.GetString(lineBuf.ToArray());
                string[] parts = requestLine.Split(' ');
                if (parts.Length < 2) return;

                // 2. Always drain the full HTTP request headers + optional POST body BEFORE sending response!
                string bodyStr = ReadHeadersAndOptionalBody(stream);

                string method = parts[0].ToUpperInvariant();
                string fullUrl = parts[1];
                int qIndex = fullUrl.IndexOf('?');
                string rawUrl = qIndex >= 0 ? fullUrl.Substring(0, qIndex) : fullUrl;
                string queryString = qIndex >= 0 ? fullUrl.Substring(qIndex + 1) : "";
                string rawPath = Uri.UnescapeDataString(rawUrl);

                // Heartbeat & Window Close lifecycle endpoints
                if (rawPath.Equals("/__nimas_heartbeat", StringComparison.OrdinalIgnoreCase))
                {
                    clientConnectedOnce = true;
                    Interlocked.Exchange(ref lastHeartbeatTicks, DateTime.UtcNow.Ticks);
                    byte[] ok = Encoding.UTF8.GetBytes("OK");
                    SendBytesResponse(stream, "200 OK", "text/plain", ok);
                    return;
                }

                if (rawPath.Equals("/__nimas_exit", StringComparison.OrdinalIgnoreCase))
                {
                    byte[] bye = Encoding.UTF8.GetBytes("BYE");
                    SendBytesResponse(stream, "200 OK", "text/plain", bye);
                    Interlocked.Exchange(ref lastHeartbeatTicks, DateTime.UtcNow.AddSeconds(-3.6).Ticks);
                    return;
                }

                // Native Assigned Folder Filesystem Endpoints (/C:\NimasArcadeSaveFiles)
                if (rawPath.Equals("/__nimas_fs/status", StringComparison.OrdinalIgnoreCase))
                {
                    string folder = GetAssignedFolder();
                    string filesJson = BuildFilesJsonArray(folder);
                    SendJsonResponse(stream, "200 OK", "{\"ok\":true,\"folderPath\":\"" + EscapeJsonString(folder) + "\",\"files\":" + filesJson + "}");
                    return;
                }

                if (rawPath.Equals("/__nimas_fs/read", StringComparison.OrdinalIgnoreCase))
                {
                    string fileName = "";
                    string[] qParts = queryString.Split('&');
                    for (int i = 0; i < qParts.Length; i++)
                    {
                        if (qParts[i].StartsWith("name=", StringComparison.OrdinalIgnoreCase))
                        {
                            fileName = Uri.UnescapeDataString(qParts[i].Substring(5));
                        }
                    }
                    fileName = Path.GetFileName(fileName);
                    string folder = GetAssignedFolder();
                    string target = Path.Combine(folder, fileName);
                    if (string.IsNullOrEmpty(fileName) || !File.Exists(target))
                    {
                        SendJsonResponse(stream, "404 Not Found", "{\"ok\":false,\"error\":\"File not found in assigned folder\"}");
                        return;
                    }
                    string content = File.ReadAllText(target, Encoding.UTF8);
                    SendJsonResponse(stream, "200 OK", "{\"ok\":true,\"name\":\"" + EscapeJsonString(fileName) + "\",\"folderPath\":\"" + EscapeJsonString(folder) + "\",\"content\":\"" + EscapeJsonString(content) + "\"}");
                    return;
                }

                if (rawPath.Equals("/__nimas_fs/set-folder", StringComparison.OrdinalIgnoreCase) && method == "POST")
                {
                    string nextFolder = ExtractJsonStringField(bodyStr, "folderPath", 0);
                    if (string.IsNullOrEmpty(nextFolder)) nextFolder = defaultSaveFolder;
                    if (!SetAssignedFolder(nextFolder))
                    {
                        SendJsonResponse(stream, "400 Bad Request", "{\"ok\":false,\"error\":\"Could not create or access folder: " + EscapeJsonString(nextFolder) + "\"}");
                        return;
                    }
                    string folder = GetAssignedFolder();
                    SendJsonResponse(stream, "200 OK", "{\"ok\":true,\"folderPath\":\"" + EscapeJsonString(folder) + "\",\"files\":" + BuildFilesJsonArray(folder) + "}");
                    return;
                }

                if (rawPath.Equals("/__nimas_fs/delete", StringComparison.OrdinalIgnoreCase) && method == "POST")
                {
                    string delName = Path.GetFileName(ExtractJsonStringField(bodyStr, "name", 0) ?? "");
                    string folder = GetAssignedFolder();
                    if (!string.IsNullOrEmpty(delName))
                    {
                        string fp = Path.Combine(folder, delName);
                        if (File.Exists(fp)) File.Delete(fp);
                    }
                    SendJsonResponse(stream, "200 OK", "{\"ok\":true,\"folderPath\":\"" + EscapeJsonString(folder) + "\",\"files\":" + BuildFilesJsonArray(folder) + "}");
                    return;
                }

                if (rawPath.Equals("/__nimas_fs/save", StringComparison.OrdinalIgnoreCase) && method == "POST")
                {
                    string customFolder = ExtractJsonStringField(bodyStr, "folderPath", 0);
                    if (!string.IsNullOrEmpty(customFolder))
                    {
                        SetAssignedFolder(customFolder);
                    }
                    string folder = GetAssignedFolder();
                    Directory.CreateDirectory(folder);

                    List<string> writtenNames = new List<string>();
                    int searchPos = 0;
                    while (searchPos < bodyStr.Length)
                    {
                        int nameKeyIdx = bodyStr.IndexOf("\"name\"", searchPos, StringComparison.OrdinalIgnoreCase);
                        if (nameKeyIdx < 0) break;
                        string fName = ExtractJsonStringField(bodyStr, "name", nameKeyIdx);
                        string fContent = ExtractJsonStringField(bodyStr, "content", nameKeyIdx);
                        if (!string.IsNullOrEmpty(fName) && fContent != null)
                        {
                            string safeName = Path.GetFileName(fName);
                            foreach (char invalid in Path.GetInvalidFileNameChars())
                            {
                                safeName = safeName.Replace(invalid, '_');
                            }
                            if (!string.IsNullOrEmpty(safeName))
                            {
                                File.WriteAllText(Path.Combine(folder, safeName), fContent, Encoding.UTF8);
                                writtenNames.Add(safeName);
                            }
                        }
                        searchPos = nameKeyIdx + 6;
                    }

                    StringBuilder wArr = new StringBuilder("[");
                    for (int i = 0; i < writtenNames.Count; i++)
                    {
                        if (i > 0) wArr.Append(",");
                        wArr.Append("\"").Append(EscapeJsonString(writtenNames[i])).Append("\"");
                    }
                    wArr.Append("]");

                    SendJsonResponse(stream, "200 OK", "{\"ok\":true,\"folderPath\":\"" + EscapeJsonString(folder) + "\",\"written\":" + wArr.ToString() + ",\"files\":" + BuildFilesJsonArray(folder) + "}");
                    return;
                }

                if (rawPath == "/" || string.IsNullOrEmpty(rawPath)) rawPath = "/index.html";

                clientConnectedOnce = true;
                Interlocked.Exchange(ref lastHeartbeatTicks, DateTime.UtcNow.Ticks);

                // 1. Serve from self-contained embedded archive inside NimasArcade.exe first!
                byte[] embeddedBody = ResolveEmbeddedBytes(rawPath);
                if (embeddedBody != null)
                {
                    if (rawPath.Equals("/index.html", StringComparison.OrdinalIgnoreCase))
                    {
                        embeddedBody = InjectStandaloneRuntimeIntoHtml(embeddedBody);
                    }
                    string mime = GetMimeForPath(rawPath);
                    SendBytesResponse(stream, "200 OK", mime, embeddedBody);
                    return;
                }

                // 2. Fallback to local file on disk if not found in embedded archive
                string fullPath = ResolveLocalFile(rawPath);
                if (!string.IsNullOrEmpty(fullPath) && File.Exists(fullPath))
                {
                    byte[] body = File.ReadAllBytes(fullPath);
                    if (rawPath.Equals("/index.html", StringComparison.OrdinalIgnoreCase))
                    {
                        body = InjectStandaloneRuntimeIntoHtml(body);
                    }
                    string mime = GetMimeForPath(fullPath);
                    SendBytesResponse(stream, "200 OK", mime, body);
                    return;
                }

                byte[] notFound = Encoding.UTF8.GetBytes("404 Not Found");
                SendBytesResponse(stream, "404 Not Found", "text/plain", notFound);
            }
        }
        catch { }
        finally
        {
            try
            {
                if (client.Client != null && client.Client.Connected)
                {
                    client.Client.Shutdown(SocketShutdown.Send);
                }
            }
            catch { }
            try { client.Close(); } catch { }
        }
    }

    static void WriteHeader(NetworkStream stream, string status, string contentType, long length)
    {
        string header = "HTTP/1.1 " + status + "\r\n" +
                        "Content-Type: " + contentType + "\r\n" +
                        "Content-Length: " + length + "\r\n" +
                        "Access-Control-Allow-Origin: *\r\n" +
                        "Cache-Control: no-store, no-cache, must-revalidate\r\n" +
                        "Connection: close\r\n\r\n";
        byte[] headerBytes = Encoding.ASCII.GetBytes(header);
        stream.Write(headerBytes, 0, headerBytes.Length);
    }
}
