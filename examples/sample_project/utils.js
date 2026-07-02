export function normalizeRepositoryName(name) {
  return name.trim().toLowerCase().replace(/\s+/g, "-");
}

export function collectPendingTasks(tasks) {
  return tasks.filter((task) => !task.startsWith("[x]"));
}

