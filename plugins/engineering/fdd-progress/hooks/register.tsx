import { atom, read, update } from 'claude-code'
import type { EngineInterface as Engine, Register } from 'claude-code'

import type { Phase, PhaseId, Snapshot, Task } from '../types'
import { bucketOf, featureFolderIn, phasesOf, parseTask } from './feature'
import type { Bucket, Docs } from './feature'

const PANE = 'fdd-progress'
const POLL_MS = 3000
const MAX_DOC_CHARS = 80_000
const MAX_CHOICES = 63

const folder = atom({ plugin: 'fdd-progress', key: 'folder' } as const, null, { shape: 'folder-1' })
const snapshot = atom({ plugin: 'fdd-progress', key: 'snapshot' } as const, null, { shape: 'snapshot-1' })
const open = atom({ plugin: 'fdd-progress', key: 'open' } as const, {}, { shape: 'open-1' })
const summaries = atom({ plugin: 'fdd-progress', key: 'summaries' } as const, {}, { shape: 'summaries-3' })
const paneOpen = atom({ plugin: 'fdd-progress', key: 'paneOpen' } as const, false, { shape: 'pane-open-1' })
const isPinned = atom({ plugin: 'fdd-progress', key: 'isPinned' } as const, false, { shape: 'pinned-1' })
const known = atom({ plugin: 'fdd-progress', key: 'known' } as const, [], { shape: 'known-1' })
const FOLLOW = 'follow'
const buckets = atom({ plugin: 'fdd-progress', key: 'buckets' } as const, {}, { shape: 'buckets-1' })

const ICON = { done: '🟢', current: '🟠', pending: '⚪', skipped: '⚫' } as const
const TONE = { done: 'success', current: 'claude', pending: 'inactive', skipped: 'inactive' } as const
const BUCKETS: { name: Bucket; tone: string; isOpen: boolean }[] = [
  { name: 'In progress', tone: 'claude', isOpen: true },
  { name: 'Blocked', tone: 'warning', isOpen: true },
  { name: 'To do', tone: 'text', isOpen: true },
  { name: 'Done', tone: 'success', isOpen: false },
]

const SUMMARY_SYSTEM = `You summarize one phase of a Feature-Driven-Design run for a developer glancing at a progress pane.
Plain text only, no headings, no preamble.
First, what was done: 1-2 sentences (up to 4 for a PRD or an engineering doc).
Then one line per item, each starting with "- ": for a PRD every requirement or user story with its id; for an engineering doc every component, contract or key decision; for other phases the key outcomes. At most 12 lines.
For the Build phase, instead write three sections, each a plain label line followed by "- " lines: "Done:" (one short line per done task), "In progress / stuck:" (one line per in_progress, blocked or review task: what it does, and if it is stuck, why), "Left:" (one short line per todo task). Skip an empty section. Never mention tests or validation.`

let lastSignature = ''
// Where the last pane render got to, read by its .catch.
let draw = { startedAt: 0, stage: 'not started', options: 0 }

const textOf = ($: Engine, path: string) => $.fs.read(path).then(String).catch(() => undefined)

async function readTasks($: Engine, dir: string): Promise<Task[]> {
  const entries = await $.fs.list(`${dir}/tasks`).catch(() => [])
  const texts = await Promise.all(
    entries.filter(one => one.name.endsWith('.json')).map(one => textOf($, `${dir}/tasks/${one.name}`)),
  )

  return texts
    .map(text => (text ? parseTask(text) : null))
    .filter((task): task is Task => task !== null)
    .sort((a, b) => a.id.localeCompare(b.id))
}

async function refresh($: Engine) {
  const dir = await read($, folder)
  if (!dir) return
  const listing = [...(await $.fs.list(dir).catch(() => [])), ...(await $.fs.list(`${dir}/tasks`).catch(() => []))]
  const signature = dir + listing.map(one => `${one.name}:${one.mtimeMs}`).join('|')
  if (signature === lastSignature) return
  lastSignature = signature
  const [prd, design, engineering, validation, tasks] = await Promise.all([
    textOf($, `${dir}/PRD.md`),
    textOf($, `${dir}/Design.md`),
    textOf($, `${dir}/Engineering.md`),
    textOf($, `${dir}/Validation.md`),
    readTasks($, dir),
  ])
  const docs: Docs = { prd, design, engineering, validation }
  await update($, snapshot, () => ({ folder: dir, phases: phasesOf(docs, tasks), tasks }))
}

// The flag flips before the call so a quick second press sees the new state.
async function openPane($: Engine) {
  await update($, paneOpen, () => true)
  // An open the mod makes on its own (session start, a tool call) waits undrawn on a narrow window,
  // so the band must keep offering Show progress: the person's press places it at any width.
  const { isPlaced } = await $.ui.open({ id: PANE, title: 'FDD progress' })
  if (!isPlaced) await update($, paneOpen, () => false)
}

async function togglePane($: Engine) {
  if (!(await read($, paneOpen))) return openPane($)
  await update($, paneOpen, () => false)
  await $.ui.close({ id: PANE })
}

async function setFolder($: Engine, dir: string) {
  await update($, known, list => (list.includes(dir) ? list : [...list, dir]))
  if ((await read($, folder)) === dir) return
  await update($, folder, () => dir)
  await update($, summaries, () => ({}))
  await update($, open, () => ({}))
  await refresh($)
  void openPane($)
}

// shortcut: picks the highest-numbered feature in the working directory; other worktrees' runs are in the picker, or followed once a tool touches them.
// A manual pick pins the pane: tool calls stop moving it until "Follow the active run" is picked again.
async function pickFeature($: Engine, value: string) {
  if (value === FOLLOW) return update($, isPinned, () => false)
  await update($, isPinned, () => true)
  await setFolder($, value)
}

const rootOf = (dir: string) => dir.slice(0, dir.lastIndexOf('.agent/features/'))
const nameOf = (dir: string) => dir.split('/').pop() ?? dir

// Every live checkout of this repo (`git worktree list`), so a run started in another worktree shows without a tool touching it.
async function worktreeRoots($: Engine): Promise<string[]> {
  const listed = await $.process.run(['git', 'worktree', 'list', '--porcelain']).catch(() => null)
  if (listed?.exitCode !== 0) return []

  return listed.stdout
    .split(/\n\n/)
    .filter(block => !/^prunable/m.test(block))
    .flatMap(block => /^worktree (.+)$/m.exec(block)?.[1] ?? [])
    .map(path => `${path}/`)
}

// Features in this checkout, in every git worktree, and in every checkout a tracked folder came from.
async function featureChoices($: Engine): Promise<string[]> {
  const seen = await read($, known)
  const roots = [...new Set(['', ...seen.map(rootOf), ...(await worktreeRoots($))])]
  const listed = await Promise.all(
    roots.map(async root => {
      const entries = await $.fs.list(`${root}.agent/features`).catch(() => [])

      return entries.filter(one => one.kind === 'dir' && /^\d{4}-/.test(one.name)).map(one => `${root}.agent/features/${one.name}`)
    }),
  )

  // Every worktree holds a copy of each feature: keep one per name, the tracked folder first, then this checkout's,
  // then the copy in a worktree named after the feature, else the first found.
  const cwd = await $.session.cwd().catch(() => '')
  const tracked = await read($, folder)
  const rank = (dir: string) =>
    dir === tracked ? 0
    : !dir.startsWith('/') || (cwd !== '' && dir.startsWith(`${cwd}/`)) ? 1
    : nameOf(rootOf(dir).replace(/\/$/, '')) === nameOf(dir) ? 2
    : 3
  const byName = new Map<string, string>()
  for (const dir of [...seen, ...listed.flat()]) {
    const kept = byName.get(nameOf(dir))
    if (kept === undefined || rank(dir) < rank(kept)) byName.set(nameOf(dir), dir)
  }
  const sorted = [...byName.values()].sort((a, b) => nameOf(b).localeCompare(nameOf(a)))
  // shortcut: a Select takes at most 64 options and Follow is one, so only the 63 newest features (plus a pinned older one) show; add a search past that.
  const top = sorted.slice(0, MAX_CHOICES)

  return tracked && sorted.includes(tracked) && !top.includes(tracked) ? [...top.slice(0, MAX_CHOICES - 1), tracked] : top
}

// A relative path is the working directory's; when the folder is not there (a `cd` into another worktree first),
// take the worktree that has it, preferring one named after the feature.
async function resolveFeature($: Engine, dir: string): Promise<string> {
  if (dir.startsWith('/') || (await $.fs.exists(dir).catch(() => false))) return dir
  const candidates = (await worktreeRoots($)).map(root => `${root}${dir}`)
  const present = await Promise.all(candidates.map(path => $.fs.exists(path).catch(() => false)))
  const found = candidates.filter((_, index) => present[index])

  return found.find(path => nameOf(rootOf(path).replace(/\/$/, '')) === nameOf(path)) ?? found[0] ?? dir
}

async function newestFeature($: Engine): Promise<string | null> {
  const entries = await $.fs.list('.agent/features').catch(() => [])
  const names = entries.filter(one => one.kind === 'dir' && /^\d{4}-/.test(one.name)).map(one => one.name).sort()

  return names.length ? `.agent/features/${names[names.length - 1]}` : null
}

// Open tasks carry what they are and why they are stuck; done and abandoned ones stay one-liners to keep the prompt small.
async function phaseMaterial($: Engine, phase: Phase, snap: Snapshot): Promise<string> {
  if (phase.id !== 'build' && phase.id !== 'close') return ''
  const lines = await Promise.all(
    snap.tasks.map(async task => {
      const line = `${task.id} [${task.status}] ${task.slug}: ${task.title}`
      if (task.status === 'done' || task.status === 'abandoned') return line
      const raw = await textOf($, `${snap.folder}/tasks/${task.id}-${task.slug}.json`)
      try {
        const { description, why_stuck } = JSON.parse(raw ?? '{}') as { description?: unknown; why_stuck?: unknown }
        const what = Array.isArray(description) ? description.join(' ') : ''

        return `${line}\n  what: ${what || '(no description)'}${why_stuck ? `\n  stuck because: ${String(why_stuck)}` : ''}`
      } catch {
        return line
      }
    }),
  )

  return `Tasks of this feature:\n${lines.join('\n')}`
}

async function summarize($: Engine, phase: Phase) {
  const snap = await read($, snapshot)
  if (!snap || (await read($, summaries))[phase.id]?.isLoading) return
  const at = new Date().toTimeString().slice(0, 5)
  await update($, summaries, all => ({ ...all, [phase.id]: { isLoading: true, isError: false, text: '', at } }))
  await update($, open, all => ({ ...all, [phase.id]: true }))
  const doc = phase.doc ? ((await textOf($, `${snap.folder}/${phase.doc}`)) ?? '') : ''
  const material = `${doc}\n${await phaseMaterial($, phase, snap)}`.slice(0, MAX_DOC_CHARS)
  const result = await $.model.complete({
    model: 'haiku',
    system: SUMMARY_SYSTEM,
    prompt: `Phase: ${phase.title} (${phase.status})\n\n${material}`,
    maxTokens: 900,
    timeoutMs: 60_000,
  })
  const summary = result.isAnswered
    ? { isLoading: false, isError: false, text: result.text.trim(), at }
    : { isLoading: false, isError: true, text: `Summary failed (${result.reason}).`, at }
  await update($, summaries, all => ({ ...all, [phase.id]: summary }))
}

function stageMeta(phase: Phase, tasks: Task[]): string {
  if (phase.id === 'build' && tasks.length) {
    const counted = tasks.filter(task => task.status !== 'abandoned')

    return `${counted.filter(task => task.status === 'done').length}/${counted.length} tasks`
  }

  return { done: 'done', current: 'in progress', pending: 'not started', skipped: 'skipped' }[phase.status]
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'fdd-progress',
      description: 'Show the FDD progress pane; optional arg: a feature folder path',
    })
    const dir = (await read($, folder)) ?? (await newestFeature($))
    if (dir) await setFolder($, dir)
    $.clock.every(POLL_MS, () => void refresh($))

    return next(e)
  })

  on('command.run', { command: 'fdd-progress' }, async ($, e) => {
    const dir = e.args.trim() || (await read($, folder)) || (await newestFeature($))
    if (!dir) return { text: 'No .agent/features/0NNN-* folder found. Pass one: /fdd-progress <path>' }
    if (e.args.trim()) await update($, isPinned, () => true)
    await setFolder($, dir.replace(/\/$/, ''))
    await openPane($)

    return { text: `Tracking ${dir}` }
  })

  on('tool.call', async ($, e, next) => {
    const found = featureFolderIn(JSON.stringify(e))
    const dir = found && (await resolveFeature($, found))
    if (dir && !(await read($, isPinned))) await setFolder($, dir)
    else if (dir) await update($, known, list => (list.includes(dir) ? list : [...list, dir]))

    return next(e)
  })

  // Closes by the person (the pane's own close mark) land here too, so the band's label stays true.
  on('ui.close', async ($, e, next) => {
    const closed = await next(e)
    if (e.id === PANE) await update($, paneOpen, () => false)

    return closed
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    const snap = await read($, snapshot)
    if (!snap || e.props.hasSurvey) return next(e)
    const { Box, Text, Button } = $.ui.resolve(e)
    const isOpen = await read($, paneOpen)
    const current = snap.phases.find(phase => phase.status === 'current')
    const done = snap.phases.filter(phase => phase.status === 'done' || phase.status === 'skipped').length

    return (
      <Box flexDirection="row" gap="sm" alignItems="center">
        <Text color={current ? TONE.current : TONE.done}>{current ? ICON.current : ICON.done}</Text>
        <Text dimColor wrap="truncate-end">
          FDD{(await read($, isPinned)) ? ' (pinned)' : ''} · {current ? `${current.title} · ${stageMeta(current, snap.tasks)}` : 'feature complete'} · {done}/{snap.phases.length} stages
        </Text>
        <Button key="fdd-progress-toggle" plain dimColor={isOpen} onPress={() => void togglePane($)}>
          {isOpen ? 'Hide progress' : 'Show progress'}
        </Button>
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button, Markdown, Progress, Select } = $.ui.resolve(e)
    draw = { startedAt: Date.now(), stage: 'snapshot', options: 0 }
    const snap = await read($, snapshot)
    if (!snap) {
      return (
        <Box flexDirection="column" gap="sm">
          <Text size="heading" weight="semibold">No feature tracked yet</Text>
          <Text dimColor size="footnote">Run /fddd:to-feature, or point the pane at a folder with /fdd-progress &lt;path&gt;.</Text>
        </Box>
      )
    }
    const isOpen = await read($, open)
    const notes = await read($, summaries)
    const bucketOpen = await read($, buckets)
    const done = snap.phases.filter(phase => phase.status === 'done' || phase.status === 'skipped').length
    const isAllOpen = snap.phases.every(phase => isOpen[phase.id] ?? phase.status === 'current')
    const setAll = (value: boolean) => () =>
      void update($, open, () => Object.fromEntries(snap.phases.map(phase => [phase.id, value])))
    const name = nameOf(snap.folder)
    const pinned = await read($, isPinned)
    draw.stage = 'feature picker'
    const choices = await featureChoices($)
    draw.options = choices.length
    draw.stage = 'layout'
    const roots = new Set(choices.map(rootOf))
    const labelOf = (dir: string) =>
      roots.size > 1 ? `${nameOf(dir)} · ${nameOf(rootOf(dir).replace(/\/$/, '')) || 'this checkout'}` : nameOf(dir)

    return (
      <Box flexDirection="column" gap="sm">
        <Box flexDirection="column">
          <Box flexDirection="row" justifyContent="space-between" alignItems="center">
            <Text size="title" weight="semibold" wrap="truncate-end">{name}</Text>
            <Button key="toggle-all" plain dimColor onPress={setAll(!isAllOpen)}>
              {isAllOpen ? 'Collapse all' : 'Expand all'}
            </Button>
          </Box>
          <Text dimColor size="caption" wrap="truncate-start">{snap.folder}</Text>
        </Box>
        <Select
          key="feature-picker"
          label="Tracking"
          value={pinned ? snap.folder : FOLLOW}
          options={[
            { value: FOLLOW, label: `Follow the active run${pinned ? '' : ` (${name})`}` },
            ...choices.map(dir => ({ value: dir, label: labelOf(dir) })),
          ]}
          onSelect={value => void pickFeature($, value)}
        />
        <Progress label="Stages" value={done} max={snap.phases.length} valueText={`${done} of ${snap.phases.length} stages`} color="claude" />

        <Box flexDirection="column">
          {snap.phases.map((phase, index) => {
            const expanded = isOpen[phase.id] ?? phase.status === 'current'
            const note = notes[phase.id]
            const isQuiet = phase.status === 'pending' || phase.status === 'skipped'
            const action = note?.isLoading ? 'Summarizing…' : note?.isError ? 'Retry' : note ? 'Regenerate' : 'Summary'
            const isCurrent = phase.status === 'current'
            const toggle = () => void update($, open, all => ({ ...all, [phase.id]: !expanded }))
            const tasks = phase.id === 'build' ? snap.tasks.filter(task => task.status !== 'abandoned') : []
            const doneTasks = tasks.filter(task => task.status === 'done').length

            return (
              <Box key={`stage-${phase.id}`} flexDirection="column" paddingX={1}>
                <Box flexDirection="row" justifyContent="space-between" alignItems="center">
                  <Button key={`toggle-${phase.id}`} plain hotkey={String(index + 1)} onPress={toggle}>
                    <Text dimColor size="heading">{expanded ? '▾' : '▸'} </Text>
                    <Text color={TONE[phase.status]} size="heading">{ICON[phase.status]} </Text>
                    <Text size="heading" weight={isCurrent ? 'bold' : isQuiet ? 'regular' : 'semibold'} dimColor={isQuiet}>
                      {phase.title}{'  '}
                    </Text>
                    <Text dimColor size="footnote">{stageMeta(phase, snap.tasks)}</Text>
                  </Button>
                  {(!isQuiet || tasks.length > 0) && (
                    <Button key={`summary-${phase.id}`} variant="secondary" onPress={() => void summarize($, phase)}>
                      {action}
                    </Button>
                  )}
                </Box>

                {expanded && (
                  <Box flexDirection="column" paddingLeft={3} paddingTop={0} gap="xs">
                    {note?.isLoading && <Text dimColor italic size="footnote">Haiku is reading {phase.doc ?? 'the tasks'}…</Text>}
                    {note && !note.isLoading && (
                      <Box flexDirection="column" borderStyle="round" borderColor={note.isError ? 'error' : 'subtle'} paddingX={1}>
                        <Text dimColor size="caption" weight="medium">HAIKU SUMMARY · {note.at}</Text>
                        {note.isError ? <Text color="error" size="footnote">{note.text}</Text> : <Markdown text={note.text} />}
                        {!note.isError && (
                          <Button key={`copy-${phase.id}`} plain dimColor onPress={press => void $.ui.copy({ text: note.text, surface: press.surface })}>
                            Copy
                          </Button>
                        )}
                      </Box>
                    )}

                    {tasks.length > 0 && (
                      <Progress label="Tasks" value={doneTasks} max={tasks.length} valueText={`${doneTasks}/${tasks.length} done`} color="success" />
                    )}
                    {BUCKETS.map(bucket => {
                      const inBucket = tasks.filter(task => bucketOf(task.status) === bucket.name)
                      if (inBucket.length === 0) return null
                      const key = `${phase.id}:${bucket.name}`
                      const isBucketOpen = bucketOpen[key] ?? bucket.isOpen

                      return (
                        <Box key={`bucket-${bucket.name}`} flexDirection="column">
                          <Button key={`bucket-toggle-${bucket.name}`} plain onPress={() => void update($, buckets, all => ({ ...all, [key]: !isBucketOpen }))}>
                            <Text dimColor size="footnote">{isBucketOpen ? '▾' : '▸'} </Text>
                            <Text color={bucket.tone} size="footnote" weight="semibold">{bucket.name.toUpperCase()} </Text>
                            <Text dimColor size="footnote" tabular>{inBucket.length}</Text>
                          </Button>
                          {isBucketOpen && inBucket.map(task => (
                            <Box key={`task-${task.id}`} flexDirection="row" gap="sm" paddingLeft={2}>
                              <Text dimColor mono size="footnote">{task.id}</Text>
                              <Text dimColor={bucket.name === 'Done'} wrap="truncate-end">{task.title}</Text>
                              {task.status === 'review' && <Text color="warning" size="caption">needs review</Text>}
                            </Box>
                          ))}
                        </Box>
                      )
                    })}
                    {!note && tasks.length === 0 && (
                      <Text dimColor size="footnote">
                        {phase.status === 'pending' ? 'Starts after the stages above.' : phase.doc ? `${phase.doc} · press Summary for a recap` : stageMeta(phase, snap.tasks)}
                      </Text>
                    )}
                  </Box>
                )}
              </Box>
            )
          })}
        </Box>
      </Box>
    )
  }).catch(($, e, next) => {
    // A render that throws or overruns its budget draws why, instead of leaving the pane blank.
    const failure = `fdd-progress pane failed: ${next.error.kind}${next.error.message ? ` (${next.error.message})` : ''} at "${draw.stage}" after ${Date.now() - draw.startedAt} ms, ${draw.options} picker options`
    const { Box, Text } = $.ui.resolve(e)

    return (
      <Box flexDirection="column" gap="sm">
        <Text color="error" weight="semibold">Pane render failed</Text>
        <Text size="footnote">{failure}</Text>
      </Box>
    )
  })
}
