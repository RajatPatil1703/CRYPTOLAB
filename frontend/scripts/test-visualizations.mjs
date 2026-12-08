import assert from 'node:assert/strict'
import { readFile, writeFile, mkdtemp, unlink, rmdir } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { execFileSync } from 'node:child_process'
import React from 'react'
import { renderToString } from 'react-dom/server'
import { createServer } from 'vite'

const file = process.argv[2]
const server = await createServer({ server: { middlewareMode: true }, appType: 'custom' })
try {
  let fixtures
  if (file) fixtures = JSON.parse(await readFile(file, 'utf8'))
  else {
    const { chapterLabs, initialValues, buildLabInputs } = await server.ssrLoadModule('/src/pages/algorithms/chapterLabConfig.js')
    const payloads = Object.entries(chapterLabs).map(([slug, config]) => {
      const values = initialValues(config), operation = config.operations[0][0]
      const fields = config.fields.filter((field) => !field.show || field.show(values, operation))
      return { slug, operation, inputs: buildLabInputs(fields, values, operation) }
    })
    const directory = await mkdtemp(join(tmpdir(), 'cryptolab-visual-tests-'))
    const inputPath = join(directory, 'inputs.json'), outputPath = join(directory, 'results.json')
    try {
      await writeFile(inputPath, JSON.stringify(payloads))
      const python = process.env.CRYPTOLAB_PYTHON || (process.platform === 'win32' ? 'py' : 'python3')
      execFileSync(python, ['-B', resolve('../backend/tests/export_visualization_fixtures.py'), inputPath, outputPath, '--variants', '--quiet'], { encoding: 'utf8' })
      fixtures = JSON.parse(await readFile(outputPath, 'utf8'))
    } finally {
      await unlink(inputPath).catch(() => {})
      await unlink(outputPath).catch(() => {})
      await rmdir(directory)
    }
  }
  const { default: View } = await server.ssrLoadModule('/src/components/visualizations/AlgorithmVisualization.jsx')
  const { default: Controls } = await server.ssrLoadModule('/src/components/visualizations/PlaybackControls.jsx')
  const { getVisualizationFrames, getVisualizationModel, playbackTransition, finiteCurvePoints, visualizationKind } = await server.ssrLoadModule('/src/components/visualizations/visualModels.js')
  let renders = 0
  for (const fixture of fixtures) {
    const { slug, result, inputs, operation } = fixture
    const frames = getVisualizationFrames(slug, result, inputs, operation)
    assert.ok(frames.length > 0, slug + ': no frames')
    assert.notEqual(visualizationKind(slug), 'workflow', slug + ': missing family view')
    for (const index of [...new Set([0, Math.floor(frames.length / 2), frames.length - 1])]) {
      const model = getVisualizationModel(slug, result, inputs, operation, frames[index])
      assert.ok(model.kind, slug + ': missing model')
      const html = renderToString(React.createElement(View, { slug, result, inputs, operation, index, onIndexChange() {} }))
      assert.ok(html.includes('Interactive algorithm visualization'), slug)
      assert.ok(html.includes('Visualization playback controls'), slug)
      assert.ok(!html.includes('NaN') && !html.includes('undefined'), slug + ': invalid displayed value')
      assert.ok(html.includes('FOCUS'), slug + ': no current frame')
      if (slug === 'caesar' && operation === 'decrypt' && index === 0) assert.ok(html.includes('<b>K</b><span>↑</span><b>H</b>'), 'Caesar decryption mapping points in the wrong direction')
      if (slug === 'monoalphabetic' && operation === 'decrypt' && index === 0) assert.ok(html.includes('<b>H</b><span>↑</span><b>I</b>'), 'Substitution decryption must travel from cipher to plain alphabet')
      renders++
    }
    if (['columnar', 'double-transposition'].includes(slug)) {
      const frame = frames.at(-1).visual
      assert.equal(frame.sourceForOutput.map((i) => frame.input[i]).join(''), result.summary.output_text, slug + ': movement does not reproduce computed output')
      assert.equal(new Set(frame.sourceForOutput).size, frame.input.length, slug + ': mapping is not a permutation')
    }
    if (process.env.VISUAL_TEST_VERBOSE) console.log('Visualized ' + slug + ' · ' + frames.length + ' frames')
  }
  // Playback boundary/transport rules used by both buttons and auto-advance.
  assert.equal(playbackTransition(0, 5, 'previous'), 0)
  assert.equal(playbackTransition(4, 5, 'tick'), 4)
  assert.equal(playbackTransition(4, 5, 'restart'), 0)
  assert.equal(playbackTransition(0, 5, 'finish'), 4)
  assert.equal(playbackTransition(1, 5, 'next'), 2)
  assert.equal(playbackTransition(1, 5, '3'), 3)
  assert.equal(playbackTransition(0, 0, 'tick'), 0)
  assert.ok(finiteCurvePoints(17, 2, 2).some(([x, y]) => x === 5 && y === 1))
  const controlHtml = renderToString(React.createElement(Controls, { count: 5, index: 2, onChange() {}, runKey: 'test' }))
  assert.ok(controlHtml.includes('Play animation') && controlHtml.includes('Animation speed') && controlHtml.includes('Visualization step'))
  console.log('Passed ' + renders + ' visualization renders across ' + fixtures.length + ' real API fixtures, actual permutation mappings and playback boundary checks.')
} finally { await server.close() }

