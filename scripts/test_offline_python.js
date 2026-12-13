// Refined OfflinePythonRuntime
const OfflinePythonRuntime = (function() {
  function run(code) {
    let stdout = "";
    function pyPrint(...args) {
      stdout += args.map(arg => {
        if (arg === null) return "None";
        if (arg === true) return "True";
        if (arg === false) return "False";
        if (Array.isArray(arg)) return "[" + arg.map(x => typeof x === "string" ? `'${x}'` : x).join(", ") + "]";
        if (typeof arg === "object") return JSON.stringify(arg).replace(/"/g, "'").replace(/:/g, ": ");
        return String(arg);
      }).join(" ") + "\n";
    }

    function pyType(v) {
      if (v === null) return "<class 'NoneType'>";
      if (typeof v === "boolean") return "<class 'bool'>";
      if (typeof v === "number") return Number.isInteger(v) ? "<class 'int'>" : "<class 'float'>";
      if (typeof v === "string") return "<class 'str'>";
      if (Array.isArray(v)) return "<class 'list'>";
      if (typeof v === "object") return "<class 'dict'>";
      return "<class '" + typeof v + "'>";
    }

    function pyLen(v) {
      if (!v) return 0;
      if (typeof v.length === "number") return v.length;
      if (typeof v === "object") return Object.keys(v).length;
      return 0;
    }

    function pyRange(start, stop, step = 1) {
      if (stop === undefined) { stop = start; start = 0; }
      const res = [];
      if (step > 0) {
        for (let i = start; i < stop; i += step) res.push(i);
      } else if (step < 0) {
        for (let i = start; i > stop; i += step) res.push(i);
      }
      return res;
    }

    function pyInt(v) {
      const n = parseInt(v, 10);
      if (isNaN(n)) throw new Error(`ValueError: invalid literal for int() with base 10: '${v}'`);
      return n;
    }

    function pyFloat(v) {
      const n = parseFloat(v);
      if (isNaN(n)) throw new Error(`ValueError: could not convert string to float: '${v}'`);
      return n;
    }

    function pyStr(v) {
      if (v === null) return "None";
      if (v === true) return "True";
      if (v === false) return "False";
      return String(v);
    }

    function pyBool(v) {
      if (!v || v === "0" || v === "False" || (Array.isArray(v) && v.length === 0)) return false;
      return true;
    }

    try {
      const lines = code.split("\n");
      const jsLines = [];
      const indentStack = [0];

      for (let rawLine of lines) {
        if (!rawLine.trim() || rawLine.trim().startsWith("#")) continue;

        const indent = rawLine.match(/^(\s*)/)[1].length;
        const trimmed = rawLine.trim();

        while (indent < indentStack[indentStack.length - 1]) {
          indentStack.pop();
          jsLines.push("}");
        }

        let isBlockStart = false;

        // Tokenize line to avoid replacing inside string literals
        const stringTokens = [];
        let cleanLine = trimmed.replace(/(["'])(?:(?=(\\?))\2.)*?\1/g, (match) => {
          stringTokens.push(match);
          return `__STR_LIT_${stringTokens.length - 1}__`;
        });

        // Python slicing: replace obj[start:end] with obj.slice(start, end)
        cleanLine = cleanLine.replace(/([a-zA-Z0-9_]+)\[([^:\]]+):([^\]]*)\]/g, (match, obj, s1, s2) => {
          const start = s1.trim() || "0";
          const end = s2.trim() ? s2.trim() : `${obj}.length`;
          return `${obj}.slice(${start}, ${end})`;
        });

        // Python integer division //
        cleanLine = cleanLine.replace(/(\d+|\b[a-zA-Z0-9_]+\b)\s*\/\/\s*(\d+|\b[a-zA-Z0-9_]+\b)/g, "Math.floor($1 / $2)");

        // Python standard methods
        cleanLine = cleanLine.replace(/\.upper\(\)/g, ".toUpperCase()");
        cleanLine = cleanLine.replace(/\.lower\(\)/g, ".toLowerCase()");
        cleanLine = cleanLine.replace(/\.strip\(\)/g, ".trim()");
        cleanLine = cleanLine.replace(/\.append\(/g, ".push(");

        // Python builtins outside strings
        cleanLine = cleanLine.replace(/\bprint\s*\(/g, "pyPrint(");
        cleanLine = cleanLine.replace(/\blen\s*\(/g, "pyLen(");
        cleanLine = cleanLine.replace(/\btype\s*\(/g, "pyType(");
        cleanLine = cleanLine.replace(/\brange\s*\(/g, "pyRange(");
        cleanLine = cleanLine.replace(/\bint\s*\(/g, "pyInt(");
        cleanLine = cleanLine.replace(/\bfloat\s*\(/g, "pyFloat(");
        cleanLine = cleanLine.replace(/\bstr\s*\(/g, "pyStr(");
        cleanLine = cleanLine.replace(/\bbool\s*\(/g, "pyBool(");

        cleanLine = cleanLine.replace(/\bTrue\b/g, "true");
        cleanLine = cleanLine.replace(/\bFalse\b/g, "false");
        cleanLine = cleanLine.replace(/\bNone\b/g, "null");

        cleanLine = cleanLine.replace(/\band\b/g, "&&");
        cleanLine = cleanLine.replace(/\bor\b/g, "||");
        cleanLine = cleanLine.replace(/\bnot\s+/g, "!");

        // Restore string literals
        let trans = cleanLine.replace(/__STR_LIT_(\d+)__/g, (_, idx) => stringTokens[parseInt(idx, 10)]);

        // Block start checking (ends with :)
        if (trans.endsWith(":")) {
          isBlockStart = true;
          trans = trans.slice(0, -1);

          if (trans.startsWith("if ")) {
            trans = "if (" + trans.slice(3) + ") {";
          } else if (trans.startsWith("elif ")) {
            trans = "} else if (" + trans.slice(5) + ") {";
          } else if (trans === "else") {
            trans = "} else {";
          } else if (trans.startsWith("for ")) {
            const forMatch = trans.match(/^for\s+([a-zA-Z0-9_]+)\s+in\s+(.+)$/);
            if (forMatch) {
              const varName = forMatch[1];
              const iterExpr = forMatch[2];
              trans = `for (let ${varName} of ${iterExpr}) {`;
            } else {
              trans = trans + " {";
            }
          } else if (trans.startsWith("while ")) {
            trans = "while (" + trans.slice(6) + ") {";
          } else if (trans.startsWith("def ")) {
            trans = trans.replace(/^def\s+/, "function ") + " {";
          } else {
            trans = trans + " {";
          }
        }

        // Variable assignment check
        if (!isBlockStart && /^[a-zA-Z_][a-zA-Z0-9_]*\s*=[^=]/.test(trans)) {
          const varName = trans.match(/^([a-zA-Z_][a-zA-Z0-9_]*)/)[1];
          trans = `if (typeof ${varName} === "undefined") { var ${varName} = 0; } ${trans};`;
        } else if (!isBlockStart && !trans.endsWith(";") && !trans.endsWith("}")) {
          trans += ";";
        }

        if (isBlockStart) {
          indentStack.push(indent + 4);
        }

        jsLines.push(trans);
      }

      while (indentStack.length > 1) {
        indentStack.pop();
        jsLines.push("}");
      }

      const executableJs = jsLines.join("\n");
      const fn = new Function("pyPrint", "pyType", "pyLen", "pyRange", "pyInt", "pyFloat", "pyStr", "pyBool", executableJs);
      fn(pyPrint, pyType, pyLen, pyRange, pyInt, pyFloat, pyStr, pyBool);

      return { success: true, output: stdout || "Program executed with 0 output." };
    } catch (err) {
      return { success: false, output: stdout + "\n⚠️ " + err.toString() };
    }
  }

  return { run };
})();

// Self test
const tests = [
  'print("Hello World!")',
  'x = 2 ** 3\nprint("2 ** 3 =", x)',
  's = "python"\nprint(s[0:2].upper())',
  'items = [1, 2, 3, 4]\nprint("len =", len(items))\nfor x in items:\n    print("item:", x)',
  'val = int("15") + 5\nprint("int val =", val)',
  'print("bool(0) =", bool(0))\nprint("type([]) =", type([]))'
];

for (let t of tests) {
  const r = OfflinePythonRuntime.run(t);
  console.log("TEST:", t.replace(/\n/g, " | "));
  console.log("RESULT:\n" + r.output.trim());
  console.log("-----------------------");
}
