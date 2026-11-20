import { useState } from 'react'
import { ArrowLeft, ArrowRight, Dice5, Play, RotateCcw } from 'lucide-react'
import AlgorithmPage from '../../components/layout/AlgorithmPage.jsx'
import client from '../../services/api/client.js'

const initial = { p: '61', q: '53', e: '17', text: 'A' }

function gcd(a, b) {
  while (b) [a, b] = [b, a % b]
  return a
}

function isPrime(value) {
  if (value < 2) return false
  if (value % 2 === 0) return value === 2
  for (let factor = 3; factor * factor <= value; factor += 2) if (value % factor === 0) return false
  return true
}

function randomPrime() {
  const buffer = new Uint32Array(1)
  for (;;) {
    window.crypto.getRandomValues(buffer)
    const candidate = 257 + (buffer[0] % 741)
    if (isPrime(candidate)) return candidate
  }
}

function ErrorMessage({ error }) {
  if (!error) return null
  return <div role="alert" className="rsa-error">{error}</div>
}

export default function RSACipher() {
  const [values, setValues] = useState(initial)
  const [operation, setOperation] = useState('demo')
  const [ciphertextInput, setCiphertextInput] = useState('')
  const [result, setResult] = useState(null)
  const [stepIndex, setStepIndex] = useState(0)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const theoryContent = <div className="space-y-4 text-sm text-gray-700 dark:text-gray-300">
    <div className="rsa-warning"><strong>Educational demonstration only.</strong> Textbook RSA without padding is deterministic and insecure for real data. This lab encrypts each UTF-8 byte separately to make the arithmetic visible; real systems use a trusted RSA-OAEP implementation.</div>
    <p><strong>RSA</strong> creates a key pair from two distinct primes. The public key encrypts message blocks, and the private key recovers them using modular exponentiation.</p>
    <p>In this lab, p and q are checked by Miller–Rabin, and encryption, decryption, and key arithmetic use Python arbitrary-precision integers.</p>
  </div>

  const formulasContent = <div className="rsa-formulas">
    <span>n = p × q</span><span>φ(n) = (p − 1)(q − 1)</span><span>gcd(e, φ(n)) = 1</span>
    <span>d = e⁻¹ mod φ(n)</span><span>C = Mᵉ mod n</span><span>M = Cᵈ mod n</span>
  </div>

  const setField = (name, value) => setValues((current) => ({ ...current, [name]: value }))
  const generatePrimes = () => {
    let p = randomPrime()
    let q = randomPrime()
    while (q === p) q = randomPrime()
    const phi = (p - 1) * (q - 1)
    let e = 3
    while (e < phi && gcd(e, phi) !== 1) e += 2
    setValues((current) => ({ ...current, p: String(p), q: String(q), e: String(e) }))
    setResult(null)
    setError('')
  }

  const runRSA = async () => {
    if (loading) return
    setLoading(true)
    setError('')
    try {
      const ciphertext = ciphertextInput.split(/[\s,\[\]]+/).filter(Boolean)
      const response = await client.post('/algorithms/rsa/execute', {
        operation,
        inputs: { p: values.p, q: values.q, e: values.e, text: values.text, ciphertext },
        options: { show_steps: true },
      })
      if (!response.data?.success) throw new Error('The RSA service returned an unsuccessful response.')
      setResult(response.data.data)
      setStepIndex(0)
    } catch (err) {
      setResult(null)
      setError(err.message || 'RSA execution failed. Check the inputs and backend connection.')
    } finally {
      setLoading(false)
    }
  }

  const reset = () => {
    setValues(initial)
    setOperation('demo')
    setCiphertextInput('')
    setResult(null)
    setStepIndex(0)
    setError('')
  }

  const playgroundInputs = <div className="rsa-playground">
    <div className="rsa-mode" role="group" aria-label="RSA operation">
      {[['demo', 'Full demonstration'], ['encrypt', 'Encrypt'], ['decrypt', 'Decrypt ciphertext']].map(([value, label]) => <button key={value} type="button" aria-pressed={operation === value} className={operation === value ? 'selected' : ''} onClick={() => { setOperation(value); setResult(null); setError('') }}>{label}</button>)}
    </div>
    <div className="rsa-fields">
      {['p', 'q', 'e'].map((name) => <label key={name}>{name === 'e' ? 'Public exponent e' : `Prime ${name}`}
        <input value={values[name]} onChange={(event) => setField(name, event.target.value)} inputMode="numeric" aria-label={name === 'e' ? 'Public exponent e' : `Prime ${name}`} />
      </label>)}
    </div>
    <button type="button" className="rsa-secondary" onClick={generatePrimes}><Dice5 size={15} /> Generate distinct primes</button>
    {operation !== 'decrypt' ? <label>Plaintext (UTF-8)
      <textarea value={values.text} onChange={(event) => setField('text', event.target.value)} maxLength={4096} placeholder="Enter a message to encrypt" />
    </label> : <label>Ciphertext blocks (decimal, comma or space separated)
      <textarea value={ciphertextInput} onChange={(event) => setCiphertextInput(event.target.value)} placeholder="For example: 2790" />
    </label>}
    <div className="rsa-actions">
      <button type="button" className="rsa-run" onClick={runRSA} disabled={loading}><Play size={15} /> {loading ? 'Calculating…' : operation === 'decrypt' ? 'Derive key & decrypt' : operation === 'encrypt' ? 'Generate keys & encrypt' : 'Generate keys & run RSA'}</button>
      <button type="button" className="rsa-secondary" onClick={reset} disabled={loading}><RotateCcw size={15} /> Reset</button>
    </div>
    <ErrorMessage error={error} />
    <p className="rsa-hint">Default values demonstrate the classic key pair (61, 53), e = 17, d = 2753. Message blocks are UTF-8 bytes, each less than n.</p>
  </div>

  const output = !result ? <div className="terminal-empty"><p>Choose p, q, e, and a message, then run the RSA demonstration.</p><small>The calculated trace appears here.</small></div> : <div className="rsa-output" aria-live="polite">
    <div className="rsa-progress"><span>STEP {stepIndex + 1} / {result.steps.length}</span><div><i style={{ width: `${((stepIndex + 1) / result.steps.length) * 100}%` }} /></div></div>
    <article className="rsa-step" key={`${stepIndex}-${result.steps[stepIndex]?.number}`}>
      <span className="rsa-step-number">{String(result.steps[stepIndex].number).padStart(2, '0')}</span>
      <h3>{result.steps[stepIndex].title}</h3>
      <code>{result.steps[stepIndex].calculation}</code>
      <p>{result.steps[stepIndex].detail}</p>
      {result.steps.length === 10 && stepIndex === 1 && <div className="rsa-visual-flow" aria-label="p multiplied by q produces n"><span>p <b>{result.p}</b></span><i>×</i><span>q <b>{result.q}</b></span><i>→</i><span>n <b>{result.n}</b></span></div>}
      {result.steps.length === 10 && stepIndex === 2 && <div className="rsa-visual-flow" aria-label="Euler totient calculation"><span>(p − 1) <b>{String(BigInt(result.p) - 1n)}</b></span><i>×</i><span>(q − 1) <b>{String(BigInt(result.q) - 1n)}</b></span><i>→</i><span>φ(n) <b>{result.phi}</b></span></div>}
      {result.steps.length === 10 && stepIndex === 5 && <div className="rsa-key-visual"><span>🔓 Public <b>({result.public_key.e}, {result.public_key.n})</b></span><span>🔐 Private <b>({result.private_key.d}, {result.private_key.n})</b></span></div>}
      {result.steps.length === 10 && (stepIndex === 7 || stepIndex === 8) && <div className="rsa-visual-flow rsa-block-flow"><span>{stepIndex === 7 ? 'Plain bytes' : 'Cipher blocks'} <b>{stepIndex === 7 ? `[${result.plaintext_bytes.join(', ')}]` : `[${result.ciphertext.join(', ')}]`}</b></span><i>→</i><span>{stepIndex === 7 ? 'Cipher blocks' : 'Recovered bytes'} <b>{stepIndex === 7 ? `[${result.ciphertext.join(', ')}]` : `[${result.recovered_bytes.join(', ')}]`}</b></span></div>}
      {result.steps.length === 10 && stepIndex === 9 && <div className="rsa-recovered">✓ {JSON.stringify(result.recovered_text)} recovered</div>}
    </article>
    <div className="rsa-step-controls">
      <button type="button" className="rsa-secondary" onClick={() => setStepIndex((i) => Math.max(0, i - 1))} disabled={stepIndex === 0}><ArrowLeft size={15} /> Previous</button>
      <button type="button" className="rsa-secondary" onClick={() => setStepIndex((i) => Math.min(result.steps.length - 1, i + 1))} disabled={stepIndex === result.steps.length - 1}>Next <ArrowRight size={15} /></button>
    </div>
    <div className="rsa-results">
      <h3>Computed key pair</h3><p>Public <code>({result.public_key.e}, {result.public_key.n})</code></p><p>Private <code>({result.private_key.d}, {result.private_key.n})</code></p>
      <h3>Ciphertext blocks</h3><code className="rsa-blocks">[{result.ciphertext.join(', ')}]</code>
      <p className={result.matches === false ? 'rsa-error' : 'rsa-match'}>Recovered: <code>{JSON.stringify(result.recovered_text)}</code> {result.matches === true ? '✓ matches plaintext' : result.matches === false ? '✕ mismatch' : ''}</p>
    </div>
    <p className="rsa-disclaimer">{result.educational_note}</p>
  </div>

  return <>
    <style>{`
      .rsa-warning{padding:12px 14px;border:1px solid #92712d;background:#2b2619;color:#f2d994;font-size:12px;line-height:1.7;border-radius:3px}
      .rsa-warning strong{display:block}.rsa-formulas{display:flex;flex-wrap:wrap;gap:8px}.rsa-formulas span{padding:8px 10px;background:#152237;border:1px solid #35435a;border-radius:3px;color:#b6e879;font:11px var(--font-mono)}
      .rsa-playground{display:grid;gap:14px}.rsa-mode{display:flex;flex-wrap:wrap;gap:7px}.rsa-mode button{padding:7px 10px;background:#111a2b;color:#a9b7cb;border:1px solid #3a4960;font:10px var(--font-mono)}.rsa-mode button.selected{color:#d7f5a5;border-color:#91bd55;background:#24351f}.rsa-fields{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.rsa-playground label{display:grid;gap:7px}.rsa-actions{display:flex;gap:10px;flex-wrap:wrap}.rsa-run,.rsa-secondary{display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:8px 12px}.rsa-hint{font-size:10px;color:#8695aa;line-height:1.7}.rsa-error{padding:10px 12px;border:1px solid #8d474b;background:#341d27;color:#ffb7b7;font-size:12px;overflow-wrap:anywhere}
      .rsa-output{padding:18px;display:grid;gap:14px}.rsa-progress{display:flex;align-items:center;gap:12px;color:#b8e678;font:10px var(--font-mono)}.rsa-progress>div{height:4px;flex:1;background:#28374d}.rsa-progress i{height:100%;display:block;background:#aee15b;transition:width .35s ease}.rsa-step{min-height:155px;padding:17px;border:1px solid #34435a;background:#101a2b;animation:rsa-enter .32s ease both}.rsa-step-number{font:11px var(--font-mono);color:#b5e968}.rsa-step h3,.rsa-results h3{margin:8px 0;color:#e4ebf7;font:600 13px var(--font-mono)}.rsa-step code,.rsa-results code{display:block;overflow-wrap:anywhere;color:#69cbf1;font:12px/1.8 var(--font-mono)}.rsa-step p,.rsa-results p{margin-top:8px;color:#a8b6cc;font-size:11px;line-height:1.7}.rsa-step-controls{display:flex;justify-content:space-between;gap:10px}.rsa-visual-flow{display:flex;align-items:center;justify-content:center;gap:10px;flex-wrap:wrap;padding:13px;margin-top:14px;background:#0b1423;border:1px solid #26364c;color:#8ea1bb;font:10px var(--font-mono);animation:rsa-enter .4s ease both}.rsa-visual-flow span{display:grid;gap:5px;text-align:center}.rsa-visual-flow b{color:#b8e678;font-size:11px;overflow-wrap:anywhere}.rsa-visual-flow i{color:#62c8f2;font-style:normal;font-size:16px}.rsa-key-visual{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:14px}.rsa-key-visual span{padding:11px;border:1px solid #34435a;background:#0b1423;color:#9eb1c9;font-size:10px;overflow-wrap:anywhere}.rsa-key-visual b{display:block;margin-top:6px;color:#b8e678;font:11px var(--font-mono)}.rsa-recovered{margin-top:12px;padding:12px;background:#1e3023;border:1px solid #47703c;color:#c5f38f;font:13px var(--font-mono);animation:rsa-enter .45s ease both}.rsa-results{padding:14px;border-top:1px solid #344156;background:#0c1423}.rsa-results h3:not(:first-child){margin-top:17px}.rsa-results p code{display:inline;color:#c8d8f0}.rsa-results .rsa-match{color:#b7e77a}.rsa-blocks{max-height:120px;overflow:auto}.rsa-disclaimer{color:#9a8151;font-size:10px;line-height:1.7}.rsa-secondary:disabled{opacity:.45;cursor:not-allowed}
      @keyframes rsa-enter{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
      @media(max-width:520px){.rsa-fields{grid-template-columns:1fr}.rsa-output{padding:12px}.rsa-step-controls button{font-size:10px}}
      @media(prefers-reduced-motion:reduce){.rsa-step{animation:none}.rsa-progress i{transition:none}}
    `}</style>
    <AlgorithmPage title="RSA — Public-Key Cryptography" category="Asymmetric Cryptography" theoryContent={theoryContent} formulasContent={formulasContent} playgroundInputs={playgroundInputs} outputConsole={output} />
  </>
}
