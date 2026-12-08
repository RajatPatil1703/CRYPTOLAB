import { useMemo, useState } from 'react'
import TerminalEmpty from './TerminalEmpty.jsx'
import AlgorithmVisualization from './AlgorithmVisualization.jsx'

export default function OutputConsole({ data = null, steps = [], outputText, status = 'idle' }) {
  const [copyStatus, setCopyStatus] = useState('')
  const result = useMemo(() => data || {
    steps, output_text: outputText, input_text: steps.map((step) => step.original_character || '').join(''),
    normalized_key: steps.find((step) => step.normalized_key != null)?.normalized_key ?? 0,
  }, [data, steps, outputText])
  if (status === 'idle') return <TerminalEmpty />
  const copy = async () => {
    try { await navigator.clipboard.writeText(outputText || result.output_text || ''); setCopyStatus('Copied') }
    catch { setCopyStatus('Select the result text to copy it.') }
  }
  return <div className="space-y-4 p-4">
    <AlgorithmVisualization slug="caesar" result={result} operation={result.operation || 'encrypt'} />
    <div className="p-3 border border-green-800 bg-green-900/20 rounded">
      <strong className="text-green-400">Final result</strong><p className="font-mono break-all mt-2">{outputText || result.output_text}</p>
      <button type="button" onClick={copy} className="mt-2 border border-gray-600 px-3 py-1 rounded text-xs">Copy result</button>
      {copyStatus && <span role="status" className="ml-2 text-xs">{copyStatus}</span>}
    </div>
    <details><summary className="cursor-pointer text-sm">All character calculations</summary><ol className="font-mono text-xs mt-3 space-y-2">{steps.map((step, index) => <li key={index}>{step.original_character} → {step.result_character}: {step.formula}</li>)}</ol></details>
  </div>
}
