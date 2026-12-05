export type PhaseId = 'product' | 'design' | 'engineering' | 'build' | 'validate' | 'close'
export type PhaseStatus = 'done' | 'current' | 'pending' | 'skipped'
export type TaskStatus = 'todo' | 'in_progress' | 'blocked' | 'review' | 'done' | 'abandoned'
export type Task = { id: string; slug: string; title: string; status: TaskStatus }
export type Phase = { id: PhaseId; title: string; status: PhaseStatus; doc?: string }
export type Snapshot = { folder: string; phases: Phase[]; tasks: Task[] }
export type Summary = { isLoading: boolean; isError: boolean; text: string; at: string }

declare module 'claude-code' {
  interface PluginState {
    'fdd-progress': {
      folder: Shaped<string | null>
      snapshot: Shaped<Snapshot | null>
      open: Shaped<Partial<Record<PhaseId, boolean>>>
      summaries: Shaped<Partial<Record<PhaseId, Summary>>>
      buckets: Shaped<Record<string, boolean>>
      paneOpen: Shaped<boolean>
      isPinned: Shaped<boolean>
      known: Shaped<string[]>
    }
  }
}
