export type RepoSummary = {
  name: string;
  overview: string;
  pendingTasks: number;
};

export function createSummary(name: string, pendingTasks: string[]): RepoSummary {
  return {
    name,
    overview: `Repository ${name} has ${pendingTasks.length} pending tasks.`,
    pendingTasks: pendingTasks.length,
  };
}

