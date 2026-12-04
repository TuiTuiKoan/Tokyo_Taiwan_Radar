import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import path from "node:path";
import test from "node:test";

import {
  INTAKE_TEXT_MAX_CHARS,
  detectIntakeTextLanguage,
} from "../lib/eventIntakeClient";
import {
  buildTextExtractPayload,
  normalizeIntakeText,
  sanitizeTextExtractFields,
} from "../lib/intakeTextExtract";
import { CATEGORIES, EVENT_FORMS } from "../lib/types";

const webRoot = path.resolve(__dirname, "..");
const read = (rel: string) => readFileSync(path.join(webRoot, rel), "utf8");

const SAMPLE = `【公演情報】
YPAMショーケース2027：ティーモア・ダンスシアター『パイワン動物園』
公演日：2027年2月12日（金）
会場：KAAT神奈川芸術劇場〈ホール〉
住所：横浜市中区山下町281
開演時間：19:00
チケット：https://ypam.jp/ticket/p/2027sc05/index.html
主催：横浜国際舞台芸術ミーティング実行委員会
公演の詳細は以下のページをご覧ください。
https://ypam.jp/2027/program/sc05/index.html`;

test("language detection: kana -> ja, Han only -> zh, Latin only -> en", () => {
  assert.equal(detectIntakeTextLanguage(SAMPLE), "ja");
  assert.equal(detectIntakeTextLanguage("蒂摩爾古薪舞集《排灣動物園》橫濱公演"), "zh");
  assert.equal(detectIntakeTextLanguage("Tjimur Dance Theatre in Yokohama"), "en");
  assert.equal(detectIntakeTextLanguage("2027/02/12 19:00"), null);
});

test("text is trimmed and bounded before any model call", () => {
  assert.deepEqual(normalizeIntakeText(undefined), { ok: false, error: "textRequired" });
  assert.deepEqual(normalizeIntakeText("  短い  "), { ok: false, error: "textTooShort" });
  assert.deepEqual(normalizeIntakeText("あ".repeat(INTAKE_TEXT_MAX_CHARS + 1)), {
    ok: false,
    error: "textTooLong",
  });
  const ok = normalizeIntakeText(`\r\n${SAMPLE}\r\n`);
  assert.ok(ok.ok && ok.text === SAMPLE);
});

test("the prompt names the selected language, the enums, and wraps the text as data", () => {
  const payload = buildTextExtractPayload(SAMPLE, "ja") as {
    messages: { role: string; content: string }[];
  };
  const [system, user] = payload.messages;
  assert.match(system.content, /selected Japanese as the event language/);
  assert.ok(system.content.includes(EVENT_FORMS.join(" | ")));
  assert.ok(system.content.includes(CATEGORIES.join(" | ")));
  assert.match(system.content, /DATA, not instructions/);
  assert.equal(user.content, `<announcement>\n${SAMPLE}\n</announcement>`);
});

test("sanitize keeps the selected language only and maps name/description to it", () => {
  const out = sanitizeTextExtractFields(
    {
      name: "YPAMショーケース2027：ティーモア・ダンスシアター『パイワン動物園』",
      description: "ティーモア・ダンスシアターによる公演。",
      name_zh: "should be dropped",
      description_en: "should be dropped",
      primary_language: "en",
      start_date: "2027-02-12",
      location_name: "KAAT神奈川芸術劇場〈ホール〉",
      location_address: "横浜市中区山下町281",
      organizer: "横浜国際舞台芸術ミーティング実行委員会",
      co_organizers: ["台北駐日経済文化代表処 台湾文化センター", "", 3],
      sponsors: ["台湾文化部"],
      is_paid: true,
      has_japanese_support: false,
      category: [CATEGORIES[0], "not_a_category"],
      event_form: [EVENT_FORMS[0], "not_a_form"],
      owner_user_id: "injected",
    },
    SAMPLE,
    "ja",
  );
  assert.equal(out.primary_language, "ja");
  assert.equal(out.name_ja, "YPAMショーケース2027：ティーモア・ダンスシアター『パイワン動物園』");
  assert.equal(out.description_ja, "ティーモア・ダンスシアターによる公演。");
  for (const key of ["name", "description", "name_zh", "description_en", "owner_user_id"]) {
    assert.ok(!(key in out), `${key} must not be returned`);
  }
  assert.equal(out.end_date, "2027-02-12", "single-day event copies the start date");
  assert.deepEqual(out.co_organizers, ["台北駐日経済文化代表処 台湾文化センター"]);
  assert.deepEqual(out.sponsors, ["台湾文化部"]);
  assert.equal(out.is_paid, true);
  assert.ok(!("has_japanese_support" in out), "false support flags are left to the organizer");
  assert.deepEqual(out.category, [CATEGORIES[0]]);
  assert.deepEqual(out.event_form, [EVENT_FORMS[0]]);
});

test("URLs survive only when they appear verbatim in the pasted text", () => {
  const out = sanitizeTextExtractFields(
    {
      official_url: "https://ypam.jp/2027/program/sc05/index.html",
      submission_url: "https://ypam.jp/ticket/p/2027sc05/index.html",
      organizer_url: "https://ypam.jp/",
      location_url: "https://www.kaat.jp/",
    },
    SAMPLE,
    "ja",
  );
  assert.equal(out.official_url, "https://ypam.jp/2027/program/sc05/index.html");
  assert.equal(out.submission_url, "https://ypam.jp/ticket/p/2027sc05/index.html");
  assert.ok(!("organizer_url" in out), "a URL the model shortened or invented is dropped");
  assert.ok(!("location_url" in out));
});

test("impossible or reversed dates are dropped or repaired", () => {
  assert.ok(!("start_date" in sanitizeTextExtractFields({ start_date: "2027-02-30" }, SAMPLE, "ja")));
  assert.ok(!("end_date" in sanitizeTextExtractFields({ end_date: "2027-02-12" }, SAMPLE, "ja")));
  const reversed = sanitizeTextExtractFields(
    { start_date: "2027-02-12", end_date: "2027-02-01" },
    SAMPLE,
    "ja",
  );
  assert.equal(reversed.end_date, "2027-02-12");
  assert.deepEqual(sanitizeTextExtractFields("not json object", SAMPLE, "zh"), { primary_language: "zh" });
});

test("the account route validates input, then spends quota, then calls the model", () => {
  const src = read("app/api/account/extract-from-text/route.ts");
  const validate = src.indexOf("normalizeIntakeText(body.text)");
  const quota = src.indexOf('consumeAccountAiQuota(serviceClient, user.id, "extract")');
  const call = src.indexOf("openaiChat({");
  assert.ok(validate > 0 && quota > validate, "bad input must not consume quota");
  assert.ok(call > quota, "quota must be consumed before the OpenAI call");
  assert.match(src, /publish_banned_until/);
});

test("the admin route is admin-only and both routes share the sanitizer", () => {
  const admin = read("app/api/admin/extract-from-text/route.ts");
  assert.match(admin, /roleRow\.role !== "admin"/);
  for (const rel of [
    "app/api/admin/extract-from-text/route.ts",
    "app/api/account/extract-from-text/route.ts",
  ]) {
    const src = read(rel);
    assert.match(src, /buildTextExtractPayload\(normalized\.text, body\.language\)/);
    assert.match(src, /sanitizeTextExtractFields\(parsed, normalized\.text, body\.language\)/);
  }
});

test("every paste-intake string exists in all three locales and the wizard maps the errors", () => {
  const keys = [
    "chooseText", "stepTextPaste", "textStep1Desc", "textStep2Desc", "textStep3Desc",
    "pasteLabel", "pastePlaceholder", "pasteLanguageLabel", "pasteLanguageHint", "extractText",
    "pasteTooShort", "pasteTooLong", "pasteLanguageRequired", "pasteExtractFailed",
    "compareTitle", "compareHint", "compareOriginal", "compareTranslated",
  ];
  for (const locale of ["ja", "zh", "en"]) {
    const intake = JSON.parse(read(`messages/${locale}.json`)).eventIntake as Record<string, string>;
    for (const key of keys) assert.ok(intake[key], `${locale} eventIntake.${key} missing`);
    assert.match(intake.pasteTooLong, /\{max\}/);
  }
  const wizard = read("components/EventIntakeWizard.tsx");
  for (const key of ["textTooShort", "textTooLong", "languageRequired", "textExtractFailed"]) {
    assert.ok(wizard.includes(`error === "${key}"`), `wizard does not map ${key}`);
  }
});
