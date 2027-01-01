// Isolated Git and Vepo inputs for the two TypeScript experiments.
const { execFileSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const ts = require("typescript");
const assert = require("node:assert/strict");
assert.equal(ts.version, "5.9.3", "Use the pinned TypeScript compiler");

function writeTree(root, files) {
  for (const [name, source] of Object.entries(files)) {
    const target = path.join(root, name);
    fs.mkdirSync(path.dirname(target), {recursive: true});
    fs.writeFileSync(target, source);
  }
}

function fixture(files, test) {
  const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), "vepo-ts-")));
  try {
    const cwd = path.join(tmp, "repo");
    const env = {
      HOME: tmp, TMPDIR: tmp, PATH: process.env.PATH, GIT_CONFIG_NOSYSTEM: "1",
      VEPO_EVENTS: "off", VEPO_SKELETON_DIR: path.join(tmp, "pool"),
      VEPO_CACHE_DIR: path.join(tmp, "cache"), VEPO_INDEX_DIR: path.join(tmp, "index"),
    };
    const run = (cmd, ...args) => execFileSync(cmd, args, {cwd, env, encoding: "utf8", stdio: "pipe"});
    const cli = (...args) => run("vepo", ...args);
    writeTree(cwd, files);
    run("git", "init", "-q");
    run("git", "add", ".");
    run("git", "-c", "user.name=Fixture", "-c", "user.email=ts@example.invalid",
        "commit", "-qm", "base");
    cli("init");
    cli("new", "old");
    const base = run("git", "rev-parse", "HEAD").trim();
    const pins = () => {
      const status = JSON.parse(cli("status", "--json"));
      assert.equal(status.head, base);
      return Object.fromEntries(status.deltas.map(d => {
        assert.equal(d.base_oid, base);
        assert.equal(d.conflicts, 0);
        return [d.name, d.id];
      }));
    };
    // The controlled projects have a fixed file manifest and only change file contents.
    const read = id => Object.fromEntries(Object.keys(files).map(name =>
      [name, cli("read", id, name)]));
    test({cli, pins, read, tmp});
  } finally {
    fs.rmSync(tmp, {recursive: true, force: true});
  }
}

const root = "/project";
const options = {
  strict: true, noUncheckedSideEffectImports: true, noEmit: true, types: [], lib: ["lib.es5.d.ts"],
  module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES5,
  moduleResolution: ts.ModuleResolutionKind.Node10,
};

// Only project files and the pinned compiler's libraries are visible to a preview.
function virtualProgram(files, config, inspect) {
  const lib = path.dirname(ts.getDefaultLibFilePath(config));
  const data = new Map(Object.entries(files).map(([name, text]) => [root + "/" + name, text]));
  const directories = new Set([root, lib]);
  for (const name of data.keys()) {
    for (let dir = path.dirname(name); dir.startsWith(root); dir = path.dirname(dir)) {
      directories.add(dir);
    }
  }
  const isLib = p => path.dirname(p) === lib && /^lib[.].*d[.]ts$/.test(path.basename(p));
  const read = p => data.get(p) ?? (isLib(p) ? ts.sys.readFile(p) : undefined);
  const service = ts.createLanguageService({
    getCompilationSettings: () => config,
    getScriptFileNames: () => [...data.keys()],
    // Each view gets a separate service. No mutable snapshots are shared.
    getScriptVersion: p => ts.sys.createHash(read(p) ?? ""),
    getScriptSnapshot: p => {
      const text = read(p);
      return text === undefined ? undefined : ts.ScriptSnapshot.fromString(text);
    },
    getCurrentDirectory: () => root,
    getDefaultLibFileName: ts.getDefaultLibFilePath,
    fileExists: p => data.has(p) || (isLib(p) && ts.sys.fileExists(p)),
    readFile: read,
    directoryExists: p => directories.has(p),
    readDirectory: () => [],
  });
  try {
    return inspect(service.getProgram(), root);
  } finally {
    service.dispose();
  }
}

// Scope these probes to checked sources with resolved static imports. A missing
// imported member can become an error type even when the module itself exists.
function importsResolved(program) {
  const checker = program.getTypeChecker();
  function resolved(name) {
    const alias = checker.getSymbolAtLocation(name);
    return alias && (alias.flags & ts.SymbolFlags.Alias) &&
      checker.getAliasedSymbol(alias).declarations?.length;
  }
  for (const source of program.getSourceFiles()) {
    if (program.isSourceFileDefaultLibrary(source)) continue;
    if (/@ts-(ignore|expect-error|nocheck)/i.test(source.text)) return false;
    for (const node of source.statements) {
      if (!ts.isImportDeclaration(node)) continue;
      if (!checker.getSymbolAtLocation(node.moduleSpecifier)?.declarations?.length) return false;
      const clause = node.importClause;
      if (clause?.name && !resolved(clause.name)) return false;
      const bindings = clause?.namedBindings;
      if (!bindings) continue;
      if (ts.isNamespaceImport(bindings)) {
        if (!resolved(bindings.name)) return false;
      } else if (bindings.elements.some(item => !resolved(item.name))) return false;
    }
  }
  return true;
}

module.exports = {fixture, writeTree, virtualProgram, options, importsResolved};
