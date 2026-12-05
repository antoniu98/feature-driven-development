import type { Phase, PhaseId, PhaseStatus, Task, TaskStatus } from '../types'

export const FEATURE_PATH = /^((?:.*\/)?\.agent\/features\/\d{4}-[^/\s'"]+)/

export function featureFolderIn(text: string): string | null {
  for (const word of text.split(/[\s'"=]+/)) {
    const match = FEATURE_PATH.exec(word)
    if (match?.[1]) return match[1]
  }

  return null
}

export function frontmatter(text: string | undefined): Record<string, string> {
  const body = text && /^---\r?\n([\s\S]*?)\r?\n---/.exec(text)?.[1]
  if (!body) return {}
  const fields: Record<string, string> = {}
  for (const line of body.split(/\r?\n/)) {
    const field = /^([\w-]+):\s*(.*?)\s*$/.exec(line)
    if (field?.[1] && field[2] !== undefined) fields[field[1]] = field[2].replace(/\s+#.*$/, '').replace(/^["']|["']$/g, '')
  }

  return fields
}

const STATUSES: TaskStatus[] = ['todo', 'in_progress', 'blocked', 'review', 'done', 'abandoned']

export function parseTask(json: string): Task | null {
  try {
    const raw = JSON.parse(json) as Record<string, unknown>
    const status = STATUSES.includes(raw.status as TaskStatus) ? (raw.status as TaskStatus) : 'todo'

    return { id: String(raw.id ?? ''), slug: String(raw.slug ?? ''), title: String(raw.title ?? ''), status }
  } catch {
    return null
  }
}

export type Docs = { prd?: string; design?: string; engineering?: string; validation?: string }

const isRootDocs = (task: Task) => task.slug.endsWith('update-root-docs')

// Done signals per phase, as skills/to-feature/SKILL.md's phase table defines them.
export function phasesOf(docs: Docs, tasks: Task[]): Phase[] {
  const prd = frontmatter(docs.prd)
  const build = tasks.filter(task => !isRootDocs(task) && task.status !== 'abandoned')
  const rootDocs = tasks.find(isRootDocs)
  const engineeringDone = frontmatter(docs.engineering).status === 'approved' && tasks.length > 0
  // A PRD older than the `design:` field has no Design.md once engineering passed its gate.
  const designSkipped = prd.design === 'none' || (docs.design === undefined && engineeringDone)
  const done: Record<PhaseId, boolean | 'skipped'> = {
    product: prd.status === 'approved',
    design: designSkipped ? 'skipped' : frontmatter(docs.design).status === 'approved',
    engineering: engineeringDone,
    build: build.length > 0 && build.every(task => task.status === 'done' || task.status === 'review'),
    // No Validation.md on a closed feature: validation was off (`validation.run: never`) or predates it.
    validate: docs.validation === undefined && rootDocs?.status === 'done'
      ? 'skipped'
      : frontmatter(docs.validation).status === 'pass',
    close: rootDocs?.status === 'done',
  }
  const list: Omit<Phase, 'status'>[] = [
    { id: 'product', title: 'Product (PRD)', doc: 'PRD.md' },
    { id: 'design', title: 'Design', doc: 'Design.md' },
    { id: 'engineering', title: 'Engineering', doc: 'Engineering.md' },
    { id: 'build', title: 'Build' },
    { id: 'validate', title: 'Validate', doc: 'Validation.md' },
    { id: 'close', title: 'Close (root docs)' },
  ]
  let hasCurrent = false

  return list.map(phase => {
    let status: PhaseStatus
    if (done[phase.id] === 'skipped') status = 'skipped'
    else if (done[phase.id]) status = 'done'
    else if (!hasCurrent) {
      status = 'current'
      hasCurrent = true
    } else status = 'pending'

    return { ...phase, status }
  })
}

export type Bucket = 'In progress' | 'Blocked' | 'To do' | 'Done'

// `review` is a task stuck after 3 approaches (SPEC), so it counts as blocked.
export function bucketOf(status: TaskStatus): Bucket | null {
  if (status === 'in_progress') return 'In progress'
  if (status === 'blocked' || status === 'review') return 'Blocked'
  if (status === 'todo') return 'To do'
  if (status === 'done') return 'Done'

  return null
}
