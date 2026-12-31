import type { Event } from "@/lib/types";

/**
 * Which events the homepage payload must contain for a given time mode.
 *
 * "active" (the default) only needs events that have not ended. "all" and
 * "past" also need ended events, so they load the archive as well.
 */
export function needsArchive(timeMode: string | undefined): boolean {
  return timeMode === "all" || timeMode === "past";
}

/** Union by id, newest first (same order the list query uses). */
export function mergeEventLists(active: Event[], archive: Event[]): Event[] {
  const byId = new Map<string, Event>();
  for (const event of [...active, ...archive]) {
    if (!byId.has(event.id)) byId.set(event.id, event);
  }
  return [...byId.values()].sort((a, b) =>
    (b.created_at ?? "").localeCompare(a.created_at ?? ""),
  );
}

/**
 * Read every page of a query. PostgREST silently cuts a response at 1,000
 * rows, so an unpaged read drops the oldest rows without an error.
 */
export async function readAllPages<T>(
  readPage: (from: number, to: number) => Promise<T[]>,
  pageSize = 1000,
): Promise<T[]> {
  const rows: T[] = [];
  for (let from = 0; ; from += pageSize) {
    const page = await readPage(from, from + pageSize - 1);
    rows.push(...page);
    if (page.length < pageSize) return rows;
  }
}
