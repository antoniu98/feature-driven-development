import { expect, test } from 'claude-code/testing'

const DIR = '/w/.agent/features/0024-reseller-page'
const OTHER = '/w/.agent/features/0023-checkout'
const FILES: Record<string, string> = {
  [`${DIR}/PRD.md`]: '---\nstatus: approved\ndesign: none\n---\n# PRD',
  [`${DIR}/Engineering.md`]: '---\nstatus: approved\n---\n# Eng',
  [`${DIR}/tasks/01-a.json`]: JSON.stringify({ id: '01', slug: 'a', title: 'Build the page', status: 'done' }),
  [`${DIR}/tasks/02-b.json`]: JSON.stringify({ id: '02', slug: 'b', title: 'Wire the form', status: 'review' }),
  [`${OTHER}/PRD.md`]: '---\nstatus: draft\n---',
  [`${DIR}/tasks/03-c.json`]: JSON.stringify({ id: '03', slug: 'c', title: 'Add analytics', status: 'in_progress' }),
}
const entry = (name: string) => ({ name, kind: 'file', size: 1, mtimeMs: 1, isLink: false })

const PANE = {
  plugin: 'fdd-progress',
  component: 'Pane',
  requestId: 'fdd-progress',
  props: { title: 'FDD progress', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 40 }, view: {} },
} as const

test('pane shows phases, buckets tasks, and summarizes on demand', async ($, on) => {
  const asked: string[] = []
  on('command.register', () => ({ value: { command: 'fdd-progress' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path)
    const names = Object.keys(FILES).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(names)].map(entry) } as never
  })
  on('fs.read', (_, e) => {
    const text = FILES[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })
  on('model.complete', (_, e) => {
    asked.push(String((e as { model?: string }).model))

    return { value: { isAnswered: true, text: 'Built the page.\n- R1 reseller signup', usage: {} } } as never
  })

  await $.command.run({ command: 'fdd-progress', args: DIR } as never)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  expect(await ui.find({ type: 'Text', text: /^BLOCKED/ })).toBeTruthy()
  expect(await ui.find({ type: 'Text', text: /^IN PROGRESS/ })).toBeTruthy()
  expect(await ui.find({ type: 'Text', text: /Wire the form/ })).toBeTruthy()
  expect(await ui.find({ type: 'Text', text: /needs review/ })).toBeTruthy()

  // Done starts collapsed; its toggle opens it.
  expect(await ui.find({ type: 'Text', text: /Build the page/ })).toBeFalsy()
  await ui.press({ key: 'bucket-toggle-Done' })
  expect(await ui.find({ type: 'Text', text: /Build the page/ })).toBeTruthy()

  // Summary asks Haiku; the summary then stays and the button becomes Regenerate.
  await ui.press({ key: 'summary-product' })
  expect(asked).toEqual(['haiku'])
  expect(await ui.find({ type: 'Markdown', text: /R1 reseller signup/ })).toBeTruthy()
  expect(await ui.find({ type: 'Button', text: /Regenerate/ })).toBeTruthy()
  await ui.press({ key: 'summary-product' })
  expect(asked).toEqual(['haiku', 'haiku'])
  expect(await ui.find({ type: 'Markdown', text: /R1 reseller signup/ })).toBeTruthy()

  // Collapse all hides every stage body.
  await ui.press({ key: 'toggle-all' })
  await ui.press({ key: 'toggle-all' })
  expect(await ui.find({ type: 'Text', text: /Wire the form/ })).toBeFalsy()
  await ui.unmount()
})

test('the band above the prompt toggles the pane', async ($, on) => {
  const calls: string[] = []
  on('command.register', () => ({ value: { command: 'fdd-progress' } }))
  on('ui.open', () => {
    calls.push('open')

    return { value: { isPlaced: true } } as never
  })
  on('ui.close', () => {
    calls.push('close')

    return { value: undefined } as never
  })
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path)
    const names = Object.keys(FILES).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(names)].map(entry) } as never
  })
  on('fs.read', (_, e) => {
    const text = FILES[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })

  await $.command.run({ command: 'fdd-progress', args: DIR } as never)
  const band = await $.ui.mount({
    plugin: 'fdd-progress',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 3, bodyColumns: 80, scroll: { offset: 0, bodyRows: 3 }, view: {} },
  } as never)

  expect(await band.find({ type: 'Text', text: /Build · 1\/3 tasks/ })).toBeTruthy()
  await band.press({ key: 'fdd-progress-toggle' })
  await band.press({ key: 'fdd-progress-toggle' })
  expect(calls).toEqual(['open', 'open', 'close', 'open'])
  await band.unmount()
})

test('picking a feature pins the pane until Follow is picked', async ($, on) => {
  on('command.register', () => ({ value: { command: 'fdd-progress' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }) as never)
  on('tool.call', () => ({ result: {} }) as never)
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path).replace(/^\.agent/, '/w/.agent')
    const names = Object.keys(FILES).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(names)].map(name => ({ ...entry(name), kind: /^\d{4}-/.test(name) ? 'dir' : 'file' })) } as never
  })
  on('fs.read', (_, e) => {
    const text = FILES[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })

  await $.tool.call({ tool: 'Read', file_path: `${DIR}/PRD.md` } as never)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(await ui.find({ type: 'Text', text: /^0024-reseller-page$/ })).toBeTruthy()

  await ui.select({ key: 'feature-picker', value: OTHER } as never)
  expect(await ui.find({ type: 'Text', text: /^0023-checkout$/ })).toBeTruthy()

  // Pinned: the run touching 0024 does not move the pane.
  await $.tool.call({ tool: 'Read', file_path: `${DIR}/PRD.md` } as never)
  expect(await ui.find({ type: 'Text', text: /^0023-checkout$/ })).toBeTruthy()

  // Following again: the next touch moves it.
  await ui.select({ key: 'feature-picker', value: 'follow' } as never)
  await $.tool.call({ tool: 'Read', file_path: `${DIR}/PRD.md` } as never)
  expect(await ui.find({ type: 'Text', text: /^0024-reseller-page$/ })).toBeTruthy()
  await ui.unmount()
})

test('a pane waiting undrawn leaves the band on Show progress, and its press opens it', async ($, on) => {
  const calls: string[] = []
  // Opens the mod makes on its own wait undrawn on a narrow window; the person's press places it.
  let placed = false
  on('command.register', () => ({ value: { command: 'fdd-progress' } }))
  on('ui.open', () => {
    calls.push('open')

    return { value: placed ? { isPlaced: true } : { isPlaced: false, reason: 'unasked under 144 columns' } } as never
  })
  on('ui.close', () => {
    calls.push('close')

    return { value: undefined } as never
  })
  on('tool.call', () => ({ result: {} }) as never)
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path)
    const names = Object.keys(FILES).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(names)].map(entry) } as never
  })
  on('fs.read', (_, e) => {
    const text = FILES[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })

  await $.tool.call({ tool: 'Read', file_path: `${DIR}/PRD.md` } as never)
  await new Promise(resolve => setTimeout(resolve, 0)) // setFolder opens the pane without awaiting it
  const band = await $.ui.mount({
    plugin: 'fdd-progress',
    component: 'AbovePrompt',
    surface: 'desktop',
    props: { hasSurvey: false, isCollapsed: false, isWorking: false, maxRows: 3, bodyColumns: 80, scroll: { offset: 0, bodyRows: 3 }, view: {} },
  } as never)

  expect(await band.find({ type: 'Button', text: /Show progress/ })).toBeTruthy()
  placed = true
  await band.press({ key: 'fdd-progress-toggle' })
  expect(calls).toEqual(['open', 'open'])
  expect(await band.find({ type: 'Button', text: /Hide progress/ })).toBeTruthy()
  await band.unmount()
})

test('the picker lists features of every git worktree, even ones no tool touched', async ($, on) => {
  const WORKTREE = '/wt/fddd-other'
  const files: Record<string, string> = { ...FILES, [`${WORKTREE}/.agent/features/0030-from-worktree/PRD.md`]: '---\nstatus: draft\n---' }
  const runs: string[][] = []
  on('command.register', () => ({ value: { command: 'fdd-progress' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }) as never)
  on('process.run', (_, e) => {
    runs.push([...(e as { argv: string[] }).argv])
    const stdout = `worktree /w\nHEAD abc\nbranch refs/heads/main\n\nworktree ${WORKTREE}\nHEAD def\nbranch refs/heads/other\n\nworktree /gone\nHEAD 123\ndetached\nprunable gitdir file points to non-existent location\n`

    return { value: { exitCode: 0, stdout, stderr: '' } } as never
  })
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path)
    const names = Object.keys(files).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(names)].map(name => ({ ...entry(name), kind: /^\d{4}-/.test(name) ? 'dir' : 'file' })) } as never
  })
  on('fs.read', (_, e) => {
    const text = files[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })

  await $.command.run({ command: 'fdd-progress', args: DIR } as never)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const picker = JSON.stringify(await ui.find({ key: 'feature-picker' }))

  expect(runs).toContainEqual(['git', 'worktree', 'list', '--porcelain'])
  expect(picker).toContain(`${WORKTREE}/.agent/features/0030-from-worktree`)
  expect(picker).not.toContain('/gone')
  await ui.unmount()
})

test('the picker keeps one copy per feature and stays within the 64 options a Select takes', async ($, on) => {
  const roots = ['/wt/a', '/wt/b', '/wt/0050-own-worktree']
  const names = Array.from({ length: 70 }, (_, i) => `${String(i + 1).padStart(4, '0')}-${i + 1 === 50 ? 'own-worktree' : 'f'}`)
  const files: Record<string, string> = { ...FILES }
  for (const root of roots) for (const name of names) files[`${root}/.agent/features/${name}/PRD.md`] = '---\nstatus: draft\n---'
  files[`/wt/a/.agent/features/0024-reseller-page/PRD.md`] = '---\nstatus: draft\n---'
  on('command.register', () => ({ value: { command: 'fdd-progress' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }) as never)
  on('process.run', () => ({ value: { exitCode: 0, stdout: roots.map(root => `worktree ${root}\nHEAD abc\n`).join('\n'), stderr: '' } }) as never)
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path)
    const listed = Object.keys(files).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(listed)].map(name => ({ ...entry(name), kind: /^\d{4}-/.test(name) ? 'dir' : 'file' })) } as never
  })
  on('fs.read', (_, e) => {
    const text = files[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })

  await $.command.run({ command: 'fdd-progress', args: DIR } as never)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const picker = JSON.stringify(await ui.find({ key: 'feature-picker' }))
  const values = [...picker.matchAll(/"value":"([^"]+)"/g)].map(match => match[1]!).filter(value => value !== 'follow')
  const options = [...new Set(values)]

  expect(options.length).toBe(63)
  expect(new Set(options.map(value => value.split('/').pop())).size).toBe(options.length)
  // The tracked folder stays as tracked; a worktree named after a feature holds that feature's copy.
  expect(picker).toContain(`"value":"${DIR}"`)
  expect(picker).not.toContain('/wt/a/.agent/features/0024-reseller-page')
  expect(picker).toContain('/wt/0050-own-worktree/.agent/features/0050-own-worktree')
  expect(picker).toContain('0070-f')
  await ui.unmount()
})

test('a relative feature path missing here is followed in the worktree that has it', async ($, on) => {
  const OWN = '/wt/0024-reseller-page'
  const files: Record<string, string> = {}
  for (const [path, text] of Object.entries(FILES)) if (path.startsWith(DIR)) files[path.replace('/w/', `${OWN}/`)] = text
  on('ui.open', () => ({ value: { isPlaced: true } }) as never)
  on('tool.call', () => ({ result: {} }) as never)
  on('process.run', () => ({ value: { exitCode: 0, stdout: `worktree /w\nHEAD abc\n\nworktree ${OWN}\nHEAD def\n`, stderr: '' } }) as never)
  on('fs.exists', (_, e) => {
    const path = String((e as { path?: string }).path)

    return { value: Object.keys(files).some(p => p.startsWith(`${path}/`)) } as never
  })
  on('fs.list', (_, e) => {
    const dir = String((e as { path?: string }).path)
    const names = Object.keys(files).filter(p => p.startsWith(`${dir}/`)).map(p => p.slice(dir.length + 1).split('/')[0]!)

    return { value: [...new Set(names)].map(entry) } as never
  })
  on('fs.read', (_, e) => {
    const text = files[String((e as { path?: string }).path)]
    if (text === undefined) throw new Error('ENOENT')

    return { value: text } as never
  })

  await $.tool.call({ tool: 'Bash', command: `cd ${OWN} && cat .agent/features/0024-reseller-page/PRD.md` } as never)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })

  expect(await ui.find({ type: 'Text', text: `${OWN}/.agent/features/0024-reseller-page` })).toBeTruthy()
  expect(await ui.find({ type: 'Text', text: /1\/3 tasks/ })).toBeTruthy()
  await ui.unmount()
})
