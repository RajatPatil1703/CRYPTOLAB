import { useState } from 'react'
import { Play, RotateCcw } from 'lucide-react'
import AlgorithmPage from '../../components/layout/AlgorithmPage.jsx'
import AESConsole from '../../components/visualizations/AESConsole.jsx'
import { executeAlgorithm } from '../../services/api/algorithms.js'
import '../algorithms/chapterLabs.css'

const STALLINGS = { text: '0123456789abcdeffedcba9876543210', key: '0f1571c947d9e8590cb7add6af7f6798' }
const NIST = { text: '00112233445566778899aabbccddeeff', key: '000102030405060708090a0b0c0d0e0f' }
const HEX_BLOCK = /^[0-9a-f]{32}$/i

export default function AESCipher() {
  const [values, setValues] = useState(STALLINGS)
  const [operation, setOperation] = useState('encrypt')
  const [showSteps, setShowSteps] = useState(true)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const update = (name, value) => { setValues((current) => ({ ...current, [name]: value })); setResult(null); setError('') }
  const loadPreset = (preset) => { setValues(preset); setOperation('encrypt'); setResult(null); setError('') }
  const reset = () => { setValues(STALLINGS); setOperation('encrypt'); setShowSteps(true); setResult(null); setError('') }

  const run = async (event) => {
    event.preventDefault()
    const text = values.text.trim(); const key = values.key.trim()
    if (!HEX_BLOCK.test(text)) { setError('Enter exactly 32 hexadecimal characters for the 16-byte block.'); return }
    if (!HEX_BLOCK.test(key)) { setError('Enter exactly 32 hexadecimal characters for the AES-128 key.'); return }
    setLoading(true); setError(''); setResult(null)
    try {
      const response = await executeAlgorithm('aes', { operation, inputs: { text, key }, options: { show_steps: showSteps } })
      if (!response?.success || !response.data?.output_text) throw new Error('The AES service returned an invalid response.')
      setResult(response.data)
    } catch (err) { setError(err.message || 'Could not run AES. Check the backend connection.') } finally { setLoading(false) }
  }

  const theory = <div className="space-y-4"><p>AES-128 works on one 16-byte block. The bytes enter a 4×4 state by columns.</p><p>Stallings describes an initial AddRoundKey, nine full rounds, and a final round without MixColumns.</p><p className="chapter-hint">This lab shows computed states for learning. It is not a multi-block encryption service.</p></div>
  const formulas = <div className="space-y-2"><p className="font-mono">State ← input bytes by columns</p><p className="font-mono">Round 1–9: SubBytes → ShiftRows → MixColumns → AddRoundKey</p><p className="font-mono">Round 10: SubBytes → ShiftRows → AddRoundKey</p><p className="font-mono">m(x) = x⁸ + x⁴ + x³ + x + 1 = 0x11B</p></div>
  const instructions = <><p>Use a 32-character hexadecimal block and a 32-character hexadecimal key.</p><ol className="instruction-steps"><li><span>1</span><div><strong>Choose an example</strong><p>Start with the Stallings or NIST test vector.</p></div></li><li><span>2</span><div><strong>Run the block</strong><p>Choose encrypt or decrypt and run AES.</p></div></li><li><span>3</span><div><strong>Follow the trace</strong><p>Play the transformation animation and inspect each state matrix.</p></div></li></ol></>
  const playground = <form className="chapter-form" onSubmit={run}><fieldset disabled={loading}><label className="chapter-operation">Operation<select value={operation} onChange={(event) => { setOperation(event.target.value); setResult(null) }}><option value="encrypt">Encrypt block</option><option value="decrypt">Decrypt block</option></select></label><div className="chapter-fields"><label className="wide-field" htmlFor="aes-text">{operation === 'decrypt' ? 'Ciphertext block (hexadecimal)' : 'Plaintext block (hexadecimal)'}<textarea id="aes-text" rows="2" value={values.text} spellCheck={false} onChange={(event) => update('text', event.target.value)} /></label><label className="wide-field" htmlFor="aes-key">AES-128 key (hexadecimal)<input id="aes-key" value={values.key} spellCheck={false} onChange={(event) => update('key', event.target.value)} /></label></div><p className="chapter-hint">Both values must be exactly 16 bytes, written as 32 hexadecimal characters.</p><label className="flex items-center gap-2 text-sm text-gray-700 dark:text-gray-300"><input type="checkbox" checked={showSteps} onChange={(event) => setShowSteps(event.target.checked)} /> Show round trace</label><div className="flex flex-wrap gap-2 text-xs"><span className="text-gray-500">Examples:</span><button type="button" onClick={() => loadPreset(STALLINGS)}>Stallings</button><button type="button" onClick={() => loadPreset(NIST)}>NIST</button></div><div className="chapter-form-actions"><button type="submit" className="chapter-run bg-green-600"><Play size={14} />{loading ? 'Computing…' : 'Run AES'}</button><button type="button" onClick={reset}><RotateCcw size={14} />Reset</button></div></fieldset>{error && <p role="alert" className="chapter-error">{error}</p>}<p className="chapter-hint">The output and every returned transformation appear in the terminal.</p></form>
  return <AlgorithmPage title="AES-128" category="Chapter 2 · Symmetric cryptography" theoryContent={theory} formulasContent={formulas} playgroundInputs={playground} outputConsole={<AESConsole data={result} status={loading ? 'loading' : result ? 'success' : 'idle'} />} />
}
