import { useEffect, useState } from 'react'
import { Play, Pause, SkipBack, SkipForward, ChevronLeft, ChevronRight } from 'lucide-react'
import { clampIndex, playbackTransition } from './visualModels.js'
import './learningVisuals.css'

export default function PlaybackControls({ count, index, onChange, runKey, onPlayingChange, noun = 'step' }) {
  const [playing, setPlaying] = useState(false)
  const [speed, setSpeed] = useState(1)
  const current = clampIndex(index, count)
  useEffect(() => { setPlaying(false) }, [runKey])
  useEffect(() => { onPlayingChange?.(playing) }, [playing, onPlayingChange])
  useEffect(() => {
    if (!playing || count < 2) return
    if (current >= count - 1) { setPlaying(false); return }
    const timer = setTimeout(() => onChange(playbackTransition(current, count, 'tick')), 1200 / speed)
    return () => clearTimeout(timer)
  }, [playing, current, count, speed, onChange])
  useEffect(() => {
    const pauseWhenHidden = () => { if (document.hidden) setPlaying(false) }
    document.addEventListener('visibilitychange', pauseWhenHidden)
    return () => document.removeEventListener('visibilitychange', pauseWhenHidden)
  }, [])
  const go = (action) => { setPlaying(false); onChange(playbackTransition(current, count, action)) }
  const toggle = () => {
    if (!playing && current >= count - 1) onChange(0)
    setPlaying((value) => !value)
  }
  return <div className="learning-playback" role="group" aria-label="Visualization playback controls">
    <div className="learning-playback-buttons">
      <button type="button" aria-label="Restart visualization" title="Restart" disabled={!count} onClick={() => go('restart')}><SkipBack size={14} /></button>
      <button type="button" aria-label="Previous visual step" disabled={current === 0 || !count} onClick={() => go('previous')}><ChevronLeft size={15} /></button>
      <button type="button" className="learning-play-toggle" aria-label={playing ? 'Pause animation' : 'Play animation'} aria-pressed={playing} disabled={count < 2} onClick={toggle}>{playing ? <Pause size={14} /> : <Play size={14} />}<span>{playing ? 'Pause' : 'Play'}</span></button>
      <button type="button" aria-label="Next visual step" disabled={!count || current === count - 1} onClick={() => go('next')}><ChevronRight size={15} /></button>
      <button type="button" aria-label="Show final step" title="Show final step" disabled={!count || current === count - 1} onClick={() => go('finish')}><SkipForward size={14} /></button>
      <label className="learning-speed"><span>Speed</span><select aria-label="Animation speed" value={speed} onChange={(event) => setSpeed(Number(event.target.value))}>{[0.5, 1, 2, 4].map((value) => <option key={value} value={value}>{value}×</option>)}</select></label>
      <span className="learning-position" aria-live="off">{count ? current + 1 : 0} / {count} {noun}s</span>
    </div>
    <input type="range" aria-label="Visualization step" aria-valuetext={noun + ' ' + (current + 1) + ' of ' + count} min={0} max={Math.max(0, count - 1)} step={1} value={current} disabled={count < 2} onChange={(event) => go(Number(event.target.value))} />
  </div>
}

