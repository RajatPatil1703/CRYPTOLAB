export const VISUAL_PREVIEW_LIMIT = 256
export const clampIndex = (index, count) => Math.max(0, Math.min(Math.max(0, count - 1), Number.isFinite(index) ? Math.trunc(index) : 0))
export function playbackTransition(index, count, action) {
  if (action === 'next' || action === 'tick') return clampIndex(index + 1, count)
  if (action === 'previous') return clampIndex(index - 1, count)
  if (action === 'finish') return clampIndex(count - 1, count)
  if (action === 'restart') return 0
  return clampIndex(Number(action), count)
}
export const formatValue = (value) => value == null ? 'Not available' : typeof value === 'object' ? JSON.stringify(value) : String(value)
export const asciiLetters = (text = '') => text.toUpperCase().replace(/[^A-Z]/g, '')
export function normalizeFrame(raw = {}, index = 0) {
  const title = raw.title || (raw.input_pair ? 'Playfair pair ' + raw.input_pair : raw.input_block ? 'Process block ' + raw.step : raw.input_hex ? 'XOR byte ' + raw.step : raw.original_character ? 'Transform ' + raw.original_character : raw.input_character ? 'Map ' + raw.input_character : 'Step ' + (index + 1))
  const calculation = raw.calculation || raw.formula || (raw.input_pair ? raw.input_pair + ' → ' + raw.output_pair : raw.input_block ? raw.input_block + ' → ' + raw.output_block : raw.input_hex ? raw.input_hex + ' XOR ' + raw.keystream_hex + ' = ' + raw.output_hex : raw.mapping || '')
  return { ...raw, number: index + 1, title, calculation, detail: raw.detail || raw.explanation || '', raw }
}
function inverseMapping(mapping) { const inverse = new Array(mapping.length); mapping.forEach((source, target) => { inverse[source] = target }); return inverse }
function movementFrames(input, output, sourceForOutput, columns, label) {
  const count = Math.min(output.length, VISUAL_PREVIEW_LIMIT)
  const frames = []
  for (let target = 0; target < count; target++) {
    const source = sourceForOutput[target]
    frames.push(normalizeFrame({ title: label + ' · output position ' + (target + 1), calculation: input[source] + ': input ' + (source + 1) + ' → output ' + (target + 1),
      detail: 'Highlighting a character movement derived from the computed permutation.',
      visual: { kind: 'movement', input: input.split(''), output: output.split(''), sourceIndex: source, targetIndex: target, sourceForOutput, columns, reveal: target + 1, derived: true } }, frames.length))
  }
  if (output.length > count) frames.push(normalizeFrame({ title: 'Complete output', calculation: output, detail: 'The animation previews the first ' + count + ' of ' + output.length + ' characters; the computed output is complete.',
    visual: { kind: 'movement', input: input.split(''), output: output.split(''), sourceForOutput, columns, reveal: output.length, derived: true, truncated: true } }, frames.length))
  return frames
}
export function getVisualizationFrames(slug, result, inputs = {}, operation = 'demo') {
  if (!result) return []
  const summary = result.summary || {}
  if (slug === 'columnar' && summary.output_text) {
    const input = summary.normalized_input, output = summary.output_text
    const width = summary.keyword.length
    const order = summary.column_order.map((value) => value - 1)
    const encryptionMap = order.flatMap((column) => Array.from({ length: Math.max(0, Math.ceil((input.length - column) / width)) }, (_, row) => row * width + column))
    const mapping = operation === 'decrypt' ? inverseMapping(encryptionMap) : encryptionMap
    return movementFrames(input, output, mapping, width, operation === 'decrypt' ? 'Reconstruct row' : 'Read sorted column')
  }
  if (slug === 'double-transposition' && summary.output_text) {
    const output = summary.output_text
    const input = asciiLetters(inputs.text).padEnd(output.length, 'X')
    const [rows, columns] = summary.grid_shape
    const blockSize = rows * columns
    const forward = Array.from({ length: output.length }, (_, i) => Math.floor(i / blockSize) * blockSize + (summary.row_order[Math.floor((i % blockSize) / columns)] - 1) * columns + summary.column_order[i % columns] - 1)
    const mapping = operation === 'decrypt' ? inverseMapping(forward) : forward
    return movementFrames(input, output, mapping, columns, 'Permute row and column')
  }
  if (slug === 'transposition' && result.execution_steps?.length) {
    return result.execution_steps.flatMap((block) => block.calculations.map((move) => normalizeFrame({
      title: 'Block ' + block.step + ' · move ' + move.character,
      calculation: 'Input ' + move.input_position + ' → output ' + move.output_position,
      visual: { kind: 'movement', input: block.input_block.split(''), output: block.output_block.split(''), sourceIndex: move.input_position - 1,
        targetIndex: move.output_position - 1, reveal: move.output_position, columns: block.input_block.length,
        sourceForOutput: block.calculations.map((item) => item.input_position - 1), derived: true },
    })))
  }
  return (result.execution_steps?.length ? result.execution_steps : result.steps || []).map(normalizeFrame)
}
const kinds = {
  caesar: 'alphabet', monoalphabetic: 'alphabet', playfair: 'playfair', hill: 'hill', transposition: 'movement', columnar: 'movement', 'double-transposition': 'movement',
  rc4: 'xor', 'rc4-ksa': 'permutation', a51: 'lfsr', present: 'present', 'sha512-trace': 'sha-registers',
  sha512: 'hash', sha3: 'hash', hmac: 'mac', mac: 'mac', ascon: 'aead',
  'ecc-arithmetic': 'curve', ecc: 'curve', ecdh: 'curve', 'ecdsa-numeric': 'curve', ecdsa: 'signature',
  'diffie-hellman': 'exchange', elgamal: 'math', rsa: 'math', 'rsa-numeric': 'math', 'rsa-signature-numeric': 'math', 'rsa-signature': 'signature',
  password: 'password', otp: 'otp', mfa: 'policy', 'zero-knowledge': 'math',
  'access-control': 'policy', rbac: 'policy', 'cloud-iam': 'policy', 'zero-trust': 'policy', firewall: 'policy', ids: 'policy', 'bearer-token': 'policy',
  jwt: 'jwt', oauth: 'pkce', x509: 'certificate', kdc: 'kdc', 'ml-kem': 'pqc', 'ml-dsa': 'pqc',
  'caesar-analysis': 'candidates', 'frequency-analysis': 'frequency',
  pgp: 'protocol', smime: 'protocol', ssl: 'protocol', tls: 'protocol', ssh: 'protocol', kerberos: 'protocol', sso: 'protocol',
  ipsec: 'protocol', ike: 'protocol', wpa2: 'protocol', wpa3: 'protocol', '5g-aka': 'protocol', distributed: 'protocol',
}
export const visualizationKind = (slug) => kinds[slug] || 'workflow'
export function getVisualizationModel(slug, result, inputs = {}, operation = 'demo', frame = {}) {
  const raw = frame.raw || frame
  return { slug, kind: raw.visual?.kind || visualizationKind(slug), result, summary: result?.summary || {}, inputs, operation, frame, raw,
    visual: raw.visual || null, verdict: result?.allowed ?? result?.verified ?? result?.matches }
}
export function hexBits(value, width) {
  try {
    return BigInt('0x' + String(value).replace(/^0x/, '')).toString(2).padStart(width, '0').slice(-width).split('')
  } catch { return [] }
}
export function numberBits(value, width) {
  return Number.isFinite(Number(value)) ? Math.trunc(Number(value)).toString(2).padStart(width, '0').slice(-width).split('') : []
}
export function visibleWindow(length, active = 0, columns = 8, limit = 64) {
  const pageSize = Math.max(columns, Math.floor(limit / columns) * columns)
  const start = Math.max(0, Math.floor(clampIndex(active, length) / pageSize) * pageSize)
  return { start, end: Math.min(length, start + pageSize) }
}
const curveCache = new Map()
export function finiteCurvePoints(p, a, b) {
  if (!Number.isInteger(p) || p < 5 || p > 101 || !Number.isFinite(a) || !Number.isFinite(b)) return []
  const key = [p, a, b].join(',')
  if (curveCache.has(key)) return curveCache.get(key)
  const points = []
  for (let x = 0; x < p; x++) for (let y = 0; y < p; y++) if (((y * y - x * x * x - a * x - b) % p + p) % p === 0) points.push([x, y])
  if (curveCache.size > 24) curveCache.clear()
  curveCache.set(key, points)
  return points
}

