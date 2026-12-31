import assert from "node:assert/strict";
import { test } from "node:test";
import { mergeEventLists, needsArchive, readAllPages } from "../lib/homeEvents";
import type { Event } from "../lib/types";

const event = (id: string, created_at: string) => ({ id, created_at }) as Event;

test("only the all and past modes load ended events", () => {
  assert.equal(needsArchive(undefined), false);
  assert.equal(needsArchive("active"), false);
  assert.equal(needsArchive("all"), true);
  assert.equal(needsArchive("past"), true);
});

test("merging removes duplicates and keeps newest first", () => {
  const merged = mergeEventLists(
    [event("new", "2026-12-03"), event("old", "2026-01-01")],
    [event("new", "2026-12-03"), event("ended", "2026-06-01")],
  );
  assert.deepEqual(merged.map((e) => e.id), ["new", "ended", "old"]);
});

test("reads past the 1,000-row page cap", async () => {
  const rows = Array.from({ length: 2100 }, (_, i) => i);
  const calls: number[] = [];
  const result = await readAllPages(async (from, to) => {
    calls.push(from);
    return rows.slice(from, to + 1);
  });
  assert.equal(result.length, 2100);
  assert.deepEqual(calls, [0, 1000, 2000]);
});

test("a failed page rejects instead of returning a partial list", async () => {
  await assert.rejects(
    readAllPages(async () => {
      throw new Error("402");
    }),
  );
});
