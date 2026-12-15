"""Planning logic of the #773 Phase 2 venue-field cleanup."""

import _oneoff_cleanup_overlong_venue_fields as cleanup

LONG = "台北南港展覽館1館 当社の役割： " + "日本館のプロデュース・管理運営 " * 10
RAW = "開催日時: 2026年10月1日\n\n会場： 台北南港展覽館1館 当社の役割： 本展示会では初となる「日本館」"


def test_overlong_name_is_re_extracted_from_raw():
    row = {"location_name": LONG, "location_address": "台北市", "event_form": ["exhibition"]}
    assert cleanup.plan_event(row, RAW, set()) == ({"location_name": "台北南港展覽館1館"}, [])


def test_short_fields_are_left_alone():
    row = {"location_name": "Zepp Haneda", "location_address": "東京都大田区羽田空港1-1-4"}
    assert cleanup.plan_event(row, RAW, set()) == ({}, [])


def test_nothing_short_to_extract_gives_null():
    row = {"location_name": LONG}
    assert cleanup.plan_event(row, "本文に会場の記載なし", set()) == ({"location_name": None}, [])


def test_localized_overlong_fields_become_null():
    row = {"location_name": "A館", "location_name_zh": "x" * 150, "location_address_en": "y" * 250}
    assert cleanup.plan_event(row, RAW, set()) == (
        {"location_name_zh": None, "location_address_en": None}, []
    )


def test_long_but_real_english_address_is_kept():
    row = {
        "location_name": "あべのハルカス近鉄本店",
        "location_address_en": "1-1-43 Abenosuji, Abeno Ward, Osaka City, Osaka, "
        "7th Floor Wing Building, Abeno Harukas Kintetsu Main Store",
    }
    assert cleanup.plan_event(row, RAW, set()) == ({}, [])


def test_locked_fields_are_skipped_and_reported():
    row = {"location_name": LONG, "location_name_en": "e" * 250}
    changes, skipped = cleanup.plan_event(row, RAW, {"location_name"})
    assert changes == {"location_name_en": None}
    assert skipped == ["location_name"]


def test_pure_publication_venue_name_becomes_null_even_if_raw_has_a_venue():
    row = {"location_name": LONG, "event_form": ["publication"]}
    assert cleanup.plan_event(row, RAW, set()) == ({"location_name": None}, [])
