"""Existing rows with an empty organizer get the scraped value.

Reference: Peatix 5ed521ee (reviewed, organizer NULL) and six annotated Peatix
rows stayed NULL after the extractor was fixed, because upsert_events skips
every existing row that is not force-rescraped.
"""
from database import _fill_empty_organizers, _select_organizer_fills
from sources.base import Event


def _ev(sid, organizer):
    return Event(source_name="peatix", source_id=sid, source_url="https://peatix.com/event/1",
                 original_language="ja", organizer=organizer)


IDS = {("peatix", "a"): "id-a", ("peatix", "b"): "id-b", ("peatix", "c"): "id-c"}


def test_fills_only_empty_db_organizer_with_scraped_value():
    events = [_ev("a", "誠品生活日本橋"), _ev("b", "BUG"), _ev("c", "")]
    fills = _select_organizer_fills(events, IDS, {("peatix", "a"), ("peatix", "c")}, set(), set())
    assert fills == {"id-a": "誠品生活日本橋"}


def test_skips_locked_skipped_and_new_rows():
    events = [_ev("a", "X"), _ev("b", "Y"), _ev("new", "Z")]
    null_keys = {("peatix", "a"), ("peatix", "b"), ("peatix", "new")}
    fills = _select_organizer_fills(events, IDS, null_keys, {("peatix", "b")}, {"id-a"})
    assert fills == {}


class _Query:
    def __init__(self, client, table):
        self.c, self.table, self.payload, self.filters = client, table, None, []

    def select(self, *_):
        return self

    def update(self, payload):
        self.payload = payload
        return self

    def eq(self, col, val):
        self.filters.append((col, val))
        return self

    def in_(self, *_):
        return self

    def or_(self, *_):
        return self

    def execute(self):
        if self.table == "field_corrections":
            return type("R", (), {"data": [{"event_id": e} for e in self.c.locked]})()
        self.c.updates.append((dict(self.filters)["id"], self.payload))
        return type("R", (), {"data": [{"id": dict(self.filters)["id"]}]})()


class _Client:
    def __init__(self, locked=()):
        self.locked, self.updates = set(locked), []

    def table(self, name):
        return _Query(self, name)


def test_fill_writes_and_keeps_reviewed_status():
    client = _Client(locked={"id-c"})
    events = [_ev("a", "誠品生活日本橋"), _ev("b", "BUG"), _ev("c", "Z")]
    null_keys = set(IDS)
    n = _fill_empty_organizers(client, events, IDS, null_keys, set(), {("peatix", "a")})
    assert n == 2
    assert dict(client.updates) == {
        "id-a": {"organizer": "誠品生活日本橋"},  # reviewed: status untouched
        "id-b": {"organizer": "BUG", "annotation_status": "pending"},
    }
