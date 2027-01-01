"""Venue fields must hold a place, not the paragraph after 会場： (#773).

News articles put several fields on one line ("会場：X 主催：Y 時間：Z").
The old extractor read to the line end, and google_news_rss rows stored up to
3,345 chars of programme text as location_name. The windows below are taken
from production raw_description (2026-11-29).
"""

import pytest

from annotator import (
    MAX_VENUE_FIELD_CHARS,
    MAX_VENUE_FIELD_CHARS_EN,
    _build_sub_localized_location,
    _cap_venue_field,
    _extract_venue_from_raw,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # next "label：" ends the venue
        (
            "場所：中央大学＜多摩キャンパス＞3号館3551教室（東京都八王子市東中野742-1） "
            "登壇者：筒井武文（映画監督・東京藝術大学名誉教授） ※上映後、休憩をはさみ",
            "中央大学＜多摩キャンパス＞3号館3551教室",
        ),
        (
            "開催場所： 阪急うめだ本店 入場料： 無料（飲食・物販代別途） 公式サイト",
            "阪急うめだ本店",
        ),
        # a parenthesised label after a full-width space also ends it
        (
            "会場： アクアイグニス仙台　（住所：宮城県仙台市若林区藤塚字松の西33-3） 主催・共催： 普濟",
            "アクアイグニス仙台",
        ),
        # a quoted title after a space ends it; the full-width space inside the name stays
        (
            "7:05｜会場：台湾デザイン研究院　創意劇場 「Design Beyond Boundaries」 基調講演１「…」 "
            "11月25日（水）10:30〜11:50",
            "台湾デザイン研究院　創意劇場",
        ),
        # a postcode ends it
        (
            "会場： お東さん広場（東本願寺前市民緑地） 〒600-8176 京都府京都市下京区烏丸通七条上る 入場料： 無料",
            "お東さん広場",
        ),
        # a URL ends it
        (
            "会場：　明治学院大学白金キャンパス パレットゾーン白金2階 アートホール "
            "www.meijigakuin.ac.jp/campus/shirokane/ ＊学内マップの9番 主催：",
            "明治学院大学白金キャンパス パレットゾーン白金2階 アートホール",
        ),
        # trailing separators are trimmed
        (
            "会場： 台北南港展覽館1館 - 当社の役割： 本展示会では初となる「日本館」",
            "台北南港展覽館1館",
        ),
    ],
)
def test_venue_stops_at_the_next_field(text, expected):
    assert _extract_venue_from_raw(text)["location_name"] == expected


def test_venue_list_too_long_to_be_one_place_is_dropped():
    text = (
        "会場：台湾駐日本代表処 台湾文化センター／北海道大学 学術交流会館小講堂／大阪大学 大阪大学会館講堂／"
        "ユーロライブ／京都大学 HORIBA シンポジウムホール／中央大学＜多摩キャンパス＞3号館3551教室／"
        "慶應義塾大学 三田・北館ホール／日本映画大学 大教室／シネ・ヌーヴォ 主催：台湾駐日本代表処"
    )
    assert "location_name" not in _extract_venue_from_raw(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("演予定）\n会場：タワーレコード渋谷店 B1F CUTUP STUDIO（東京都渋谷区神南1丁目22-14）\n出演：李竺芯",
         "タワーレコード渋谷店 B1F CUTUP STUDIO"),
        ("時10分\n会場：関西大学千里山キャンパス 経商研究棟6階 大会議室、およびGoogle Meet\n参加をご希望の方は",
         "関西大学千里山キャンパス 経商研究棟6階 大会議室"),
        ("場\nメイン会場：ONE FUKUOKA BLDG. 6階 Presentation Room 1\n福岡県福岡市中央区天神1丁目11-1",
         "ONE FUKUOKA BLDG. 6階 Presentation Room 1"),
        ("-6-1\n場所：ホテルメトロポリタン 宴会場3F　富士\n交通手段：池袋駅", "ホテルメトロポリタン 宴会場3F　富士"),
        ("0:00\n会場： HOTEL ANTEROOM SEOUL / GALLERY9.5 SEOUL\n住所： 153 Dosan-daero",
         "HOTEL ANTEROOM SEOUL / GALLERY9.5 SEOUL"),
    ],
)
def test_one_venue_per_line_is_unchanged(text, expected):
    assert _extract_venue_from_raw(text)["location_name"] == expected


def test_address_on_the_next_line_still_found_and_trimmed():
    text = "会場：誠品生活日本橋\n東京都中央区室町3-2-1 COREDO室町テラス2F 営業時間：10:00"
    assert _extract_venue_from_raw(text) == {
        "location_name": "誠品生活日本橋",
        "location_address": "東京都中央区室町3-2-1 COREDO室町テラス2F",
    }


def test_cap_keeps_short_values_and_drops_paragraphs():
    assert _cap_venue_field("Zepp Haneda") == "Zepp Haneda"
    assert _cap_venue_field("x" * MAX_VENUE_FIELD_CHARS) == "x" * MAX_VENUE_FIELD_CHARS
    assert _cap_venue_field("x" * (MAX_VENUE_FIELD_CHARS + 1)) is None
    assert _cap_venue_field(None) is None


def test_sub_event_overlong_location_falls_back_to_parent():
    parent = {"location_name_en": "Taiwan Cultural Center"}
    sub = {"location_name": "A", "location_name_en": "Programme text " * 20}
    result = _build_sub_localized_location(sub, parent_location_name="A", localized_location_data=parent)
    assert result["location_name_en"] == "Taiwan Cultural Center"


def test_sub_event_keeps_a_long_but_real_english_address():
    address = (
        "1-1-43 Abenosuji, Abeno Ward, Osaka City, Osaka, "
        "7th Floor Wing Building, Abeno Harukas Kintetsu Main Store"
    )
    assert MAX_VENUE_FIELD_CHARS < len(address) <= MAX_VENUE_FIELD_CHARS_EN
    sub = {"location_name": "B", "location_address_en": address}
    result = _build_sub_localized_location(sub, parent_location_name="A", localized_location_data={})
    assert result["location_address_en"] == address
