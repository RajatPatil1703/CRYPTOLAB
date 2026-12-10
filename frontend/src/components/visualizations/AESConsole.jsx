import { useEffect, useMemo, useState } from 'react'
import { Check, Clipboard, KeyRound, Layers3 } from 'lucide-react'
import PlaybackControls from './PlaybackControls.jsx'
import TerminalEmpty from './TerminalEmpty.jsx'
import './aesVisualization.css'

const COPY = {
  add_round_key: ['AddRoundKey', 'XOR the state with the round key.', 'learning-green'],
  sub_bytes: ['SubBytes', 'Replace each byte using the AES S-box.', 'learning-blue'],
  shift_rows: ['ShiftRows', 'Rotate row 1 by one, row 2 by two, and row 3 by three.', 'learning-purple'],
  mix_columns: ['MixColumns', 'Mix each column using multiplication in GF(2⁸).', 'learning-yellow'],
  inv_shift_rows: ['InvShiftRows', 'Rotate the rows back in the opposite direction.', 'learning-purple'],
  inv_sub_bytes: ['InvSubBytes', 'Apply the inverse AES S-box.', 'learning-blue'],
  inv_mix_columns: ['InvMixColumns', 'Undo the column mixing operation.', 'learning-yellow'],
}

function Matrix({ state, before, label }) {
  if (!Array.isArray(state)) return null
  return <div className="aes-matrix-wrap"><h4>{label}</h4><div className="aes-matrix" aria-label={label}>{state.flatMap((row, r) => row.map((value, c) => <span key={`${r}-${c}`} className={before?.[r]?.[c] !== value ? 'aes-byte aes-byte-changed' : 'aes-byte'}>{value}<small>r{r}c{c}</small></span>))}</div></div>
}

function KeySchedule({ expansion }) {
  const [open, setOpen] = useState(null)
  if (!expansion) return null
  const words = expansion.words || []
  return <details className="aes-key-schedule"><summary><KeyRound size={15} />Key schedule <span>11 round keys · 44 words</span></summary><div className="aes-key-list">{(expansion.round_keys || []).map((key, round) => { const group = words.slice(round * 4, round * 4 + 4); return <div className="aes-key-group" key={round}><button type="button" onClick={() => setOpen(open === round ? null : round)}><strong>Round {round}</strong><code>{key.flat().join(' ')}</code></button>{open === round && <div className="aes-key-detail"><div className="aes-word-grid">{group.map((word) => <code key={word.word_index}>w{word.word_index}: {(word.word || []).join(' ')}</code>)}</div>{group.filter((word) => word.rot_word).map((word) => <p key={`detail-${word.word_index}`}><b>w{word.word_index}</b> · RotWord {(word.rot_word || []).join(' ')} · SubWord {(word.sub_word || []).join(' ')} · Rcon {(word.rcon || []).join(' ')}<br />XOR {(word.xor_operands || []).map((operand) => `[${operand.join(' ')}]`).join(' ⊕ ')} → {(word.word || []).join(' ')}</p>)}</div>}</div> })}</div></details>
}

export default function AESConsole({ data, status = 'idle' }) {
  const [frameIndex, setFrameIndex] = useState(0)
  const [copied, setCopied] = useState(false)
  const frames = useMemo(() => (data?.execution_steps || []).flatMap((round) => round.transformations.map((transformation, index) => ({ round, transformation, index }))), [data])
  useEffect(() => setFrameIndex(0), [data])
  if (status !== 'success' || !data) return <TerminalEmpty loading={status === 'loading'} />
  const frame = frames[frameIndex] || frames[0]
  const current = frame?.transformation
  const previous = frame?.index === 0 ? frame.round.starting_state : frame.round.transformations[frame.index - 1]?.state
  const info = COPY[current?.id] || ['AES step', current?.explanation || '', 'learning-green']
  const copyOutput = async () => { try { await navigator.clipboard.writeText(data.output_text); setCopied(true); setTimeout(() => setCopied(false), 1500) } catch { setCopied(false) } }
  const roundNumber = frame?.round.round ?? 0
  return <div className="learning-visualization aes-visualization" aria-label="Interactive AES visualization"><div className="learning-visual-heading"><Layers3 size={16} /><strong>See it happen</strong><span>AES ROUND TRACE</span></div><PlaybackControls count={frames.length} index={frameIndex} onChange={setFrameIndex} runKey={data} noun="transformation" /><div className="learning-visual-body"><div className="aes-output"><div><small>{data.operation === 'decrypt' ? 'PLAINTEXT' : 'CIPHERTEXT'}</small><strong>{data.output_text}</strong></div><button type="button" onClick={copyOutput}>{copied ? <Check size={13} /> : <Clipboard size={13} />}{copied ? 'Copied' : 'Copy'}</button></div><KeySchedule expansion={data.key_expansion} /><div className="aes-round-label"><span>Round {roundNumber} · {roundNumber === 0 ? 'initial key addition' : roundNumber === 10 ? 'final round · no MixColumns' : 'four-stage round'}</span><b>{frameIndex + 1} / {frames.length}</b></div><div className="aes-operation-tabs">{frame?.round.transformations.map((step, index) => { const label = COPY[step.id]?.[0] || step.id; const absolute = frames.findIndex((entry) => entry.round.round === roundNumber && entry.index === index); return <button type="button" key={step.id} onClick={() => setFrameIndex(absolute)} className={absolute === frameIndex ? 'active' : ''}>{label}</button> })}</div>{current && <div className={`aes-step ${info[2]}`}><div className="aes-step-heading"><div><small>FOCUS · ROUND {roundNumber}</small><h3>{info[0]}</h3></div><p>{current.explanation || info[1]}</p></div><div className="aes-round-key"><Matrix state={frame.round.round_key} label={`Round key K${frame.round.round_key_index}`} compact /></div><div className="aes-state-pair"><Matrix state={previous} label="Before" /><span className="aes-state-arrow">→</span><Matrix state={current.state} before={previous} label="After · changed bytes highlighted" /></div>{current.products_by_column && <details className="aes-products"><summary>Show column multiplication</summary><pre>{JSON.stringify(current.products_by_column, null, 2)}</pre></details>}</div>}<p className="learning-note">Bytes enter the state by columns. Green cells changed in this transformation. The displayed round key is the backend key used for this step.</p></div><div className="learning-current-step"><small>FOCUS · {frameIndex + 1} / {frames.length}</small><strong>Round {roundNumber} · {info[0]}</strong><p>{current?.explanation || info[1]}</p></div></div>
}
