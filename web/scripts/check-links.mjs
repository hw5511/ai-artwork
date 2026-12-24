// Link gate: every http(s) address a student can see in the lesson content must open without a login.
// Sends no cookie and no token. One request per unique address, at most 2 request starts per second.
// A non-2xx answer (after redirects) or a redirect to a login page fails the gate (exit 1) and stops the deploy.
//
//   node web/scripts/check-links.mjs                      scan web/src/content (parts + sessions, not _archive)
//   node web/scripts/check-links.mjs --dir <folder>       scan another folder of .json files (used by the self test)
//   node web/scripts/check-links.mjs --list               print the addresses and where they are, send nothing
//
// Addresses that a person verified in a browser but that answer scripts with a bot wall go in
// link-allowlist.json (url, reason, checked date). An entry is still requested and reported, it just does not fail.
// LINK_CHECK_ALLOW_LOCAL=1 stops skipping localhost addresses (only the offline self test sets it).
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs'
import { join, dirname, resolve, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const root = resolve(here, '..')
const args = process.argv.slice(2)
const argVal = name => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined }
const listOnly = args.includes('--list')
const scanDir = resolve(argVal('--dir') ?? join(root, 'src/content'))
const allowFile = resolve(argVal('--allow') ?? join(here, 'link-allowlist.json'))
const GAP_MS = Number(process.env.LINK_CHECK_GAP_MS ?? 500) // 500 ms = at most 2 request starts per second
const TIMEOUT_MS = Number(process.env.LINK_CHECK_TIMEOUT_MS ?? 20000)
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'

// ASCII only, so Korean particles glued to an address ("https://x.com을") are not swallowed.
const URL_RE = /https?:\/\/[A-Za-z0-9\-._~:/?#[\]@!$&'()*+,;=%]+/g
const SKIP_HOST = /^(localhost|127\.\d+\.\d+\.\d+|0\.0\.0\.0|\[::1\]|.*\.local|.*\.internal|(.*\.)?example\.(com|org|net)|.*\.test|.*\.invalid)$/i
const LOGIN_PATH = /\/(log-?in|sign-?in|signin|sso|oauth2?\/authorize|auth\/login|accounts\/login)(\/|\?|$)/i
const LOGIN_HOST = /^(accounts\.google\.com|login\.microsoftonline\.com|github\.com\/login)$/i

function walk(dir) {
  const out = []
  for (const name of readdirSync(dir)) {
    if (name === '_archive' || name === 'node_modules') continue
    const p = join(dir, name)
    if (statSync(p).isDirectory()) out.push(...walk(p))
    else if (name.endsWith('.json')) out.push(p)
  }
  return out
}

function trimUrl(raw) {
  let u = raw.replace(/[.,;:!?'"]+$/, '')
  // drop a closing bracket that has no opening one inside the address ("(https://x.com/a)")
  while (u.endsWith(')') && !u.includes('(')) u = u.slice(0, -1).replace(/[.,;:!?'"]+$/, '')
  return u
}

if (!existsSync(scanDir)) { console.log(`scan folder not found: ${scanDir}`); process.exit(2) }
const found = new Map() // url -> [{file, line}]
let skipped = 0
for (const file of walk(scanDir)) {
  const lines = readFileSync(file, 'utf8').split('\n')
  lines.forEach((text, i) => {
    for (const m of text.matchAll(URL_RE)) {
      const url = trimUrl(m[0])
      let host
      try { host = new URL(url).hostname } catch { host = '' }
      if (!host || (SKIP_HOST.test(host) && !process.env.LINK_CHECK_ALLOW_LOCAL)) { skipped++; continue }
      if (!found.has(url)) found.set(url, [])
      found.get(url).push({ file: relative(resolve(root, '..'), file).replaceAll('\\', '/'), line: i + 1 })
    }
  })
}

const allow = new Map()
if (existsSync(allowFile)) {
  for (const e of JSON.parse(readFileSync(allowFile, 'utf8'))) {
    if (!e.url || !e.reason || !e.checked) { console.log(`link-allowlist.json: entry needs url, reason, checked: ${JSON.stringify(e)}`); process.exit(2) }
    allow.set(e.url, e)
  }
}

console.log(`links: ${found.size} unique addresses, ${[...found.values()].reduce((n, v) => n + v.length, 0)} places, ${skipped} local/placeholder skipped`)
if (listOnly) {
  for (const [url, locs] of found) console.log(`${url}\n    ${locs.map(l => `${l.file}:${l.line}`).join(' ')}`)
  process.exit(0)
}

const sleep = ms => new Promise(r => setTimeout(r, ms))
async function probe(url) {
  const ctl = new AbortController()
  const timer = setTimeout(() => ctl.abort(), TIMEOUT_MS)
  try {
    const res = await fetch(url, { method: 'GET', redirect: 'follow', credentials: 'omit', signal: ctl.signal, headers: { 'user-agent': UA, accept: 'text/html,application/pdf,*/*;q=0.8' } })
    try { await res.body?.cancel() } catch {}
    const final = res.url || url
    let login = false
    try { const f = new URL(final), o = new URL(url); login = (LOGIN_PATH.test(f.pathname) && !LOGIN_PATH.test(o.pathname)) || (LOGIN_HOST.test(f.hostname) && f.hostname !== o.hostname) } catch {}
    return { status: res.status, final, login, ok: res.status >= 200 && res.status < 300 && !login }
  } catch (e) {
    const why = e?.name === 'AbortError' ? `timeout ${TIMEOUT_MS / 1000}s` : (e?.cause?.code ?? e?.message ?? 'error')
    return { status: 0, final: url, login: false, ok: false, why }
  } finally { clearTimeout(timer) }
}

let failed = 0, allowed = 0, passed = 0
let first = true
for (const [url, locs] of found) {
  if (!first) await sleep(GAP_MS)
  first = false
  const r = await probe(url)
  const place = locs.map(l => `${l.file}:${l.line}`).join(' ')
  const detail = r.status ? `${r.status}${r.login ? ' (redirected to login)' : ''}${r.final !== url ? ` -> ${r.final}` : ''}` : `no answer (${r.why})`
  if (r.ok) { passed++; console.log(`  ok    ${r.status}  ${url}`); continue }
  const a = allow.get(url)
  if (a) { allowed++; console.log(`  allow ${detail}  ${url}\n        ${place}\n        reason: ${a.reason} (checked ${a.checked})`); continue }
  failed++
  console.log(`  FAIL  ${detail}  ${url}\n        ${place}`)
}
for (const url of allow.keys()) if (!found.has(url)) console.log(`  note  allowlist entry not in the content any more: ${url}`)
console.log(`links: ${passed} open, ${allowed} allowed, ${failed} failed`)
// Not process.exit(): on Windows it can abort (0xC0000409) while fetch connections are still closing.
process.exitCode = failed ? 1 : 0
