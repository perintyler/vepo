// node examples/codex/replay.mjs target/debug/vepo  (Node 18+, Git)
// Stdio adapter for running the same Code Mode cell with or without batching.
import assert from "node:assert/strict";
import {execFileSync, spawn} from "node:child_process";
import {once} from "node:events";
import {mkdtempSync, readFileSync, rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join, resolve} from "node:path";
import {createInterface} from "node:readline";

const vepo = resolve(process.argv[2] ?? "target/debug/vepo");
const AsyncFunction = (async () => {}).constructor;
const cell = new AsyncFunction("tools", "text", readFileSync(new URL("code-mode.js", import.meta.url), "utf8"));
const bytes = object => Buffer.byteLength(JSON.stringify(object));
const files = {
  "encode.js": "module.exports = s => s;\n",
  "decode.js": "module.exports = s => s;\n",
  "test.js": `
const assert = require("node:assert/strict");
const encode = require("./encode");
const decode = require("./decode");
for (const input of ["", "C++", "a=b&c#d", "50%", "café au lait"]) {
  const wire = encode(input);
  assert.doesNotMatch(wire, /[ &=#]/);
  assert.equal(decode(wire), input);
}
`,
};
// One deterministic commit with no source files checked out.
const input = "commit refs/heads/main\ncommitter Test <test@example.invalid> 1700000000 +0000\ndata 4\nseed\n"
  + Object.entries(files).map(([path, source]) =>
    "M 100644 inline " + path + "\ndata " + Buffer.byteLength(source) + "\n" + source + "\n").join("")
  + "done\n";

async function replay(cwd, serial) {
  const env = {HOME: cwd, PATH: process.env.PATH, GIT_CONFIG_NOSYSTEM: "1",
    VEPO_DATA_DIR: join(cwd, "events")};
  execFileSync("git", ["init", "-qb", "main", "--template="], {cwd, env});
  execFileSync("git", ["fast-import", "--quiet"], {cwd, env, input});
  const child = spawn(vepo, ["mcp"], {cwd, env, stdio: ["pipe", "pipe", "inherit"]});
  const closed = once(child, "close");
  const pending = new Map();
  let seq = 0;
  createInterface({input: child.stdout}).on("line", line => {
    const {id, result, error} = JSON.parse(line);
    const request = pending.get(id);
    pending.delete(id);
    if (error) request.reject(Error(error.message));
    else request.resolve(result);
  }).on("close", () => {
    for (const request of pending.values()) request.reject(Error("MCP disconnected"));
  });
  function request(method, params) {
    return new Promise((resolve, reject) => {
      const id = ++seq;
      pending.set(id, {resolve, reject});
      child.stdin.write(JSON.stringify({jsonrpc: "2.0", id, method, params}) + "\n");
    });
  }
  try {
    await request("initialize", {protocolVersion: "2024-11-05", capabilities: {},
      clientInfo: {name: "replay", version: "1"}});
    child.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n');
    const manifests = new Map();
    let calls = 0, replyBytes = 0, results, tail = Promise.resolve();
    const tools = new Proxy({}, {get: (_, key) => args => {
      const run = async () => {
        const name = key.slice("mcp__vepo__".length);
        const reply = await request("tools/call", {name, arguments: args});
        if (name === "vepo_verify") {
          const {delta_id, build_inputs} = reply.structuredContent;
          assert.match(build_inputs.projected_digest, /^[a-f0-9]{64}$/);
          manifests.set(delta_id, build_inputs.projected_digest);
        }
        calls++;
        replyBytes += bytes(reply);
        return reply;
      };
      if (!serial) return run();
      tail = tail.then(run);
      return tail;
    }});
    const start = performance.now();
    await cell(tools, value => { results = value; });
    const elapsedMs = performance.now() - start;
    // Model boundaries are simulated. Count one turn per separate call, or one
    // cell. No model latency, setup, request bytes or protocol framing included.
    console.log(JSON.stringify({mode: serial ? "separate" : "cell", calls,
      modelTurns: serial ? calls : 1, resultBytes: serial ? replyBytes : bytes(results),
      elapsedMs, staleProbes: 1, recoveryRetries: 0, results}));
    assert.deepEqual(results.map(r => [r.pair, r.status, r.exit_code]), [
      ["percent/literal", "passed", 0], ["percent/form", "passed", 0],
      ["plus/literal", "failed", 1], ["plus/form", "passed", 0],
    ]);
    assert.equal(new Set(results.map(r => r.delta_id)).size, 4);
    assert.equal(new Set(results.map(r => r.build_id)).size, 4);
    const inputs = results.map(r => manifests.get(r.delta_id));
    assert.equal(new Set(inputs).size, 4);
    return inputs;
  } finally {
    child.stdin.end();
    const [code] = await closed;
    assert.equal(code, 0);
  }
}

let baseline;
for (const serial of [true, false]) {
  const cwd = mkdtempSync(join(tmpdir(), "vepo-code-mode-"));
  try {
    const inputs = await replay(cwd, serial);
    if (serial) baseline = inputs;
    else assert.deepEqual(inputs, baseline, "different files tested");
  }
  finally { rmSync(cwd, {recursive: true, force: true}); }
}
