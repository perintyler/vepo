// Run as one Code Mode cell in the disposable query codec fixture from replay.mjs.
const assert = (ok, why) => { if (!ok) throw Error(why); };
const id = value => /^[0-9a-f]{64}$/.test(value);
async function call(name, args) {
  const reply = await tools["mcp__vepo__vepo_" + name](args);
  assert(!reply.isError, name + " failed: " + reply.structuredContent?.code);
  return reply.structuredContent;
}

const seed = await call("delta_create", {name: "codec"});
const choices = await Promise.all([
  ["percent", "encode.js", "encodeURIComponent(s)"],
  ["plus", "encode.js", 'encodeURIComponent(s).replaceAll("%20", "+")'],
  ["literal", "decode.js", "decodeURIComponent(s)"],
  ["form", "decode.js", 'decodeURIComponent(s.replaceAll("+", " "))'],
].map(async ([delta, path, expr]) => {
  const fork = await call("delta_create", {name: delta, from: seed.delta_id});
  const before = await call("read", {delta: fork.delta_id, path});
  assert(id(fork.delta_id) && before.delta_id === fork.delta_id &&
    before.content === "module.exports = s => s;\n", "unexpected base");
  const edit = {delta, path, expected_delta_id: before.delta_id,
    content: "module.exports = s => " + expr + ";\n"};
  const saved = await call("edit", edit);
  assert(id(saved.delta_id) && saved.parent_delta_id === before.delta_id, "wrong parent");
  if (delta === "percent") {
    const retry = await tools.mcp__vepo__vepo_edit({...edit, content: before.content});
    assert(retry.isError && retry.structuredContent?.code === "STALE_READ", "missing guard");
    const now = await call("read", {delta, path});
    assert(now.delta_id === saved.delta_id && now.content === edit.content, "lost edit");
  }
  return {delta, revision: saved.delta_id};
}));

const pairs = choices.slice(0, 2).flatMap(a => choices.slice(2).map(b => [a, b]));
const results = await Promise.all(pairs.map(async ([a, b]) => {
  const pair = a.delta + "/" + b.delta, deltas = [a.revision, b.revision];
  let delta_id;
  try {
    const preview = await call("compose", {deltas, as_ref: a.delta + "-" + b.delta});
    if (preview.status !== "clean") return {pair, deltas, status: preview.status};
    assert(id(preview.delta_id) && JSON.stringify(preview.pinned_delta_ids) === JSON.stringify(deltas),
      "wrong composition");
    delta_id = preview.delta_id;
    const check = await call("verify", {deltas: [delta_id], command: ["node", "test.js"]});
    const {build_id, status, verified, exit_code} = check;
    assert(check.delta_id === delta_id && id(build_id), "unbound check");
    assert(verified === (status === "passed"), "inconsistent result");
    return {pair, delta_id, build_id, status, exit_code};
  } catch (error) {
    // Retry composition or verification with these IDs, without editing again.
    return {pair, deltas, delta_id, status: "error", reason: error.message};
  }
}));
text(results);
