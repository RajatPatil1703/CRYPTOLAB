import { useRef, useState } from 'react'
import { Play, RotateCcw } from 'lucide-react'
import AlgorithmPage from '../../components/layout/AlgorithmPage.jsx'
import DESConsole from '../../components/visualizations/DESConsole.jsx'
import { executeAlgorithm } from '../../services/api/algorithms.js'
import '../algorithms/chapterLabs.css'

const INITIAL_VALUES = { text: '0123456789ABCDEF', key: '133457799BBCDFF1' }
const HEX_BLOCK = /^[0-9a-f]{16}$/i

export default function DESCipher() {
  const [values, setValues] = useState(INITIAL_VALUES)
  const [operation, setOperation] = useState('encrypt')
  const [showSteps, setShowSteps] = useState(true)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const requestInFlight = useRef(false)

  const update = (name, value) => {
    setValues((current) => ({ ...current, [name]: value }))
    setResult(null)
    setError('')
  }

  const reset = () => {
    setValues(INITIAL_VALUES)
    setOperation('encrypt')
    setShowSteps(true)
    setResult(null)
    setError('')
  }

  const run = async (event) => {
    event.preventDefault()
    if (requestInFlight.current) return

    if (!HEX_BLOCK.test(values.text)) {
      setError('Enter exactly 16 hexadecimal characters for the plaintext or ciphertext block.')
      return
    }
    if (!HEX_BLOCK.test(values.key)) {
      setError('Enter exactly 16 hexadecimal characters for the DES key.')
      return
    }

    requestInFlight.current = true
    setLoading(true)
    setError('')
    setResult(null)
    try {
      const response = await executeAlgorithm('des', {
        operation,
        inputs: { text: values.text, key: values.key },
        options: { show_steps: showSteps },
      })
      if (!response?.success || !/^[0-9a-f]{16}$/i.test(response.data?.output_text || '')) {
        throw new Error('The DES service returned an invalid response.')
      }
      const resultData = { ...response.data }
      delete resultData.input_key
      setResult(resultData)
    } catch (err) {
      setError(err.message || 'Could not run DES. Check the backend connection.')
    } finally {
      requestInFlight.current = false
      setLoading(false)
    }
  }

  const theory = (
    <div className="space-y-4">
      <p>DES processes one 64-bit block through 16 Feistel rounds. Its 64-bit key input includes parity bits; the effective key length is 56 bits.</p>
      <p className="chapter-hint">This educational implementation handles one block at a time. It does not add padding or implement block cipher modes.</p>
      <p className="chapter-hint">DES is obsolete and must not be used to protect sensitive information.</p>
    </div>
  )
  const formulas = (
    <div className="space-y-2">
      <p className="font-mono">L(i) = R(i - 1)</p>
      <p className="font-mono">R(i) = L(i - 1) XOR F(R(i - 1), K(i))</p>
      <p className="font-mono">Encryption uses K1 through K16; decryption uses K16 through K1.</p>
    </div>
  )
  const instructions = [
    ['Enter one block', 'Use exactly 16 hexadecimal characters for the block.'],
    ['Set the key', 'Enter exactly 16 hexadecimal characters for the DES key.'],
    ['Inspect the rounds', 'Enable the trace to follow the returned DES round values.'],
  ]
  const playground = (
    <form className="chapter-form" onSubmit={run}>
      <fieldset disabled={loading}>
        <label className="chapter-operation">
          Operation
          <select
            value={operation}
            onChange={(event) => {
              setOperation(event.target.value)
              setResult(null)
              setError('')
            }}
          >
            <option value="encrypt">Encrypt block</option>
            <option value="decrypt">Decrypt block</option>
          </select>
        </label>
        <div className="chapter-fields">
          <label className="wide-field" htmlFor="des-text">
            {operation === 'decrypt' ? 'Ciphertext block (hexadecimal)' : 'Plaintext block (hexadecimal)'}
            <textarea
              id="des-text"
              rows="2"
              value={values.text}
              spellCheck={false}
              autoComplete="off"
              onChange={(event) => update('text', event.target.value)}
            />
          </label>
          <label className="wide-field" htmlFor="des-key">
            DES key (hexadecimal)
            <input
              id="des-key"
              type="text"
              value={values.key}
              spellCheck={false}
              autoComplete="off"
              onChange={(event) => update('key', event.target.value)}
            />
          </label>
        </div>
        <p className="chapter-hint">Both values must contain exactly 16 hexadecimal characters (one 64-bit block and one DES key).</p>
        <label className="flex items-center gap-2 text-sm text-gray-700 dark:text-gray-300">
          <input type="checkbox" checked={showSteps} onChange={(event) => setShowSteps(event.target.checked)} />
          Show 16-round execution trace
        </label>
        <div className="chapter-form-actions">
          <button type="submit" className="chapter-run bg-green-600">
            <Play size={14} />{loading ? 'Computing…' : 'Run DES'}
          </button>
          <button type="button" onClick={reset}>
            <RotateCcw size={14} />Reset
          </button>
        </div>
      </fieldset>
      {error && <p role="alert" className="chapter-error">{error}</p>}
      <p className="chapter-hint">No padding or multi-block modes are applied. Do not use DES for sensitive information.</p>
    </form>
  )

  return (
    <AlgorithmPage
      title="DES"
      category="Chapter 2 · Symmetric cryptography"
      theoryContent={theory}
      formulasContent={formulas}
      playgroundInputs={playground}
      outputConsole={<DESConsole data={result} status={loading ? 'loading' : result ? 'success' : 'idle'} />}
      instructions={instructions}
      tip="Compare the output with a known-answer vector, then follow how each round transforms the two halves."
    />
  )
}
