// Offline self test of the link gate: a local server plays open, missing, private (404) and login-redirect addresses.
//   node --test web/scripts/check-links.test.mjs
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { mkdtempSync, writeFileSync, mkdirSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { spawn } from 'node:child_process'

const script = join(dirname(fileURLToPath(import.meta.url)), 'check-links.mjs')

function serve() {
  const seen = []
  const server = createServer((req, res) => {
    seen.push(req.url)
    if (req.headers.cookie || req.headers.authorization) { res.writeHead(500); return res.end('credentials were sent') }
    if (req.url === '/ok') { res.writeHead(200); return res.end('ok') }
    if (req.url === '/hop') { res.writeHead(302, { location: '/ok' }); return res.end() }
    if (req.url === '/private') { res.writeHead(404); return res.end('Not Found') }
    if (req.url === '/gone') { res.writeHead(410); return res.end() }
    if (req.url === '/wall') { res.writeHead(403); return res.end() }
    if (req.url === '/to-login') { res.writeHead(302, { location: '/login?next=/to-login' }); return res.end() }
    if (req.url?.startsWith('/login')) { res.writeHead(200); return res.end('login page') }
    res.writeHead(404); res.end()
  })
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve({ server, seen, base: `http://127.0.0.1:${server.address().port}` })))
}

function lesson(files) {
  const dir = mkdtempSync(join(tmpdir(), 'links-'))
  mkdirSync(join(dir, 'parts'))
  for (const [name, text] of Object.entries(files)) writeFileSync(join(dir, 'parts', name), text)
  return dir
}

// Async on purpose: the local test server lives in this process, so a blocking spawn would deadlock.
function run(dir, extra = [], env = {}) {
  return new Promise(resolve => {
    const child = spawn(process.execPath, [script, '--dir', dir, ...extra], { env: { ...process.env, LINK_CHECK_ALLOW_LOCAL: '1', LINK_CHECK_GAP_MS: '0', ...env } })
    let out = ''
    child.stdout.on('data', d => { out += d }); child.stderr.on('data', d => { out += d })
    child.on('close', code => resolve({ code, out }))
  })
}

test('open addresses pass, redirects are followed, and no credentials are sent', async () => {
  const { server, seen, base } = await serve()
  try {
    const dir = lesson({ 'a.json': JSON.stringify({ value: `설치: ${base}/ok 와 ${base}/hop` }, null, 1) })
    const r = await run(dir)
    assert.equal(r.code, 0, r.out)
    assert.match(r.out, /2 open, 0 allowed, 0 failed/)
    assert.ok(seen.includes('/ok') && seen.includes('/hop'))
  } finally { server.close() }
})

test('a private-looking 404, a 410, a bot wall 403 and a login redirect each fail with file, line, address and status', async () => {
  const { server, base } = await serve()
  try {
    const text = ['{', `  "a": "${base}/private",`, `  "b": "${base}/gone",`, `  "c": "${base}/wall",`, `  "d": "${base}/to-login"`, '}'].join('\n')
    const dir = lesson({ 'bad.json': text })
    const r = await run(dir)
    assert.equal(r.code, 1, r.out)
    assert.match(r.out, /FAIL  404 .*\/private\n\s+.*bad\.json:2/)
    assert.match(r.out, /FAIL  410 .*\/gone\n\s+.*bad\.json:3/)
    assert.match(r.out, /FAIL  403 .*\/wall\n\s+.*bad\.json:4/)
    assert.match(r.out, /FAIL  200 \(redirected to login\) .*\/to-login/)
    assert.match(r.out, /0 open, 0 allowed, 4 failed/)
  } finally { server.close() }
})

test('an address with no listener fails as "no answer"', async () => {
  const dir = lesson({ 'x.json': JSON.stringify({ v: 'http://127.0.0.1:9/nothing' }) })
  const r = await run(dir, [], { LINK_CHECK_TIMEOUT_MS: '3000' })
  assert.equal(r.code, 1, r.out)
  assert.match(r.out, /FAIL  no answer/)
})

test('an allowlist entry with a reason does not fail, one without a reason is refused', async () => {
  const { server, base } = await serve()
  try {
    const dir = lesson({ 'w.json': JSON.stringify({ v: `${base}/wall` }) })
    const good = join(dir, 'allow.json')
    writeFileSync(good, JSON.stringify([{ url: `${base}/wall`, reason: 'bot wall, opens in a browser', checked: '2026-12-24' }]))
    const ok = await run(dir, ['--allow', good])
    assert.equal(ok.code, 0, ok.out)
    assert.match(ok.out, /allow 403/)
    const bad = join(dir, 'bad-allow.json')
    writeFileSync(bad, JSON.stringify([{ url: `${base}/wall` }]))
    assert.equal((await run(dir, ['--allow', bad])).code, 2)
  } finally { server.close() }
})

test('placeholders and local addresses are skipped in a real run, archive folders are not scanned', async () => {
  const dir = lesson({ 'p.json': JSON.stringify({ v: 'http://localhost:8188 http://127.0.0.1:3000/x https://example.com/a' }) })
  mkdirSync(join(dir, '_archive'))
  writeFileSync(join(dir, '_archive', 'old.json'), JSON.stringify({ v: 'https://nope.invalid/x' }))
  const r = await run(dir, [], { LINK_CHECK_ALLOW_LOCAL: '' })
  assert.equal(r.code, 0, r.out)
  assert.match(r.out, /0 unique addresses/)
})
