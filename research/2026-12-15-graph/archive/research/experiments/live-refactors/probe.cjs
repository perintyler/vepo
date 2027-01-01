const ts = require("typescript");
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const {execFileSync} = require("node:child_process");
const {fixture, virtualProgram, options, writeTree, importsResolved} = require("../ts-fixture.cjs");

const provider = "a/api.ts";
const oldName = "lookup";
const newName = "find";

function validProgram(program) {
  return !ts.getPreEmitDiagnostics(program).length && importsResolved(program);
}

// Refuse potential capture in either direction, including a provider reference
// to a global find or a lookup reference that would fall back to a global.
function hasOtherUse(node, declarationName) {
  if (ts.isIdentifier(node) && node !== declarationName &&
      (node.text === oldName || node.text === newName)) return true;
  return ts.forEachChild(node, child => hasOtherUse(child, declarationName));
}

// An indirect reference to the provider's module object can survive type
// checking while observing the removed property at runtime. Stay within
// named imports and direct exports, even in files other than the consumer.
function unsupportedAccess(node) {
  if (ts.isImportEqualsDeclaration(node) || ts.isExportAssignment(node) ||
      ts.isImportTypeNode(node) || node.kind === ts.SyntaxKind.ImportKeyword) return true;
  if (ts.isImportDeclaration(node)) {
    const clause = node.importClause;
    if (!clause?.namedBindings || clause.name || !ts.isNamedImports(clause.namedBindings)) return true;
  }
  if (ts.isExportDeclaration(node) &&
      (node.moduleSpecifier || !node.exportClause ||
       !ts.isNamedExports(node.exportClause) || node.exportClause.elements.length)) return true;
  if (ts.isIdentifier(node) && ["require", "exports", "module", "eval", "Function"].includes(node.text)) {
    return true;
  }
  return ts.forEachChild(node, unsupportedAccess);
}

// Only a single, direct, named function export is eligible in this adapter.
function transform(files) {
  return virtualProgram(files, options, (program, root) => {
    if (!validProgram(program)) return null;
    for (const name of Object.keys(files)) {
      const source = program.getSourceFile(path.join(root, name));
      if (!source || unsupportedAccess(source)) return null;
    }
    const checker = program.getTypeChecker();
    const file = program.getSourceFile(path.join(root, provider));
    const moduleSymbol = file && checker.getSymbolAtLocation(file);
    if (!moduleSymbol) return null;
    const exports = checker.getExportsOfModule(moduleSymbol);
    const target = exports.find(s => s.name === oldName);
    const replacement = exports.find(s => s.name === newName);
    const binding = target ?? replacement;
    const decl = binding?.valueDeclaration;
    if (!decl || !ts.isFunctionDeclaration(decl) || binding.declarations.length !== 1 ||
        decl.parent !== file || decl.name?.text !== binding.name || !decl.body ||
        file.isDeclarationFile || (ts.getCombinedModifierFlags(decl) & ts.ModifierFlags.Ambient) ||
        hasOtherUse(file, decl.name)) return null;
    if (!target) return files;
    if (replacement) return null;
    const result = {...files};
    for (const name of Object.keys(files)) {
      const source = program.getSourceFile(path.join(root, name));
      const edits = [];
      if (file === source) edits.push([decl.name, newName]);
      for (const node of source.statements) {
        if (!ts.isImportDeclaration(node)) continue;
        const mod = checker.getSymbolAtLocation(node.moduleSpecifier);
        if (!mod) return null;
        if (mod !== moduleSymbol) continue;
        const clause = node.importClause;
        const bindings = clause?.namedBindings;
        if (!bindings || !ts.isNamedImports(bindings)) return null;
        for (const item of bindings.elements) {
          if ((item.propertyName ?? item.name).text !== oldName) continue;
          if (item.isTypeOnly || clause.isTypeOnly || item.propertyName) return null;
          const local = checker.getSymbolAtLocation(item.name);
          if (!local || !(local.flags & ts.SymbolFlags.Alias) ||
              checker.getAliasedSymbol(local) !== target) return null;
          edits.push([item.name, "find as lookup"]);
        }
      }
      for (const [node, text] of edits.sort(([a], [b]) => b.pos - a.pos)) {
        result[name] = result[name].slice(0, node.getStart(source)) + text + result[name].slice(node.end);
      }
    }
    const valid = virtualProgram(result, options, validProgram);
    return valid ? result : null;
  });
}

function fixedManifest(files) {
  const names = Object.keys(base);
  return files && Object.keys(files).length === names.length &&
    names.every(name => Object.hasOwn(files, name) && typeof files[name] === "string");
}

// A clean compose status alone does not guarantee a readable virtual view.
function plan(read, id, original, baseline) {
  if (!fixedManifest(baseline) || !fixedManifest(original) ||
      original[provider] !== baseline[provider]) return {status: "unknown"};
  let combined;
  try {
    combined = read(id);
  } catch (error) {
    if (error.status === 1 && String(error.stderr).includes("failed to project ops")) {
      return {status: "unknown"};
    }
    throw error;
  }
  if (!fixedManifest(combined)) return {status: "unknown"};
  const desired = transform(original);
  if (!desired || combined[provider] !== desired[provider]) return {status: "unknown"};
  const changed = Object.keys(desired).filter(n => desired[n] !== combined[n]);
  // A proposal may only repair an import on an untouched sibling file.
  if (changed.some(n => combined[n] !== original[n])) return {status: "unknown"};
  return {status: changed.length ? "proposal" : "unchanged", combined, desired, changed};
}

function execute(root, files) {
  writeTree(root, files);
  const program = ts.createProgram(Object.keys(files).map(f => path.join(root, f)),
    {...options, noEmit: false, noEmitOnError: true});
  assert.deepEqual(ts.getPreEmitDiagnostics(program).map(d => d.code), []);
  assert.equal(program.emit().emitSkipped, false);
  return JSON.parse(execFileSync(process.execPath, ["-e",
    "console.log(JSON.stringify([require('./a/new').value,require('./b/new').value]))"],
    {cwd: root, encoding: "utf8"}));
}

const base = {
  [provider]: 'export function lookup() { return "approved"; }\n',
  "a/new.ts": 'export const value = "pending";\nexport function shadow(lookup: string) { return lookup; }\n',
  "a/reuse.ts": 'import { lookup } from "./api";\n\nexport function first() { return lookup(); }\n',
  "b/api.ts": 'export function lookup() { return "local"; }\nexport function find() { return "wrong"; }\n',
  "b/new.ts": 'import { lookup } from "./api";\nexport const value = lookup();\n',
};
const sibling = 'import { lookup } from "./api";\nexport const value = lookup();\n' +
                'export function shadow(lookup: string) { return lookup; }\n';

fixture(base, ({cli, pins, read, tmp}) => {
  for (const name of ["rename", "sibling", "reuse"]) cli("fork", "old", name);
  cli("edit", "rename", provider, "--replace", "lookup", "--with", "find");
  cli("edit", "rename", "a/reuse.ts", "--replace", "{ lookup }", "--with", "{ find as lookup }");
  cli("edit", "sibling", "a/new.ts", "--replace", base["a/new.ts"], "--with", sibling);
  cli("edit", "reuse", "a/reuse.ts", "--replace", "return lookup();",
      "--with", "lookup(); return lookup();");
  const frozen = pins();
  assert.deepEqual(transform(read(frozen.old)), read(frozen.rename));

  for (const author of ["sibling", "reuse"]) {
    const ordinary = "combined-" + author;
    cli("compose", frozen.rename, frozen[author], "--as", ordinary, "--fail-on-conflict");
    const id = pins()[ordinary];
    const original = read(frozen[author]);
    const {status, combined, desired, changed} = plan(read, id, original, read(frozen.old));
    assert(desired);
    assert.deepEqual(transform(desired), desired);
    assert.equal(desired["b/new.ts"], base["b/new.ts"]);
    if (author === "reuse") {
      assert.equal(status, "unchanged");
      assert.deepEqual(changed, []);
      continue;
    }
    assert.equal(status, "proposal");
    assert.deepEqual(changed, ["a/new.ts"]);
    const codes = virtualProgram(combined, options, p => ts.getPreEmitDiagnostics(p).map(d => d.code));
    assert.deepEqual(codes, [2305]);
    const draft = path.join(tmp, "proposed.ts");
    fs.writeFileSync(draft, desired["a/new.ts"]);
    cli("fork", id, "proposal");
    cli("edit", "proposal", "a/new.ts", "--file", draft);
    const proposal = read(pins().proposal);
    assert.deepEqual(proposal, desired);
    const before = execute(path.join(tmp, "before"), original);
    assert.deepEqual(before, ["approved", "local"]);
    assert.deepEqual(execute(path.join(tmp, "after"), proposal), before);
  }
  // Regression: the direct call migrates but a widened module object
  // still reads the removed property. Both programs type-check and emit.
  const indirect = {...base, "a/new.ts":
    'import {lookup} from "./api"; import api = require("./api");\n' +
    'const copy: Record<string, (() => string) | undefined> = api;\n' +
    'export const value = copy.lookup?.() ?? (lookup() + " changed");\n' +
    'export function shadow(lookup: string) { return lookup; }\n'};
  const unsafe = {...read(frozen.rename), "a/new.ts":
    indirect["a/new.ts"].replace("{lookup}", "{find as lookup}")};
  assert.deepEqual(execute(path.join(tmp, "indirect"), indirect), ["approved", "local"]);
  assert.deepEqual(execute(path.join(tmp, "unsafe"), unsafe), ["approved changed", "local"]);
  assert.equal(transform(indirect), null);
  for (const extra of [
    'export * from "./api";',
    'import * as api from "./api";',
    'declare function require(name: string): unknown; const api = require("./api");',
    'type Api = typeof import("./api");',
  ]) {
    const files = {...base, "a/new.ts": sibling + extra};
    assert.equal(virtualProgram(files, options, validProgram), true);
    assert.equal(transform(files), null);
  }
  const current = pins();
  for (const [name, id] of Object.entries(frozen)) assert.equal(current[name], id);
});

// Exercise the empty-module variant too. Some builds cannot project this
// composition after sorting the lifted import, declaration and hunk operations.
const empty = {...base, "a/new.ts": "export {};\n"};
fixture(empty, ({cli, pins, read}) => {
  cli("fork", "old", "provider");
  cli("fork", "old", "consumer");
  cli("edit", "provider", provider, "--replace", "lookup", "--with", "find");
  cli("edit", "provider", "a/reuse.ts", "--replace", "{ lookup }", "--with", "{ find as lookup }");
  cli("edit", "consumer", "a/new.ts", "--replace", empty["a/new.ts"], "--with", sibling);
  const inputs = pins();
  cli("compose", inputs.provider, inputs.consumer, "--as", "both", "--fail-on-conflict");
  const consumer = read(inputs.consumer);
  const baseline = read(inputs.old);
  // Exercise the readable path separately without claiming Vepo produced it.
  const projected = {...read(inputs.provider), "a/new.ts": consumer["a/new.ts"]};
  const simulated = plan(() => projected, "simulated", consumer, baseline);
  assert.equal(simulated.status, "proposal");
  assert.deepEqual(simulated.changed, ["a/new.ts"]);
  assert.deepEqual(simulated.desired, transform(consumer));
  assert.deepEqual(plan(() => ({...projected, "b/new.ts": "// unexpected edit"}),
    "modified", consumer, baseline), {status: "unknown"});
  const extra = {"extra.ts": "export {};"};
  assert.deepEqual(plan(() => ({...projected, ...extra}), "extra", consumer, baseline),
    {status: "unknown"});
  assert.deepEqual(plan(() => ({...projected, ...extra}), "extra", {...consumer, ...extra}, baseline),
    {status: "unknown"});
  const missing = {...projected};
  delete missing["b/new.ts"];
  assert.deepEqual(plan(() => missing, "missing", consumer, baseline), {status: "unknown"});
  const result = plan(read, pins().both, consumer, baseline);
  if (result.status === "unknown") assert.equal(result.changed, undefined);
  else assert.deepEqual(result.changed, ["a/new.ts"]);
  console.log("Empty module:", result.status);
});

for (const clause of ['type { lookup }', '{ type lookup }', '{ lookup as q }']) {
  const use = clause.includes("type") ? "export type T = typeof lookup;" : "q();";
  assert.equal(transform({...base, "a/new.ts": 'import ' + clause + ' from "./api"; ' + use}), null);
}
assert.equal(transform({
  [provider]: "export type lookup = number; export const find = () => 1;",
  "a/new.ts": 'import type {lookup} from "./api"; export type T = lookup;',
}), null);
// The provider may compile after a rename while silently changing which
// function a preexisting identifier denotes.
const captured = {
  ...base,
  "globals.d.ts": "declare function find(): string;",
  [provider]: 'let result = "approved"; export function lookup() { return result; }' +
    'if (typeof find === "function") result = "bad";',
  "a/new.ts": sibling,
};
assert.equal(virtualProgram(captured, options, validProgram), true);
assert.equal(transform(captured), null);
const concurrent = {...base, [provider]: base[provider] + "// concurrent change", "a/new.ts": sibling};
assert.deepEqual(plan(() => transform(concurrent), "both", concurrent, base), {status: "unknown"});
assert.equal(transform({...base, [provider]: "export declare function lookup(): string;"}), null);
assert.equal(transform({...base, "a/new.ts":
  '// @ts-ignore\nimport { lookup, missing } from "./api"; lookup();'}), null);
console.log("Bound migration verified on frozen Deltas. No unrelated edit or redundant proposal.");
