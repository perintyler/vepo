const ts = require("typescript");
const assert = require("node:assert/strict");
const path = require("node:path");
const {fixture, writeTree, virtualProgram, options, importsResolved} = require("../ts-fixture.cjs");

// A site in this experiment is a named variable inside zero or more named
// functions. Count all candidates, including declarations without errors.
function variableSites(file) {
  const sites = new Map();
  const names = new Set();
  function visit(node, scope) {
    if (ts.isFunctionLike(node)) {
      if (!ts.isFunctionDeclaration(node) || !node.name) return;
      scope = [...scope, node.name.text];
    }
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name)) {
      const site = JSON.stringify([...scope, node.name.text]);
      names.add(site);
      sites.set(node.name.getStart(file), site);
    }
    ts.forEachChild(node, child => visit(child, scope));
  }
  visit(file, []);
  return {sites, ambiguous: names.size !== sites.size};
}

function diagnostics(program, root) {
  const all = ts.getPreEmitDiagnostics(program);
  // Only compare the assignment diagnostics exercised here. Unrecognized
  // diagnostics (including import failures) might mask a type error.
  let incomplete = !importsResolved(program) || all.some(d => !d.file || d.code !== 2322);
  const locations = new Map();
  for (const source of program.getSourceFiles()) {
    if (program.isSourceFileDefaultLibrary(source)) continue;
    const {sites, ambiguous} = variableSites(source);
    locations.set(source, sites);
    if (ambiguous) incomplete = true;
  }
  const errors = all.map(d => {
    const text = d.file?.text ?? "";
    const start = d.start ?? 0;
    const site = locations.get(d.file)?.get(start);
    if (!site) incomplete = true;
    const line = text.slice(text.lastIndexOf("\n", start - 1) + 1).split("\n")[0].trim();
    return {
      file: d.file ? path.relative(root, d.file.fileName) : "",
      site, code: d.code, line, span: text.slice(start, start + (d.length ?? 0)),
      message: ts.flattenDiagnosticMessageText(d.messageText, "\n").split(root).join("<project>"),
    };
  });
  return {incomplete, errors};
}

function difference(views) {
  if (views.length !== 4 || views.some(v => v.incomplete)) return {status: "unknown"};
  const key = error => JSON.stringify([error.file, error.site]);
  const previous = new Map();
  for (const [index, view] of views.entries()) {
    const local = new Set();
    for (const error of view.errors) {
      if (!error.site || local.has(key(error))) return {status: "unknown"};
      local.add(key(error));
      const fingerprint = JSON.stringify(error);
      if (previous.has(key(error)) && previous.get(key(error)) !== fingerprint) {
        return {status: "unknown"};
      }
      if (index < 3) previous.set(key(error), fingerprint);
    }
  }
  return {status: "observed", added: views[3].errors.filter(error => !previous.has(key(error)))};
}

const base = {
  "api.ts": 'export declare function mode(): "light" | "dark";\n',
  "view.ts": 'import {mode} from "./api";\nmode();\n',
};

fixture(base, ({cli, pins, read, tmp}) => {
  for (const ref of ["A", "B"]) cli("fork", "old", ref);
  cli("edit", "A", "api.ts", "--replace", '"dark"', "--with", '"dark" | "sleep"');
  cli("edit", "B", "view.ts", "--replace", "mode();", "--with",
      'const selected: "light" | "dark" = mode();');
  const initial = pins();
  cli("compose", initial.A, initial.B, "--as", "AB", "--fail-on-conflict");
  const frozen = pins();
  const originals = ["old", "A", "B", "AB"].map(ref => read(frozen[ref]));
  assert.deepEqual(originals[0], base);
  const missing = [
    ['export type Other = number;', 2305],
    ['type Generated = number;', 2306],
    ['type Generated = number; export {};', 2459],
    [undefined, 2307], // side-effect import
    ['export type Other = number;', undefined], // suppressed diagnostic
  ];
  const pairs = 22 + missing.length;
  for (let i = 0; i < pairs; i++) {
    const config = {...options};
    if (i === 3) config.lib = ["lib.es2015.d.ts"];
    if (i === 4) { delete config.lib; config.noLib = true; }
    const results = originals.map((snapshot, j) => {
      const files = {...snapshot};
      if (i === 1) files["api.ts"] = 'import type {Generated} from "./generated";\n' +
        files["api.ts"].replace("mode(): ", "mode(): Generated | ");
      if (i === 2 && j < 2) files["view.ts"] = files["view.ts"].replace(
        "mode();", "const old: string = 1; mode();");
      if (i === 5) files["api.ts"] = 'import type {Generated} from "./generated";\n' + files["api.ts"];
      if (i === 5) files["generated.ts"] = "export type Generated = number;";
      if (i === 6) files["view.ts"] += "{const bad: string = 1;}\n".repeat(j === 3 ? 2 : 1);
      if (i >= 7 && i < 20) {
        // Vary the union, the diagnostic site, and a preexisting error across pairs.
        files["api.ts"] = files["api.ts"].replace("sleep", "extra" + i);
        files["view.ts"] = "\n".repeat(i) + files["view.ts"].replace("selected", "choice" + i);
        if (i % 2) files["other.ts"] = 'const existing: string = 0;';
        if (i % 3 === 0) files["view.ts"] = files["view.ts"].replace(
          ' = mode();', ' | "extra' + i + '" = mode();');
      }
      if (i === 20) {
        // Each sibling breaks a different function at the same source line.
        const fn = (name, broken) => 'function ' + name + '() {\n' +
          '  const bad: string = ' + (broken ? '1' : '"ok"') + ';\n}\n';
        files["view.ts"] = fn("left", j === 1 || j === 3) + fn("right", j >= 2);
      }
      if (i === 21) {
        files["api.ts"] = "export declare function mode(): " + (j === 3 ? "boolean" : "number") + ";";
        files["view.ts"] = 'import {mode} from "./api"; const bad: string = mode();';
      }
      if (i >= 22) {
        const [generated, code] = missing[i - 22];
        if (generated === undefined) files["api.ts"] = 'import "./generated";\n' + files["api.ts"];
        else {
          files["generated.ts"] = generated;
          files["api.ts"] = (code ? "" : "// @ts-ignore\n") +
            'import type {Generated} from "./generated";\n' +
            files["api.ts"].replace("mode(): ", "mode(): Generated | ");
        }
      }
      const actual = virtualProgram(files, config, diagnostics);
      const disk = path.join(tmp, "materialized", String(i), String(j));
      writeTree(disk, files);
      const program = ts.createProgram(Object.keys(files).map(f => path.join(disk, f)), config);
      assert.deepEqual(actual, diagnostics(program, disk), "Parity for pair " + i + " view " + j);
      return actual;
    });
    const result = difference(results);
    if (i === 1 || i === 4) {
      assert.equal(result.status, "unknown");
      assert(results.every(v => v.errors.some(e => e.code === (i === 1 ? 2307 : 2318))));
    } else if (i === 6) {
      assert.equal(result.status, "unknown");
      assert.equal(results[3].errors.length, 3);
    } else if (i === 20) {
      assert.deepEqual(results.map(v => v.errors.length), [0, 1, 1, 2]);
      assert.deepEqual(result, {status: "observed", added: []});
    } else if (i === 21) {
      assert.equal(result.status, "unknown");
      assert.notEqual(results[0].errors[0].message, results[3].errors[0].message);
    } else if (i >= 22) {
      assert.equal(result.status, "unknown");
      const [, code] = missing[i - 22];
      if (code) assert(results.every(v => v.errors.some(e => e.code === code)));
      else assert(results.every(v => !v.errors.length));
    } else {
      const count = i >= 7 && i % 3 === 0 ? 0 : 1;
      assert.equal(result.status, "observed");
      assert.equal(result.added.length, count);
      assert(result.added.every(d => d.file === "view.ts" && d.code === 2322));
    }
  }
  assert.deepEqual(pins(), frozen);
  console.log(pairs, "pairs /", 4 * pairs, "views matched disk compiler diagnostics, including unknown inputs");
});
