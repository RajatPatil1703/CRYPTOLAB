import { Children, cloneElement, useId, useRef, useState } from 'react'
import { GripHorizontal, RotateCcw } from 'lucide-react'

const STORAGE_KEY = 'cryptolab-workspace-split'
const DEFAULT_SHARE = 55
const clamp = (value) => Math.min(80, Math.max(20, value))

function initialShare() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    const value = saved === null ? NaN : Number(saved)
    if (Number.isFinite(value)) return clamp(value)
  } catch { /* Use the default when storage is unavailable. */ }
  return DEFAULT_SHARE
}

export default function ResizableWorkspace({ children }) {
  const [share, setShare] = useState(initialShare)
  const [dragging, setDragging] = useState(false)
  const root = useRef(null)
  const divider = useRef(null)
  const activePointer = useRef(null)
  const currentShare = useRef(share)
  const id = useId()
  const editorId = id + '-playground'
  const terminalId = id + '-terminal'
  const helpId = id + '-resize-help'
  const [tabs, editor, terminal] = Children.toArray(children)

  const update = (value) => {
    const next = clamp(value)
    currentShare.current = next
    setShare(next)
  }
  const save = () => {
    try { localStorage.setItem(STORAGE_KEY, String(currentShare.current)) } catch { /* Resizing still works without storage. */ }
  }
  const reset = () => { update(DEFAULT_SHARE); save() }
  const resizeAt = (clientY) => {
    const bounds = root.current.getBoundingClientRect()
    const tabsHeight = root.current.firstElementChild.getBoundingClientRect().height
    const dividerHeight = divider.current.getBoundingClientRect().height
    const available = bounds.height - tabsHeight - dividerHeight
    if (available > 0) update(((clientY - bounds.top - tabsHeight - dividerHeight / 2) / available) * 100)
  }
  const start = (event) => {
    if (event.button !== 0 || activePointer.current !== null) return
    event.preventDefault()
    activePointer.current = event.pointerId
    event.currentTarget.setPointerCapture(event.pointerId)
    event.currentTarget.focus()
    setDragging(true)
  }
  const end = (event) => {
    if (activePointer.current !== event.pointerId) return
    activePointer.current = null
    setDragging(false)
    save()
    if (event.currentTarget.hasPointerCapture(event.pointerId)) event.currentTarget.releasePointerCapture(event.pointerId)
  }
  const onKeyDown = (event) => {
    const increment = event.shiftKey ? 10 : 5
    const values = {
      ArrowUp: currentShare.current - increment,
      ArrowDown: currentShare.current + increment,
      Home: 20,
      End: 80,
      Enter: DEFAULT_SHARE,
    }
    if (!(event.key in values)) return
    event.preventDefault()
    update(values[event.key])
    save()
  }

  return <section ref={root} className={'experiment-panel resizable-workspace' + (dragging ? ' is-resizing' : '')} aria-label="Interactive cipher workspace" style={{ '--playground-share': share + 'fr', '--terminal-share': (100 - share) + 'fr' }}>
    {tabs}
    {cloneElement(editor, { id: editorId })}
    <div className="workspace-resizer" ref={divider}>
      <div role="separator" tabIndex={0} aria-label="Resize playground and terminal" aria-orientation="horizontal" aria-controls={editorId + ' ' + terminalId} aria-describedby={helpId} aria-valuemin={20} aria-valuemax={80} aria-valuenow={Math.round(share)} aria-valuetext={'Playground ' + Math.round(share) + '%, terminal ' + Math.round(100 - share) + '%'} className="workspace-resize-handle" title="Drag to resize · Arrow keys to adjust · Double-click to reset"
        onPointerDown={start}
        onPointerMove={(event) => { if (activePointer.current === event.pointerId) resizeAt(event.clientY) }}
        onPointerUp={end}
        onPointerCancel={end}
        onLostPointerCapture={end}
        onKeyDown={onKeyDown}
        onDoubleClick={reset}>
        <span>Playground {Math.round(share)}%</span><GripHorizontal size={15} /><span>Terminal {Math.round(100 - share)}%</span>
      </div>
      <button type="button" className="workspace-resize-reset" onClick={reset} aria-label="Reset playground and terminal sizes" title="Reset panel sizes"><RotateCcw size={12} /></button>
      <span id={helpId} className="sr-only">Drag up or down to resize. Use the up and down arrow keys for five percent steps, or Shift for ten percent. Home and End select the limits. Enter resets the sizes.</span>
    </div>
    {cloneElement(terminal, { id: terminalId })}
  </section>
}
