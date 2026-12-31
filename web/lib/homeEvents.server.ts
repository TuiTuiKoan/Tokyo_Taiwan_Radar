import { createClient } from "@supabase/supabase-js";
import { unstable_cache } from "next/cache";
import type { Announcement, Event } from "@/lib/types";
import { mergeEventLists, needsArchive, readAllPages } from "@/lib/homeEvents";

/**
 * Cached homepage reads.
 *
 * The homepage reads `searchParams`, which makes the route dynamic: a route
 * level `export const revalidate` has no effect there, and every visit used to
 * download the event list from Supabase again. That exhausted the monthly
 * egress quota (#799). The data itself is cached here instead, shared by all
 * locales and filter URLs.
 *
 * Each cached function THROWS on a Supabase error. A thrown error is never
 * stored, and while an older entry exists Next.js keeps serving it. Returning
 * an empty list instead would cache an empty homepage.
 */
const REVALIDATE_SECONDS = 3600;

const LIST_FIELDS =
  "id, source_name, name_ja, name_zh, name_en, organizer, location_name, location_address, location_prefectures, category, start_date, end_date, is_paid, image_url, parent_event_id, work_id, created_at, event_form";

/** Newest rows loaded for the "all" / "past" modes; one PostgREST page. */
const ARCHIVE_LIMIT = 1000;

type ParentName = Pick<Event, "id" | "name_ja" | "name_zh" | "name_en">;

interface EventList {
  events: Event[];
  parents: ParentName[];
}

function anonClient() {
  return createClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!,
  );
}

async function withParents(events: Event[]): Promise<EventList> {
  const parentIds = [
    ...new Set(events.map((e) => e.parent_event_id).filter(Boolean)),
  ] as string[];
  if (parentIds.length === 0) return { events, parents: [] };
  const { data, error } = await anonClient()
    .from("events")
    .select("id, name_ja, name_zh, name_en")
    .in("id", parentIds);
  if (error) throw new Error(`homepage parents: ${error.message}`);
  return { events, parents: (data ?? []) as ParentName[] };
}

const getActiveList = unstable_cache(
  async (): Promise<EventList> => {
    // Same rule as filterEvents(): no end date, or ending today (UTC) or later.
    const today = new Date().toISOString().slice(0, 10);
    const events = await readAllPages<Event>(async (from, to) => {
      const { data, error } = await anonClient()
        .from("events")
        .select(LIST_FIELDS)
        .eq("is_active", true)
        .in("annotation_status", ["annotated", "reviewed"])
        .or(`end_date.is.null,end_date.gte.${today}`)
        .order("created_at", { ascending: false })
        .order("id", { ascending: true })
        .range(from, to);
      if (error) throw new Error(`homepage active events: ${error.message}`);
      return (data ?? []) as unknown as Event[];
    });
    return withParents(events);
  },
  ["home-active-events-v1"],
  { revalidate: REVALIDATE_SECONDS, tags: ["home-events"] },
);

const getArchiveList = unstable_cache(
  async (): Promise<EventList> => {
    const { data, error } = await anonClient()
      .from("events")
      .select(LIST_FIELDS)
      .eq("is_active", true)
      .in("annotation_status", ["annotated", "reviewed"])
      .order("created_at", { ascending: false })
      .limit(ARCHIVE_LIMIT);
    if (error) throw new Error(`homepage archive events: ${error.message}`);
    return withParents((data ?? []) as unknown as Event[]);
  },
  ["home-archive-events-v1"],
  { revalidate: REVALIDATE_SECONDS, tags: ["home-events"] },
);

const getAnnouncements = unstable_cache(
  async (): Promise<Announcement[]> => {
    const { data, error } = await anonClient()
      .from("announcements")
      .select("*")
      .not("published_at", "is", null)
      .lte("published_at", new Date().toISOString())
      .order("published_at", { ascending: false })
      .limit(6);
    if (error) throw new Error(`homepage announcements: ${error.message}`);
    return (data ?? []) as Announcement[];
  },
  ["home-announcements-v1"],
  { revalidate: REVALIDATE_SECONDS, tags: ["home-announcements"] },
);

async function orFallback<T>(read: () => Promise<T>, fallback: T): Promise<T> {
  try {
    return await read();
  } catch (error) {
    console.error("Error loading homepage data:", error);
    return fallback;
  }
}

export async function getHomeData(timeMode: string | undefined) {
  const empty: EventList = { events: [], parents: [] };
  const [active, archive, announcements] = await Promise.all([
    orFallback(getActiveList, empty),
    needsArchive(timeMode) ? orFallback(getArchiveList, empty) : empty,
    orFallback(getAnnouncements, []),
  ]);

  const parentMap: Record<string, Event> = {};
  for (const parent of [...archive.parents, ...active.parents]) {
    parentMap[parent.id] = parent as Event;
  }

  return {
    events: mergeEventLists(active.events, archive.events),
    parentMap,
    announcements,
  };
}
