import { expect, test } from 'claude-code/testing'

import { bucketOf, featureFolderIn, frontmatter, phasesOf, parseTask } from './feature'

const task = (id: string, slug: string, status: string) =>
  parseTask(JSON.stringify({ id, slug, title: slug, status }))!

test('finds the feature folder in a tool call, absolute or relative', async () => {
  expect(featureFolderIn('{"file_path":"/w/x-0024/.agent/features/0024-reseller-page/PRD.md"}'))
    .toBe('/w/x-0024/.agent/features/0024-reseller-page')
  expect(featureFolderIn('cat .agent/features/0003-plugin/tasks/01.json')).toBe('.agent/features/0003-plugin')
  expect(featureFolderIn('ls .agent/features/')).toBe(null)
})

test('reads frontmatter fields', async () => {
  expect(frontmatter('---\nstatus: approved\ndesign: "none"\n---\n# x')).toEqual({ status: 'approved', design: 'none' })
  expect(frontmatter('# no frontmatter')).toEqual({})
  expect(frontmatter('---\nstatus: approved           # draft → approved\n---')).toEqual({ status: 'approved' })
})

test('phase states follow the to-feature done signals', async () => {
  const draft = phasesOf({ prd: '---\nstatus: draft\n---' }, [])
  expect(draft.map(p => p.status)).toEqual(['current', 'pending', 'pending', 'pending', 'pending', 'pending'])

  const tasks = [task('01', 'a', 'done'), task('02', 'b', 'in_progress'), task('03', 'update-root-docs', 'todo')]
  const building = phasesOf(
    { prd: '---\nstatus: approved\ndesign: none\n---', engineering: '---\nstatus: approved\n---' },
    tasks,
  )
  expect(building.map(p => p.status)).toEqual(['done', 'skipped', 'done', 'current', 'pending', 'pending'])
})

test('a PRD without design: and no Design.md skips design once engineering is approved', async () => {
  const phases = phasesOf(
    { prd: '---\nstatus: approved\n---', engineering: '---\nstatus: approved\n---' },
    [task('01', 'a', 'done'), task('02', 'update-root-docs', 'done')],
  )
  expect(phases.map(p => p.status)).toEqual(['done', 'skipped', 'done', 'done', 'skipped', 'done'])
})

test('review and blocked tasks land in Blocked', async () => {
  expect(bucketOf('review')).toBe('Blocked')
  expect(bucketOf('blocked')).toBe('Blocked')
  expect(bucketOf('abandoned')).toBe(null)
  expect(parseTask('not json')).toBe(null)
})
