import { useEffect, useState } from 'react'
import { Layers3 } from 'lucide-react'
import PlaybackControls from './PlaybackControls.jsx'
import TerminalEmpty from './TerminalEmpty.jsx'
import './desVisualization.css'

const ROUND_VALUES = [
  ['Round key', 'round_key'],
  ['Previous left half', 'previous_left'],
  ['Previous right half', 'previous_right'],
  ['Expansion output', 'expansion_output'],
  ['XOR output', 'xor_output'],
  ['S-box output', 'sbox_output'],
  ['P-permutation output', 'p_permutation_output'],
  ['New left half', 'new_left'],
  ['New right half', 'new_right'],
]

function BitValue({ label, value }) {
  if (typeof value !== 'string') return null
  return (
    <div className="des-value">
      <span>{label}</span>
      <code>{value}</code>
    </div>
  )
}

export default function DESConsole({ data, status = 'idle' }) {
  const [roundIndex, setRoundIndex] = useState(0)
  useEffect(() => setRoundIndex(0), [data])

  if (status !== 'success' || !data) return <TerminalEmpty loading={status === 'loading'} />

  const rounds = Array.isArray(data.execution_steps) ? data.execution_steps : []
  const round = rounds[roundIndex]
  const isDecrypt = data.operation === 'decrypt'
  const keyOrder = data.round_key_order === 'reverse'
    ? 'Reverse order · K16 to K1'
    : data.round_key_order === 'forward'
      ? 'Forward order · K1 to K16'
      : 'Round-key order not provided'

  return (
    <section className="des-console" aria-label="DES result and execution trace">
      <div className="des-heading">
        <Layers3 size={16} />
        <strong>DES execution</strong>
        <span>16 FEISTEL ROUNDS</span>
      </div>

      <div className="des-output">
        <span>{isDecrypt ? 'PLAINTEXT' : 'CIPHERTEXT'}</span>
        <code>{data.output_text}</code>
      </div>

      {data.educational_note && <p className="des-note">{data.educational_note}</p>}

      {data.initial_state && (
        <details className="des-state" open>
          <summary>Initial permutation · IP</summary>
          <div className="des-value-grid">
            <BitValue label="Permuted block" value={data.initial_state.permuted_block} />
            <BitValue label="Initial left half · L0" value={data.initial_state.left} />
            <BitValue label="Initial right half · R0" value={data.initial_state.right} />
          </div>
        </details>
      )}

      {rounds.length > 0 ? (
        <div className="des-trace">
          <div className="des-round-heading">
            <div>
              <span>ROUND {round?.round ?? roundIndex + 1}</span>
              <h3>{isDecrypt ? 'Decryption round' : 'Encryption round'}</h3>
            </div>
            <span className="des-key-order">{keyOrder}</span>
          </div>
          {isDecrypt && <p className="des-note">Decryption applies the DES round keys in reverse order.</p>}
          <PlaybackControls
            count={rounds.length}
            index={roundIndex}
            onChange={setRoundIndex}
            runKey={data}
            noun="round"
          />
          {round ? (
            <div className="des-value-grid">
              {ROUND_VALUES.map(([label, property]) => (
                <BitValue key={property} label={label} value={round[property]} />
              ))}
            </div>
          ) : (
            <p className="des-empty">The selected round is not present in the returned trace.</p>
          )}
        </div>
      ) : (
        <p className="des-empty">No execution trace was returned. Enable “Show 16-round execution trace” to inspect the DES rounds.</p>
      )}

      {data.final_state && (
        <details className="des-state" open>
          <summary>Final swap and inverse permutation</summary>
          <div className="des-value-grid">
            <BitValue label="Swapped block · R16 || L16" value={data.final_state.swapped_block} />
            <BitValue label="Inverse permutation result" value={data.final_state.inverse_permutation_result} />
            <BitValue label="Final output" value={data.final_state.output_text} />
          </div>
        </details>
      )}
    </section>
  )
}
