import assert from 'node:assert/strict'
import { readFileSync, realpathSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { revision } from '@fixture/sdk/logging'
import ts from 'typescript'

const expected = process.argv[2]
const name = '@fixture/sdk/logging'
const js = realpathSync(fileURLToPath(import.meta.resolve(name)))
const declaration = ts.resolveModuleName(
  name, fileURLToPath(import.meta.url),
  { moduleResolution: ts.ModuleResolutionKind.NodeNext }, ts.sys,
  undefined, undefined, ts.ModuleKind.ESNext
).resolvedModule.resolvedFileName
assert.equal(js, '/work/producer/dist/logging/index.js')
assert.equal(realpathSync(declaration), '/work/producer/dist/logging/index.d.ts')
assert.equal(revision, expected)
assert.ok(readFileSync(declaration, 'utf8').includes('revision: "' + expected + '"'))
console.log('checked', revision)
