import React from 'react'
import { renderToString } from 'react-dom/server'
import { createServer } from 'vite'
const server = await createServer({ server: { middlewareMode: true }, appType: 'custom' })
try {
  const { MemoryRouter } = await server.ssrLoadModule('react-router-dom')
  const { default: App } = await server.ssrLoadModule('/src/App.jsx')
  const { ThemeProvider } = await server.ssrLoadModule('/src/context/ThemeContext.jsx')
  const { CatalogProvider } = await server.ssrLoadModule('/src/context/CatalogContext.jsx')
  const { lessons } = await server.ssrLoadModule('/src/components/layout/lessons.js')
  const { chapterLabs, initialValues, buildLabInputs } = await server.ssrLoadModule('/src/pages/algorithms/chapterLabConfig.js')
  const create = React.createElement
  const payloads = []
  for (const [slug, config] of Object.entries(chapterLabs)) {
    const html = renderToString(create(MemoryRouter, { initialEntries: ['/algorithms/' + slug] }, create(ThemeProvider, null, create(CatalogProvider, null, create(App)))))
    if (!html.includes(config.title.replaceAll('&', '&amp;')) || !html.includes('Run lab') || html.includes('Page not found')) throw new Error('Route did not render: ' + slug)
    if (!lessons.some((lesson) => lesson.slug === slug)) throw new Error('Lesson missing: ' + slug)
    const values = initialValues(config)
    const operation = config.operations[0][0]
    const fields = config.fields.filter((field) => !field.show || field.show(values, operation))
    payloads.push({ slug, operation, inputs: buildLabInputs(fields, values, operation) })
    if (!html.includes('Resize playground and terminal')) throw new Error('Resizer missing: ' + slug)
    console.log('Rendered ' + slug)
  }
  const { writeFile } = await import('node:fs/promises')
  const payloadArgument = process.argv.find((argument) => argument.startsWith('--payloads='))
  if (payloadArgument) await writeFile(payloadArgument.slice('--payloads='.length), JSON.stringify(payloads, null, 2))
  console.log('All ' + payloads.length + ' routes render their playground, resizer and lesson.')
} finally { await server.close() }

