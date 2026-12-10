import AlgorithmVisualization from '../../components/visualizations/AlgorithmVisualization.jsx'
import { getVisualizationFrames } from '../../components/visualizations/visualModels.js'
import { useState } from 'react'
import { ArrowLeft, ArrowRight, Copy, Play, RotateCcw, CheckCircle2, XCircle } from 'lucide-react'
import AlgorithmPage from '../../components/layout/AlgorithmPage.jsx'
import TerminalEmpty from '../../components/visualizations/TerminalEmpty.jsx'
import client from '../../services/api/client.js'
import { chapterLabs, initialValues, buildLabInputs } from './chapterLabConfig.js'
import './chapterLabs.css'

const valueText = (value) => value === null ? 'O (point at infinity)' : typeof value === 'string' ? value : JSON.stringify(value, null, 2)
const labels = {
  root_pem: 'Root CA certificate (PEM)', intermediate_pem: 'Intermediate CA certificate (PEM)', leaf_pem: 'Server certificate (PEM)', crl_pem: 'Signed certificate revocation list (PEM)',
  summary: 'Computation / scenario details', implementation: 'Lab implementation', decision: 'Access decision', token: 'JWT', code_challenge: 'PKCE S256 challenge',
  public_alice: 'Alice’s public value A', public_bob: 'Bob’s public value B', shared_alice: 'Alice’s shared secret', shared_bob: 'Bob’s shared secret',
  public_key: 'Public key', ciphertext: 'Ciphertext', recovered_message: 'Recovered message', base_point: 'Base point G',
  recovered_point: 'Recovered point', digest: 'Message digest (hex)', digest_bits: 'Digest bits', input_bytes: 'Message bytes',
  parameters: 'Processing parameters', tag: 'Authentication tag (hex)', tag_bits: 'Tag bits', hash_algorithm: 'Underlying hash',
  block_bytes: 'Block size in bytes', inner_digest: 'Inner digest', cipher: 'Block cipher', signature: 'Signature (hex)',
  modulus: 'RSA modulus n', public_exponent: 'Public exponent e', key_bits: 'Key bits', curve: 'Curve',
  r: 'Signature r', s: 'Signature s', public_point: 'Public point Q',
}

function CurvePlot({ result }) {
  const points = result.curve_points
  if (!points?.length) return null
  const p = result.curve.p
  const pos = (x, y) => [32 + (x / (p - 1)) * 256, 288 - (y / (p - 1)) * 256]
  const special = [[result.base_point, 'G', '#f4d46c'], [result.public_key, 'Q', '#68c8f0'], [result.recovered_point, 'M', '#b4e96b']]
  return <figure className="chapter-curve"><figcaption>Finite-field curve points · p = {p}</figcaption><svg viewBox="0 0 320 320" role="img" aria-label="Discrete points on the elliptic curve with base point G, public key Q, and recovered message M">
    <path d="M32 16V288H304" fill="none" stroke="#54647e" />
    {[0, Math.floor((p - 1) / 2), p - 1].map((n) => <g key={n}><text x={pos(n, 0)[0]} y="306" textAnchor="middle">{n}</text><text x="22" y={pos(0, n)[1] + 3} textAnchor="end">{n}</text></g>)}
    {points.map(([x, y]) => <circle key={x + ',' + y} cx={pos(x, y)[0]} cy={pos(x, y)[1]} r="3" fill="#5d7394" />)}
    {special.map(([point, name, color], i) => point && <g key={name}><circle cx={pos(...point)[0]} cy={pos(...point)[1]} r="5" fill={color} /><text x={pos(...point)[0] + 7} y={pos(...point)[1] - 8 - i * 3} fill={color}>{name}</text></g>)}
  </svg><div className="curve-legend">G: base point · Q: public key · M: recovered message</div></figure>
}

function FrequencyPlot({ result }) {
  const values = result.summary?.histogram
  if (!values) return null
  const maximum = Math.max(1, ...values.map((value) => Math.max(value.observed_percent, value.english_percent)))
  return <figure className="frequency-plot"><figcaption>Observed letter frequencies and English reference</figcaption><svg viewBox="0 0 650 150" role="img" aria-label="Comparison of observed letter percentages with an English reference">
    {values.map((value, index) => <g key={value.letter}><title>{value.letter}: observed {value.observed_percent}%; reference {value.english_percent}%</title><rect x={14 + index * 24} y={120 - value.observed_percent / maximum * 100} width="11" height={value.observed_percent / maximum * 100} fill="#b5e56e" /><rect x={26 + index * 24} y={120 - value.english_percent / maximum * 100} width="5" height={value.english_percent / maximum * 100} fill="#62c5ed" /><text x={23 + index * 24} y="139" textAnchor="middle">{value.letter}</text></g>)}
  </svg><p><span>Green: observed</span> · Blue: English reference · Hover for percentages</p></figure>
}

export default function ChapterLab({ slug }) {
  const config = chapterLabs[slug]
  const [values, setValues] = useState(() => initialValues(config))
  const [operation, setOperation] = useState(config.operations[0][0])
  const [result, setResult] = useState(null)
  const [stepIndex, setStepIndex] = useState(0)
  const [executedInputs, setExecutedInputs] = useState({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [copyStatus, setCopyStatus] = useState('')
  const visibleFields = config.fields.filter((field) => !field.show || field.show(values, operation))

  const changeOperation = (next) => {
    const updates = {}
    if (next === 'verify' && result) {
      if (result.signature) { updates.signature = result.signature; updates.public_key = result.public_key }
      if (result.tag) updates.expected_tag = result.tag
      if (result.digest) updates.expected_digest = result.digest
    }
    if (next === 'decrypt' && result?.ciphertext && ['elgamal', 'ecc'].includes(slug)) {
      if (Array.isArray(result.ciphertext)) { updates.c1 = String(result.ciphertext[0]); updates.c2 = String(result.ciphertext[1]) }
      else {
        updates.c1x = String(result.ciphertext.c1[0]); updates.c1y = String(result.ciphertext.c1[1])
        updates.c2x = result.ciphertext.c2 ? String(result.ciphertext.c2[0]) : ''
        updates.c2y = result.ciphertext.c2 ? String(result.ciphertext.c2[1]) : ''
      }
    }
    Object.assign(updates, config.prefill?.(result, next) || {})
    setValues((current) => ({ ...current, ...updates }))
    setOperation(next); setResult(null); setError(''); setCopyStatus('')
  }
  const run = async (event) => {
    event.preventDefault()
    if (loading) return
    setLoading(true); setError(''); setResult(null); setCopyStatus('')
    try {
      const inputs = buildLabInputs(visibleFields, values, operation)
      const response = await client.post('/algorithms/' + slug + '/execute', { operation, inputs, options: { show_steps: true } })
      if (!response.data?.success) throw new Error('The service returned an unsuccessful response.')
      setResult(response.data.data); setExecutedInputs(inputs); setStepIndex(0)
    } catch (err) {
      const fieldErrors = err.fields?.map((field) => field.path + ': ' + field.message).join('; ')
      const details = err.message === 'One or more request fields are invalid.' ? err : null
      setError(fieldErrors || details?.message || err.message || 'Could not run this lab. Check the backend connection.')
    } finally { setLoading(false) }
  }
  const reset = () => {
    setValues(initialValues(config)); setOperation(config.operations[0][0]); setResult(null); setError(''); setStepIndex(0); setCopyStatus('')
  }
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(config.copyValue?.(result) || result.token || result.signature || result.tag || result.digest || valueText(result.ciphertext || result.recovered_point || result))
      setCopyStatus('Copied')
    } catch { setCopyStatus('Copy unavailable; select the result text to copy it.') }
  }
  const playground = <form className="chapter-form" onSubmit={run}>
    <fieldset disabled={loading}>
      <label className="chapter-operation">Operation<select value={operation} onChange={(event) => changeOperation(event.target.value)}>{config.operations.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
      <div className="chapter-fields">{visibleFields.map((field) => <label key={field.name} className={['textarea', 'json'].includes(field.type) ? 'wide-field' : ''} htmlFor={slug + '-' + field.name}>{field.label}
        {['textarea', 'json'].includes(field.type) ? <textarea id={slug + '-' + field.name} rows={field.name === 'public_key' ? 6 : 3} maxLength={field.maxLength || 65536} value={values[field.name]} required={!field.optional || field.requiredFor === operation} spellCheck={false} onChange={(event) => { setValues((current) => ({ ...current, [field.name]: event.target.value })); setResult(null) }} /> :
          field.type === 'select' ? <select id={slug + '-' + field.name} value={values[field.name]} onChange={(event) => { setValues((current) => ({ ...current, [field.name]: event.target.value })); setResult(null) }}>{field.options.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select> :
            <input id={slug + '-' + field.name} type={field.type} min={field.type === 'number' ? (field.min ?? 0) : undefined} max={field.type === 'number' ? (field.max ?? 1000000) : undefined} step={field.type === 'number' ? 1 : undefined} maxLength={field.maxLength || 8192} value={values[field.name]} required={!field.optional || field.requiredFor === operation} onChange={(event) => { setValues((current) => ({ ...current, [field.name]: event.target.value })); setResult(null) }} />}
      </label>)}</div>
      <div className="chapter-form-actions"><button type="submit" className="chapter-run bg-green-600"><Play size={14} />{loading ? 'Computing…' : 'Run lab'}</button><button type="button" onClick={reset}><RotateCcw size={14} />Reset</button></div>
    </fieldset>
    {error && <p role="alert" className="chapter-error">{error}</p>}
    <p className="chapter-hint">{config.hint || (config.chapter === 3 ? 'Small, bounded parameters are for learning. Private values are deliberately visible.' : 'Results use real cryptographic primitives. Workflow steps explain the computation.')}</p>
  </form>

  const steps = getVisualizationFrames(slug, result, executedInputs, operation)
  const step = steps[stepIndex]
  const verdict = result?.allowed ?? result?.verified ?? result?.matches
  const output = <div aria-busy={loading}>{!result ? <TerminalEmpty loading={loading} /> : <div className="chapter-output">
    {typeof verdict === 'boolean' && <div className={'chapter-verdict ' + (verdict ? 'valid' : 'invalid')}>{verdict ? <CheckCircle2 size={17} /> : <XCircle size={17} />}{result.allowed !== undefined ? (verdict ? 'Request allowed' : 'Request denied') : result.verified !== undefined ? verdict ? 'Verification passed' : 'Verification failed — message, key, digest, or signature does not match' : verdict ? 'Recovered values match' : 'Values do not match'}</div>}
    <AlgorithmVisualization slug={slug} result={result} inputs={executedInputs} operation={operation} index={stepIndex} onIndexChange={setStepIndex} />
    {step && <article className="chapter-step"><h3>{step.title}</h3><code>{step.calculation}</code>{step.detail && <p>{step.detail}</p>}</article>}
    <div className="chapter-result-header"><h3>Computed results</h3><button onClick={copy}><Copy size={13} />Copy result</button></div>
    {copyStatus && <p role="status" className="chapter-hint">{copyStatus}</p>}
    <dl className="chapter-results">{Object.entries(result).filter(([name]) => labels[name]).map(([name, value]) => <div key={name}><dt>{labels[name]}</dt><dd><code>{valueText(value)}</code></dd></div>)}</dl>
    <details className="chapter-full-trace"><summary>All {result.steps?.length || steps.length} computation steps</summary>{(result.steps || steps).map((trace) => <article key={trace.number}><strong>{trace.number}. {trace.title}</strong><code>{trace.calculation}</code><p>{trace.detail}</p></article>)}</details>
    <p className="chapter-hint">{result.educational_note}</p>
  </div>}</div>

  return <AlgorithmPage title={config.title} category={'Chapter ' + config.chapter + (' · ' + ({1:'Classical ciphers & cryptanalysis',2:'Symmetric cryptography',3:'Asymmetric cryptography',4:'Data integrity',5:'Authentication & authorization',6:'Application & transport',7:'Network & wireless',8:'Emerging cryptography'}[config.chapter]))} theoryContent={<div className="space-y-4">{config.theory.map((paragraph) => <p key={paragraph}>{paragraph}</p>)}</div>} formulasContent={<div className="space-y-2">{config.formulas.map((formula) => <p key={formula}>{formula}</p>)}</div>} playgroundInputs={playground} outputConsole={output} instructions={config.instructions} tip={config.tip} intro={config.intro} />
}

