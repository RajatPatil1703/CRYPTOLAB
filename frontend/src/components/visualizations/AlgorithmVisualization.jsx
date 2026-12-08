import { useEffect, useId, useMemo, useState } from 'react'
import { ArrowRight, ShieldCheck, LockKeyhole, KeyRound, Binary, Network } from 'lucide-react'
import PlaybackControls from './PlaybackControls.jsx'
import { clampIndex, finiteCurvePoints, formatValue, getVisualizationFrames, getVisualizationModel, numberBits, visibleWindow } from './visualModels.js'
import './learningVisuals.css'

const short = (value, limit = 44) => { const text = formatValue(value); return text.length > limit ? text.slice(0, limit) + '…' : text }
function ValueCard({ label, value, active = false, tone = '' }) {
  return <div className={'learning-value ' + tone + (active ? ' learning-active' : '')}><span>{label}</span><strong key={formatValue(value)} className="learning-value-change" title={formatValue(value)}>{short(value)}</strong></div>
}
function StageFlow({ nodes, active = 0 }) {
  return <div className="learning-stages">{nodes.map((node, index) => <div className="learning-stage-wrap" key={index}><ValueCard label={node.label} value={node.value} active={index === active} tone={node.tone || ''} />{index < nodes.length - 1 && <ArrowRight className="learning-flow-arrow" size={16} aria-hidden="true" />}</div>)}</div>
}
function TileGrid({ values = [], columns = 8, active = [], target = [], label, focus = 0, reveal = values.length, limit = 64 }) {
  const window = visibleWindow(values.length, focus, columns, limit)
  return <div className="learning-tile-section"><h4>{label}</h4><div className="learning-grid-scroll"><div className="learning-tiles" style={{ gridTemplateColumns: 'repeat(' + Math.min(columns, Math.max(1, values.length)) + ', minmax(22px, 1fr))' }}>
    {values.slice(window.start, window.end).map((value, i) => { const index = window.start + i; return <div key={index} title={'Position ' + (index + 1) + ': ' + formatValue(value)} className={'learning-tile' + (active.includes(index) ? ' learning-source' : '') + (target.includes(index) ? ' learning-target' : '') + (index >= reveal ? ' learning-unrevealed' : '')}><small>{index + 1}</small><b>{formatValue(value)}</b></div> })}
  </div></div>{values.length > window.end - window.start && <p className="learning-note">Showing positions {window.start + 1}–{window.end} of {values.length}; the active position determines the visible window.</p>}</div>
}
function AlphabetView({ model }) {
  const raw = model.raw, result = model.result
  const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('')
  const input = (raw.original_character || raw.input_character || '').toUpperCase()
  const output = (raw.result_character || raw.output_character || '').toUpperCase()
  const key = result.key || model.inputs.key || ''
  const suppliedShift = Number(result.normalized_key ?? model.inputs.key ?? 0)
  const shift = model.slug === 'caesar' && model.operation === 'decrypt' ? -suppliedShift : suppliedShift
  const mapped = model.slug === 'monoalphabetic' ? String(key).toUpperCase().split('') : alphabet.map((_, i) => alphabet[(i + shift + 26) % 26])
  const sourceIndex = model.slug === 'monoalphabetic' && model.operation === 'decrypt' ? mapped.indexOf(input) : alphabet.indexOf(input)
  return <><StageFlow nodes={[{ label: 'Input character', value: input || raw.original_character || raw.input_character }, { label: 'Operation', value: model.slug === 'caesar' ? 'shift ' + shift + ' (mod 26)' : 'fixed alphabet mapping' }, { label: 'Output character', value: output || raw.result_character || raw.output_character }]} active={1} />
    <div className="learning-alphabet">{alphabet.map((letter, i) => <div key={letter} className={i === sourceIndex ? 'learning-source' : ''}><b>{letter}</b><span>{model.operation === 'decrypt' ? '↑' : '↓'}</span><b>{mapped[i] || '?'}</b></div>)}</div><p className="learning-note">The highlighted column links the current input to the fixed mapping. Nonletters are preserved by the cipher.</p></>
}
function PlayfairView({ model }) {
  const data = model.result, raw = model.raw
  const input = String(raw.input_pair || ''), output = String(raw.output_pair || '')
  const cells = (data.matrix || []).flat()
  const positions = (letters) => cells.map((letter, index) => letters.includes(letter) ? index : -1).filter((i) => i >= 0)
  return <><StageFlow nodes={[{ label: 'Current digraph', value: input }, { label: 'Rule', value: String(raw.rule || 'prepare digraphs').replaceAll('_', ' ') }, { label: 'Transformed pair', value: output }]} active={1} />
    <div className="learning-playfair-grid"><TileGrid values={cells} columns={5} active={positions(input)} target={positions(output)} label="Keyword matrix · green input, blue output" /></div><p className="learning-note">Watch the highlighted cells move horizontally, vertically, or to the other rectangle corners. I and J share one cell.</p></>
}
function HillView({ model }) {
  const [selectedRow, setSelectedRow] = useState(0)
  const raw = model.raw, matrix = raw.matrix || model.result.effective_matrix || []
  const row = Math.min(selectedRow, Math.max(0, matrix.length - 1))
  const vector = raw.input_vector || [], output = raw.output_vector || []
  const calculation = raw.calculations?.[row]
  return <><div className="learning-matrix-product"><div><h4>Key matrix · select a row</h4><div className="learning-matrix" style={{ gridTemplateColumns: 'repeat(' + Math.max(1, matrix.length) + ', 1fr)' }}>{matrix.flatMap((values, r) => values.map((value, c) => <button type="button" key={r + ',' + c} aria-label={'Inspect matrix row ' + (r + 1) + ', column ' + (c + 1)} aria-pressed={r === row} className={r === row ? 'learning-source' : ''} onClick={() => setSelectedRow(r)}>{value}</button>))}</div></div><span>×</span><TileGrid values={vector} columns={1} label={'Input ' + (raw.input_block || '')} /><span>→</span><TileGrid values={output} columns={1} target={[row]} label={'Output ' + (raw.output_block || '')} /></div>
    <div className="learning-equation">{calculation ? (calculation.multiplications || []).join(' + ') + ' ≡ ' + calculation.modulo_result + ' (mod 26)' : 'Select an execution block to inspect its matrix arithmetic.'}</div><p className="learning-note">One matrix row produces one output number. A = 0 through Z = 25.</p></>
}
function MovementView({ model }) {
  const visual = model.visual
  if (!visual) return <WorkflowView model={model} />
  return <><TileGrid label="Input positions" values={visual.input} columns={visual.columns || 8} active={visual.sourceIndex == null ? [] : [visual.sourceIndex]} focus={visual.sourceIndex || 0} /><div className="learning-move-bridge"><ValueCard label="Source position" value={visual.sourceIndex == null ? 'Complete' : visual.sourceIndex + 1} active /><ArrowRight size={20} /><ValueCard label="Output position" value={visual.targetIndex == null ? 'Complete' : visual.targetIndex + 1} active tone="learning-blue" /></div>
    <TileGrid label="Output positions" values={visual.output} columns={visual.columns || 8} target={visual.targetIndex == null ? [] : [visual.targetIndex]} focus={visual.targetIndex || 0} reveal={visual.reveal} /><p className="learning-note">The character keeps its identity; only its position changes. {visual.truncated ? 'This bounded animation previews part of a long message; the final output is complete.' : 'Movement is derived from the computed permutation.'}</p></>
}
function XorView({ model }) {
  const raw = model.raw
  const rows = [['Input byte', raw.input_hex], ['Keystream', raw.keystream_hex], ['Output byte', raw.output_hex]]
  return <><div className="learning-xor">{rows.map(([label, hex], index) => <div key={label}><span>{label}</span><code>{hex || '—'}</code><div className="learning-bit-row">{numberBits(parseInt(hex || '0', 16), 8).map((bit, i) => <b key={i} className={index === 2 ? 'learning-target' : ''}>{bit}</b>)}</div>{index === 0 && <strong className="learning-xor-sign">XOR</strong>}</div>)}</div><p className="learning-note">Each output bit is 1 when the input and keystream bits differ. Applying the same keystream again recovers the input.</p></>
}
function PermutationView({ model }) {
  const data = model.visual
  if (!data) return <WorkflowView model={model} />
  return <><div className="learning-move-bridge"><ValueCard label={data.phase + ' index i'} value={data.i} active /><b>↔</b><ValueCard label="Index j" value={data.j} active tone="learning-blue" />{data.output != null && <ValueCard label="Output symbol" value={data.output} />}</div>
    <TileGrid values={data.before} columns={Math.min(8, data.before.length)} active={[data.i]} target={[data.j]} focus={data.i} label="State before swap · labels are one-based positions" />
    <TileGrid values={data.state} columns={Math.min(8, data.state.length)} active={[data.i]} target={[data.j]} focus={data.i} label="State after swap" /><p className="learning-note">Indices i and j above are zero-based algorithm indices. Highlighted entries exchange places; the array remains a permutation.</p></>
}
function LfsrView({ model }) {
  const visual = model.visual
  const last = [...(model.result.steps || [])].reverse().find((item) => item.visual?.kind === 'lfsr')?.visual
  const states = visual?.registers || (/Mix/i.test(model.raw.title) ? model.summary.loaded_registers : /Warm/i.test(model.raw.title) ? model.summary.warmed_registers : last?.registers) || []
  return <><div className="learning-register-header"><ValueCard label="Majority bit" value={visual?.majority ?? 'initialization'} /><ValueCard label="Output bit" value={visual?.output_bit ?? 'see burst summary'} active /></div>
    {states.map((value, index) => { const width = [19, 22, 23][index], clock = [8, 10, 10][index]; const previous = visual?.previous?.[index]; return <div className={'learning-lfsr ' + (visual?.clocked?.includes(index) ? 'learning-clocked' : '')} key={index}><h4>R{index + 1} · {width} bits {visual?.clocked?.includes(index) ? '· CLOCKED' : ''}</h4><div className="learning-bit-row">{numberBits(value, width).map((bit, position) => <span key={position} title={'Bit ' + (width - position - 1)} className={(width - position - 1 === clock ? 'learning-clock-bit ' : '') + (previous != null && bit !== numberBits(previous, width)[position] ? 'learning-changed' : '')}>{bit}</span>)}</div></div> })}
    <p className="learning-note">MSB is on the left. Yellow marks the clock tap; highlighted registers advance on this majority-clock decision. Only computed states are shown.</p></>
}
function PresentView({ model }) {
  const visual = model.visual
  const rows = visual ? [['Round input', visual.input], ['After AddRoundKey', visual.after_key], ['After S-box layer', visual.after_sbox], ['After bit permutation', visual.after_permutation]] : [[/Inverse/i.test(model.frame.title) ? 'Recovered inverse-round state' : 'Current computed state', model.frame.calculation || model.summary.output_block]]

  return <>{rows.map(([label, value], index) => <TileGrid key={label} label={label} values={String(value || '').split('')} columns={16} target={index === rows.length - 1 ? Array.from({ length: 16 }, (_, i) => i) : []} />)}<p className="learning-note">Each tile is a 4-bit hexadecimal nibble. Encryption round views expose actual key addition, substitution and permutation values; inverse rounds show their computed recovered state.</p></>
}
function ShaRegistersView({ model }) {
  const visual = model.visual
  if (visual?.registers) return <><div className="learning-word-grid">{visual.registers.map((word, index) => <ValueCard key={index} label={'Register ' + 'abcdefgh'[index]} value={word} active />)}</div><StageFlow nodes={[{ label: 'W[t]', value: visual.schedule }, { label: 'K[t]', value: visual.constant }, { label: 'T1', value: visual.t1 }, { label: 'T2', value: visual.t2 }]} active={2} /><p className="learning-note">All values are actual 64-bit words after round {visual.round}. Addition wraps modulo 2⁶⁴.</p></>
  const match = model.frame.title.match(/W\[(\d+)\]/)
  const wordIndex = match ? Number(match[1]) : 0
  return <><TileGrid label="Computed message schedule · hexadecimal words" values={model.summary.schedule_words || []} columns={2} limit={8} active={[wordIndex]} focus={wordIndex} /><p className="learning-note">Use playback or the timeline to reach the 80 compression-round states. Schedule expansion and round-state values come from the explicit SHA-512 implementation.</p></>
}
function CurveView({ model }) {
  const data = model.visual?.kind === 'ec-point' ? model.visual : null
  const p = Number(data?.p ?? model.result.curve?.p ?? model.inputs.p), a = Number(data?.a ?? model.result.curve?.a ?? model.inputs.a), b = Number(model.result.curve?.b ?? model.inputs.b)
  const points = model.result.curve_points || finiteCurvePoints(p, a, b)
  const summary = model.summary
  const selected = data ? [[data.left, 'P', '#b4e56b'], [data.right, 'Q', '#f3ce65'], [data.result, 'R', '#65c8ef']] : [[model.result.base_point || summary.P || (model.inputs.gx != null ? [Number(model.inputs.gx), Number(model.inputs.gy)] : null), 'G/P', '#b4e56b'], [model.result.public_key || summary.public_point || summary.alice_public || summary.Q, 'Q/A', '#f3ce65'], [model.result.recovered_point || summary.result_point || summary.verification_point || summary.alice_shared, 'R/S', '#65c8ef']]
  const position = (point) => [30 + Number(point[0]) / Math.max(1, p - 1) * 260, 280 - Number(point[1]) / Math.max(1, p - 1) * 250]
  return <>{model.slug === 'ecdh' && <ExchangeView model={model} />}<div className="learning-curve-layout">{Number.isFinite(p) && <svg viewBox="0 0 320 310" role="img" aria-label="Finite-field elliptic curve with active operands and result"><path d="M30 18V280H306" fill="none" stroke="#536783" />{points.map((point) => <circle key={point.join(',')} cx={position(point)[0]} cy={position(point)[1]} r={2.8} fill="#536783" />)}{selected.map(([point, label, color], index) => Array.isArray(point) && point.length === 2 && <g key={label}><circle cx={position(point)[0]} cy={position(point)[1]} r={5} fill={color} /><text x={Math.min(293, position(point)[0] + 7)} y={Math.max(13, position(point)[1] - 7 - index * 9)} fill={color}>{label}</text></g>)}<text x="30" y="299">0</text><text x="279" y="299">{p - 1}</text></svg>}
    <div>{selected.map(([point, label, color]) => <ValueCard key={label} label={label + ' · computed point'} value={point == null ? 'O (infinity)' : point} active={!!data} tone="learning-point-value" />)}</div></div><p className="learning-note">Discrete modular points, not a continuous real-valued curve. {points.length ? 'Green/yellow are operands; blue is the computed result.' : 'Only selected points are shown for large fields.'} O is the group identity.</p></>
}
function ExchangeView({ model }) {
  const { result: data, summary: s } = model
  const alice = s.alice_public ?? data.public_alice, bob = s.bob_public ?? data.public_bob
  const left = s.alice_shared ?? data.shared_alice, right = s.bob_shared ?? data.shared_bob
  return <div className="learning-exchange"><div><h4>Alice</h4><ValueCard label="Public value sent" value={alice} active={/Alice/i.test(model.frame.title)} /><ValueCard label="Derived shared value" value={left} /></div><div className="learning-exchange-arrows"><span>public exchange</span><b>⇄</b><span>private inputs stay local</span></div><div><h4>Bob</h4><ValueCard label="Public value sent" value={bob} active={/Bob/i.test(model.frame.title)} /><ValueCard label="Derived shared value" value={right} /></div></div>
}
function MathView({ model }) {
  const s = model.summary, data = model.result, inputs = model.inputs
  let nodes
  if (model.slug === 'zero-knowledge') nodes = [{ label: 'Public y', value: s.public_value }, { label: 'Commitment', value: s.commitment }, { label: 'Challenge', value: s.challenge }, { label: 'Response', value: s.response }, { label: 'gˢ vs t·yᶜ', value: [s.left, s.right] }]
  else if (model.slug === 'elgamal') nodes = [{ label: 'Public y', value: data.public_key?.y }, { label: 'Ciphertext pair', value: data.ciphertext }, { label: 'Recover M', value: data.recovered_message }]
  else if (model.slug === 'rsa-signature-numeric') nodes = [{ label: 'Digest M', value: s.digest }, { label: 'Sign with d', value: s.private_exponent ?? 'verification only' }, { label: 'Signature', value: s.signature }, { label: 'Public check', value: s.recovered_digest }]
  else nodes = [{ label: 'Modulus n', value: s.n ?? data.n }, { label: 'Public exponent e', value: s.public_exponent ?? data.e }, { label: 'Private exponent d', value: s.private_exponent ?? data.d }, { label: 'Ciphertext', value: s.ciphertext ?? data.ciphertext }, { label: 'Recovered message', value: s.recovered_message ?? data.recovered_text }]
  return <><StageFlow nodes={nodes} active={/recover|decrypt|verify/i.test(model.frame.title) ? nodes.length - 1 : /sign|encrypt/i.test(model.frame.title) ? Math.min(2, nodes.length - 1) : 0} /><div className="learning-equation" key={model.frame.number}>{model.frame.calculation}</div><p className="learning-note">The cards summarize the completed computation. Playback focuses the exact key arithmetic, exponentiation or proof step shown below.</p></>
}
function DigestView({ model }) {
  const s = model.summary, data = model.result
  const digest = data.digest || s.digest || data.tag || s.derived_key || ''
  let nodes
  if (model.kind === 'mac') nodes = [{ label: 'Key preprocessing', value: data.block_bytes ? data.block_bytes + '-byte block' : data.cipher }, { label: model.slug === 'hmac' ? 'Inner hash' : 'CMAC block processing', value: data.inner_digest || data.cipher }, { label: 'Authentication tag', value: data.tag }]
  else if (model.kind === 'password') nodes = [{ label: 'Salt', value: s.salt }, { label: 'PBKDF2 work', value: s.iterations + ' iterations' }, { label: 'Stored verifier', value: s.derived_key }, { label: 'Candidate', value: s.candidate_matches ? 'match' : 'mismatch' }]
  else nodes = [{ label: 'Input', value: (data.input_bytes ?? s.message_bytes ?? 0) + ' bytes' }, { label: model.slug === 'sha3' ? 'Absorb / permute / squeeze' : 'Pad / expand / compress', value: data.parameters || 'See trace' }, { label: 'Final digest', value: digest }]
  return <><StageFlow nodes={nodes} active={Math.min(nodes.length - 1, model.index)} /><TileGrid values={String(digest).match(/.{1,2}/g) || []} columns={8} label="Completed digest / tag bytes (hex)" target={[]} /><p className="learning-note">Workflow overview: the primitive was computed server-side. These final bytes are real; unexposed internal rounds or PBKDF2 iterations are not animated as fabricated states.</p></>
}
function OtpView({ model }) {
  const s = model.summary
  return <><StageFlow nodes={[{ label: s.kind === 'HOTP' ? 'Counter' : 'Time / period', value: s.moving_factor }, { label: 'HMAC + truncation', value: 'offset ' + s.dynamic_offset }, { label: 'OTP', value: s.code }]} active={Math.min(2, model.index)} /><TileGrid values={String(s.code || '').split('')} columns={Number(s.digits) || 6} target={Array.from({ length: Number(s.digits) || 6 }, (_, i) => i)} label="Computed one-time password" /><p className="learning-note">The decimal digits are the actual generated code. A verification window changes which moving factors may be accepted.</p></>
}
function PolicyView({ model }) {
  const s = model.summary
  const checks = s.checks || (model.slug === 'mfa' ? { 'Password factor': s.password_factor, 'Possession factor': s.possession_factor } : model.slug === 'bearer-token' ? { 'Token matches': s.token_matches, 'Scope allowed': s.scope_valid, 'Token fresh': s.fresh } : {})
  const matrix = s.access_matrix
  if (model.slug === 'ids') return <><div className="learning-checks">{Object.entries(s.failed_attempts || {}).map(([source, count]) => <ValueCard key={source} label={source + ' · failed attempts'} value={count + ' / threshold ' + (model.inputs.threshold || 5)} active={Number(count) >= Number(model.inputs.threshold || 5)} />)}</div><div className={'learning-verdict ' + (s.alert_count ? 'warning' : 'good')}>{s.alert_count} alert(s) raised</div><p className="learning-note">Detection is separate from blocking. Only events inside the configured time window are counted.</p></>
  if (model.slug === 'firewall') return <div className="learning-rule-stack">{(model.inputs.rules || []).map((rule, index) => <div key={index} className={s.matched_rule === index + 1 ? 'learning-source' : ''}><b>Rule {index + 1}</b><span>{rule.source || '0.0.0.0/0'} · {rule.protocol || 'any'} · port {rule.port ?? 'any'}</span><strong>{rule.action}</strong></div>)}<div className="learning-verdict">First matching rule: {s.matched_rule ?? 'none'} → {s.action}</div></div>
  return <>{matrix && <div className="learning-grid-scroll"><table className="learning-policy-table"><caption>Permission matrix · highlighted row(s) are assigned roles</caption><thead><tr><th>Role</th>{[...new Set(Object.values(matrix).flatMap((resources) => Object.keys(resources)))].map((resource) => <th key={resource}>{resource}</th>)}</tr></thead><tbody>{Object.entries(matrix).map(([role, resources]) => <tr key={role} className={s.roles?.includes(role) ? 'learning-source' : ''}><th>{role}</th>{[...new Set(Object.values(matrix).flatMap((entry) => Object.keys(entry)))].map((resource) => <td key={resource} className={resource === s.resource ? 'learning-target' : ''}>{(resources[resource] || []).join(', ') || 'deny'}</td>)}</tr>)}</tbody></table></div>}
    <div className="learning-checks">{Object.entries(checks).map(([label, value]) => <div className={'learning-check ' + (value ? 'passed' : 'failed')} key={label}><b>{value ? '✓' : '×'}</b><span>{label.replaceAll('_', ' ')}</span></div>)}</div><div className={'learning-verdict ' + (model.verdict ? 'good' : 'bad')}>{model.verdict ? 'ALLOW — required conditions satisfied' : 'DENY — a required condition failed or no permission matched'}</div></>
}
function JwtView({ model }) {
  const parts = String(model.result.token || '').split('.')

  return <><div className="learning-jwt">{['Header', 'Claims', 'Signature'].map((label, index) => <div key={label}><span>{label}</span><code title={parts[index]}>{short(parts[index], 44)}</code></div>)}</div><div className="learning-checks">{Object.entries(model.summary.checks || {}).map(([name, passed]) => <div className={'learning-check ' + (passed ? 'passed' : 'failed')} key={name}><b>{passed ? '✓' : '×'}</b>{name.replaceAll('_', ' ')}</div>)}</div><p className="learning-note">Decoded claims are untrusted until signature and claim validation all pass. Base64url is encoding, not encryption.</p></>
}
function PkceView({ model }) {
  return <><StageFlow nodes={[{ label: 'Verifier retained by client', value: model.inputs.verifier }, { label: 'SHA-256 → Base64url', value: model.result.code_challenge || model.summary.code_challenge }, { label: 'Token-exchange proof', value: model.summary.checks?.pkce ? 'verifier matches' : 'verifier mismatch' }]} active={Math.min(2, model.index)} /><div className="learning-checks">{Object.entries(model.summary.checks || {}).map(([name, passed]) => <div key={name} className={'learning-check ' + (passed ? 'passed' : 'failed')}><b>{passed ? '✓' : '×'}</b>{name.replaceAll('_', ' ')}</div>)}</div></>
}
function CertificateView({ model }) {
  const s = model.summary
  return <><StageFlow nodes={[{ label: 'Configured trust root', value: s.validated_subjects?.at(-1) || 'Root CA' }, { label: 'Intermediate issuer', value: s.leaf_issuer }, { label: 'Server certificate', value: s.leaf_subject }]} active={Math.min(2, model.index)} /><div className="learning-checks">{[['Path + DNS + usage', s.path_valid], ['CRL signature and time', s.crl_valid], ['Not revoked', !s.leaf_revoked]].map(([label, value]) => <div key={label} className={'learning-check ' + (value == null ? '' : value ? 'passed' : 'failed')}><b>{value == null ? '?' : value ? '✓' : '×'}</b>{label}</div>)}</div><p className="learning-note">Expected DNS identity: {s.expected_hostname}. {s.failure || 'Certificate chain validation is a real local cryptographic check.'}</p></>
}
function PqcView({ model }) {
  const s = model.summary
  const sign = model.slug === 'ml-dsa' || model.kind === 'signature'
  const sizes = [[s.public_key_bytes ? 'Public key (raw)' : 'Public key (PEM bytes)', s.public_key_bytes ?? (typeof model.result.public_key === 'string' && model.result.public_key.startsWith('-----') ? new TextEncoder().encode(model.result.public_key).length : null)], [sign ? 'Signature' : 'KEM ciphertext', s.signature_bytes ?? (model.result.signature ? model.result.signature.length / 2 : s.ciphertext_bytes)], ['Shared secret', s.shared_secret_bytes]].filter(([, value]) => Number.isFinite(value))
  const max = Math.max(1, ...sizes.map(([, value]) => value))
  return <><StageFlow nodes={sign ? [{ label: 'Signer', value: s.algorithm || model.result.algorithm || model.slug }, { label: 'Signature', value: s.signature_bytes ? s.signature_bytes + ' bytes' : 'see computed signature' }, { label: 'Public verification', value: model.result.verified ? 'valid' : 'invalid' }] : [{ label: 'Key generation', value: s.algorithm }, { label: 'Encapsulate', value: s.ciphertext_bytes + '-byte ciphertext' }, { label: 'Decapsulate + AEAD', value: model.result.matches ? 'shared secret recovered' : 'rejected / mismatched' }]} active={Math.min(2, model.index)} /><div className="learning-size-bars">{sizes.map(([label, bytes]) => <div key={label}><span>{label} · {bytes} bytes</span><i style={{ width: (bytes / max * 100) + '%' }} /></div>)}</div><p className="learning-note">Bars compare actual byte sizes within this run, not speed or security strength. Internal lattice or signature states are not exposed by the crypto library.</p></>
}
function AeadView({ model }) {
  const s = model.summary
  return <><div className="learning-aead"><ValueCard label="Visible associated data" value={model.inputs.associated_data ?? 'record header'} tone="learning-blue" /><LockKeyhole size={24} /><ValueCard label="Encrypted payload" value={s.ciphertext || model.result.ciphertext} active /><ShieldCheck size={24} /><ValueCard label="Authentication tag" value={s.tag || model.result.tag} /></div><StageFlow nodes={[{ label: 'Nonce', value: s.nonce }, { label: 'Authenticate before release', value: model.result.verified ? 'tag valid' : 'rejected' }, { label: 'Recovered message', value: s.recovered_message }]} active={Math.min(2, model.index)} /><p className="learning-note">The associated data is authenticated but stays visible. Recovered plaintext is released only after tag verification.</p></>
}
function ProtocolView({ model }) {
  const uid = useId().replaceAll(':', '')
  const flow = model.result.flow || []
  if (!flow.length) return <WorkflowView model={model} />
  const actors = [...new Set(flow.flatMap((message) => [message.from, message.to]))]
  const width = Math.max(440, actors.length * 120), height = 58 + flow.length * 44
  const x = (actor) => 60 + actors.indexOf(actor) * (width - 120) / Math.max(1, actors.length - 1)
  const active = model.index < flow.length ? model.index : -1
  return <><div className="learning-protocol-scroll"><svg className="learning-protocol-svg" viewBox={'0 0 ' + width + ' ' + height} style={{ minWidth: Math.min(520, width) }} role="img" aria-label="Protocol sequence showing participants and the active message"><defs><marker id={'message-arrow-' + uid} viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#73c8ef" /></marker></defs>{actors.map((actor) => <g key={actor}><rect x={x(actor) - 53} y={2} width={106} height={28} rx={4} fill="#18283e" stroke="#415877" /><text x={x(actor)} y={20} textAnchor="middle"><title>{actor}</title>{short(actor, 15)}</text><path d={'M' + x(actor) + ' 32V' + height} stroke="#344a68" strokeDasharray="3 5" /></g>)}{flow.map((message, index) => { const from = x(message.from), to = x(message.to), y = 57 + index * 44; return <g key={index} className={index === active ? 'learning-active-message' : ''}><path className="learning-message-wire" d={from === to ? 'M' + from + ' ' + y + 'h34v17h-34' : 'M' + from + ' ' + y + 'H' + to} stroke={index === active ? '#73c8ef' : '#47607e'} strokeWidth={index === active ? 2.5 : 1} fill="none" markerEnd={'url(#message-arrow-' + uid + ')'} /><text x={(from + to) / 2 + (from === to ? 40 : 0)} y={y - 7} textAnchor="middle">{index + 1}</text></g> })}</svg></div>{active >= 0 && <div className="learning-equation"><strong>{flow[active].from} → {flow[active].to}</strong><p>{flow[active].message}</p></div>}<p className="learning-note">Educational message-flow model. Arrows follow the returned protocol trace; they are not live network traffic or unexposed internal cryptographic operations.</p></>
}
function KdcView({ model }) {
  const s = model.summary
  return <><StageFlow nodes={[{ label: 'Alice', value: 'Master key shared with KDC' }, { label: 'Trusted KDC', value: 'Random session key + two protected envelopes' }, { label: 'Bob', value: s.session_key_agreed ? 'Authenticated session key recovered' : 'Ticket rejected' }]} active={Math.min(2, Math.floor(model.index / 2))} /><div className="learning-checks"><ValueCard label="Pairwise long-term keys" value={s.pairwise_keys_without_kdc} /><ValueCard label="KDC master keys" value={s.master_keys_with_kdc} /><ValueCard label="Session message" value={s.recovered_message} /></div><p className="learning-note">Each employee opens a different envelope with their own master key. Ticket integrity and validity checks gate message delivery.</p></>
}
function CandidatesView({ model }) {
  const candidates = model.summary.ranked_candidates || []
  const active = model.frame.title.match(/Candidate shift (\d+)/)?.[1]
  return <div className="learning-candidates">{candidates.slice(0, 8).map((candidate) => <button type="button" key={candidate.shift} className={String(candidate.shift) === active ? 'learning-source' : ''} onClick={() => { const target = model.frames.findIndex((frame) => frame.title === 'Candidate shift ' + candidate.shift); if (target >= 0) model.onSeek(target) }}><span>Shift {candidate.shift} · χ² {candidate.chi_square}</span><strong>{candidate.plaintext}</strong></button>)}<p className="learning-note">Eight best-scoring candidates shown. Select one to inspect its shift; the full trace still contains all 26. Statistical rank is not proof of the plaintext.</p></div>
}
function FrequencyView({ model }) {
  const values = model.summary.histogram || []
  const [selected, setSelected] = useState('E')
  const max = Math.max(1, ...values.map((value) => Math.max(value.observed_percent, value.english_percent)))
  const current = values.find((value) => value.letter === selected)
  return <><svg className="learning-frequency-svg" viewBox="0 0 650 156" role="img" aria-label="Interactive observed and reference letter frequencies">{values.map((value, index) => <g key={value.letter} role="button" tabIndex={0} aria-label={'Inspect ' + value.letter + ': ' + value.observed_percent + ' percent'} onClick={() => setSelected(value.letter)} onKeyDown={(event) => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); setSelected(value.letter) } }}><rect x={14 + index * 24} y={10} width={20} height={135} fill={selected === value.letter ? '#29412c' : 'transparent'} /><rect x={15 + index * 24} y={120 - value.observed_percent / max * 100} width={11} height={value.observed_percent / max * 100} fill="#b5e56e" /><rect x={27 + index * 24} y={120 - value.english_percent / max * 100} width={5} height={value.english_percent / max * 100} fill="#64c7ef" /><text x={24 + index * 24} y={140} textAnchor="middle">{value.letter}</text></g>)}</svg>{current && <StageFlow nodes={[{ label: 'Selected letter', value: selected }, { label: 'Observed', value: current.observed_percent + '%' }, { label: 'English reference', value: current.english_percent + '%' }]} active={0} />}<p className="learning-note">Select a letter to compare it. Green is observed, blue is the reference. Frequencies suggest hypotheses; they do not establish a substitution mapping.</p></>
}
function WorkflowView({ model }) {
  const visible = model.frames.slice(Math.max(0, model.index - 2), model.index + 3)
  return <><StageFlow nodes={visible.map((frame) => ({ label: 'Step ' + frame.number, value: frame.title }))} active={Math.min(2, model.index)} /><div className="learning-equation">{model.frame.calculation}</div><p className="learning-note">Workflow view of the returned trace. No internal states are invented for primitives that expose only their input/output or verification result.</p></>
}
function VisualBody({ model }) {
  switch (model.kind) {
    case 'alphabet': return <AlphabetView model={model} />
    case 'playfair': return <PlayfairView model={model} />
    case 'hill': return <HillView model={model} />
    case 'movement': return <MovementView model={model} />
    case 'xor': return <XorView model={model} />
    case 'permutation': return <PermutationView model={model} />

    case 'lfsr': return <LfsrView model={model} />
    case 'present': return <PresentView model={model} />
    case 'sha-registers': return <ShaRegistersView model={model} />
    case 'ec-point': case 'curve': return <CurveView model={model} />
    case 'exchange': return <ExchangeView model={model} />
    case 'math': return <MathView model={model} />
    case 'hash': case 'mac': case 'password': return <DigestView model={model} />
    case 'otp': return <OtpView model={model} />
    case 'policy': return <PolicyView model={model} />
    case 'jwt': return <JwtView model={model} />
    case 'pkce': return <PkceView model={model} />
    case 'certificate': return <CertificateView model={model} />
    case 'signature': case 'pqc': return <PqcView model={model} />
    case 'aead': return <AeadView model={model} />
    case 'protocol': return <ProtocolView model={model} />
    case 'kdc': return <KdcView model={model} />
    case 'candidates': return <CandidatesView model={model} />
    case 'frequency': return <FrequencyView model={model} />
    default: return <WorkflowView model={model} />
  }
}

export default function AlgorithmVisualization({ slug, result, inputs = {}, operation = 'demo', index, onIndexChange, showControls = true }) {
  const [localIndex, setLocalIndex] = useState(0)
  const [playing, setPlaying] = useState(false)
  const frames = useMemo(() => getVisualizationFrames(slug, result, inputs, operation), [slug, result, inputs, operation])
  useEffect(() => { setLocalIndex(0); setPlaying(false) }, [result])
  const current = clampIndex(index ?? localIndex, frames.length)
  const onSeek = onIndexChange || setLocalIndex
  if (!result || !frames.length) return null
  const model = { ...getVisualizationModel(slug, result, inputs, operation, frames[current]), frames, index: current, onSeek }
  return <section className={'learning-visualization ' + (playing ? 'learning-playing' : '')} aria-label="Interactive algorithm visualization" data-visualization={model.kind}>
    <div className="learning-visual-heading"><Binary size={16} /><strong>See it happen</strong><span>{model.kind === 'protocol' ? 'MESSAGE FLOW' : ['hash', 'mac', 'password', 'pqc', 'signature', 'aead'].includes(model.kind) ? 'WORKFLOW VIEW' : 'INTERACTIVE TRACE'}</span></div>
    {showControls && <PlaybackControls count={frames.length} index={current} onChange={onSeek} runKey={result} onPlayingChange={setPlaying} />}
    <div className="learning-visual-body"><VisualBody model={model} /></div>
    <div className="learning-current-step" aria-live="off"><small>FOCUS · {current + 1} / {frames.length}</small><strong>{model.frame.title}</strong>{model.frame.detail && <p>{model.frame.detail}</p>}</div>
  </section>
}


