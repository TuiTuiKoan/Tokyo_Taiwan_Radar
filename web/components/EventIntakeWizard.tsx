"use client";

import { useCallback, useEffect, useRef, useState, useTransition } from "react";
import { flushSync } from "react-dom";
import { useTranslations } from "next-intl";
import { useRouter } from "next/navigation";
import { type Event, type Locale } from "@/lib/types";
import Button from "@/components/Button";
import AdminEventForm, { EMPTY_FORM, type FormState } from "@/components/AdminEventForm";
import EventIntakeStepper from "@/components/EventIntakeStepper";
import PosterLightbox from "@/components/PosterLightbox";
import { RadioGroup } from "@/components/UiControls";
import { createOwnerDraft, updateOwnerDraft, updateOwnerEvent } from "@/app/actions/owner-events";
import {
  createDraftEvent,
  updateAdminEvent,
  publishAdminWizardEvent,
  fetchParentEventCandidates,
} from "@/app/actions/admin-events";
import { collectMissingRequiredFields, buildMissingFieldsMessage } from "@/lib/eventIntakeValidation";
import {
  ANNOTATE_LOCATION_FIELDS,
  TRANSLATION_LOCK_FIELDS,
  INTAKE_TEXT_MAX_CHARS,
  INTAKE_TEXT_MIN_CHARS,
  detectIntakeTextLanguage,
  getActionErrorMessage,
  pickReturnedFormFields,
  readJsonResponse,
  type IntakeTextLang,
} from "@/lib/eventIntakeClient";

type ActionResult<T> = { ok: true; data: T } | { ok: false; error: string };
type WizardMode = "choice" | "manual" | "image" | "text";
type PaidChoice = "" | "free" | "paid";

interface Props {
  context: "owner" | "admin";
  locale: Locale;
}

const CONTENT_LANGS: Locale[] = ["ja", "zh", "en"];

export default function EventIntakeWizard({ context, locale }: Props) {
  const tIntake = useTranslations("eventIntake");
  const tAdmin = useTranslations("admin");
  const tCat = useTranslations("categories");
  const tEventForm = useTranslations("eventForm");
  const router = useRouter();

  const isAdmin = context === "admin";

  const [mode, setMode] = useState<WizardMode>("choice");
  const [step, setStep] = useState(1);
  const [form, setForm] = useState<FormState>(() => ({ ...EMPTY_FORM, primary_language: "ja" }));
  const [paidChoice, setPaidChoice] = useState<PaidChoice>("");
  const [savedEventId, setSavedEventId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [extracting, setExtracting] = useState(false);
  const [annotating, setAnnotating] = useState(false);
  const [busyElapsedMs, setBusyElapsedMs] = useState(0);
  const [actionError, setActionError] = useState<string | null>(null);
  const [footerH, setFooterH] = useState(0);
  const [posterPreview, setPosterPreview] = useState<string | null>(null);
  const [posterDataUrl, setPosterDataUrl] = useState<string | null>(null);
  const [lightboxOpen, setLightboxOpen] = useState(false);
  // Paste intake: the announcement text and the language the organizer picked.
  // The picker follows auto-detection until the organizer touches it.
  const [pasteText, setPasteText] = useState("");
  const [pasteLang, setPasteLang] = useState<IntakeTextLang | "">("");
  const [, startTransition] = useTransition();

  // Admin-only: parent-event candidates are fetched lazily the first time the
  // admin opens the parent-event select (the create page no longer eager-loads
  // the full events table). Cached in wizard state for the wizard session.
  const [parentEvents, setParentEvents] = useState<Event[]>([]);
  const [parentEventsStatus, setParentEventsStatus] =
    useState<"idle" | "loading" | "loaded" | "error">("idle");

  const posterFileRef = useRef<HTMLInputElement>(null);
  const busyStartedAtRef = useRef<number | null>(null);
  const actionLockRef = useRef(false);
  const parentEventsInFlightRef = useRef(false);
  const pasteLangTouchedRef = useRef(false);
  const autoFilledFieldsRef = useRef<Set<string>>(new Set());
  const manualEditedFieldsRef = useRef<Set<string>>(new Set());
  const translationEditedFieldsRef = useRef<Set<string>>(new Set());
  const footerRef = useRef<HTMLDivElement>(null);
  const errorRef = useRef<HTMLDivElement>(null);

  // Lazy loader for parent-event candidates. Never touches actionLockRef so it
  // cannot block save/annotate; guarded by its own in-flight ref + status so
  // rapid open/close or a cached result never re-fetches. Retries on "error".
  const loadParentEvents = useCallback(async () => {
    if (!isAdmin) return;
    if (parentEventsStatus === "loaded" || parentEventsInFlightRef.current) return;
    parentEventsInFlightRef.current = true;
    setParentEventsStatus("loading");
    try {
      const res = await fetchParentEventCandidates();
      if (!res.ok) throw new Error(res.error);
      setParentEvents(res.data);
      setParentEventsStatus("loaded");
    } catch {
      setParentEventsStatus("error");
    } finally {
      parentEventsInFlightRef.current = false;
    }
  }, [isAdmin, parentEventsStatus]);

  const cfg: {
    createDraft: (form: FormState) => Promise<ActionResult<Event>>;
    updateDraft: (id: string, form: FormState) => Promise<ActionResult<Event>>;
    publish: (
      id: string,
      form: FormState,
      opt: { lockedTranslationFields?: string[]; paidChoiceMade?: boolean; requireBusinessHours?: boolean },
    ) => Promise<ActionResult<Event>>;
    extractEndpoint: string;
    extractTextEndpoint: string;
    annotateEndpoint: string;
    returnPath: string;
    showParentEvent: boolean;
  } = isAdmin
    ? {
        createDraft: (f) => createDraftEvent(f),
        updateDraft: (id, f) => updateAdminEvent(id, f, { isActive: false }),
        publish: (id, f, opt) => publishAdminWizardEvent(id, f, opt),
        extractEndpoint: "/api/admin/extract-from-image",
        extractTextEndpoint: "/api/admin/extract-from-text",
        annotateEndpoint: "/api/admin/annotate-event",
        returnPath: `/${locale}/admin`,
        showParentEvent: true,
      }
    : {
        createDraft: (f) => createOwnerDraft(f),
        updateDraft: (id, f) => updateOwnerDraft(id, f),
        publish: (id, f, opt) => updateOwnerEvent(id, f, opt),
        extractEndpoint: "/api/account/extract-from-image",
        extractTextEndpoint: "/api/account/extract-from-text",
        annotateEndpoint: "/api/account/annotate-event",
        returnPath: `/${locale}/account?tab=myEvents`,
        showParentEvent: false,
      };

  useEffect(() => {
    if (!saving && !extracting && !annotating) {
      busyStartedAtRef.current = null;
      return;
    }
    busyStartedAtRef.current = Date.now();
    const timer = window.setInterval(() => {
      const startedAt = busyStartedAtRef.current ?? Date.now();
      setBusyElapsedMs(Date.now() - startedAt);
    }, 1000);
    return () => {
      window.clearInterval(timer);
      setBusyElapsedMs(0);
    };
  }, [saving, extracting, annotating]);

  // Measure the fixed footer so the form reserves matching bottom padding —
  // a fixed footer is out of flow, so without this the last fields hide behind it.
  useEffect(() => {
    const el = footerRef.current;
    if (!el) {
      setFooterH(0);
      return;
    }
    const ro = new ResizeObserver(() => setFooterH(el.offsetHeight));
    ro.observe(el);
    setFooterH(el.offsetHeight);
    return () => ro.disconnect();
  }, [mode]);

  // On a validation/submit error, scroll the message into view. The CTA lives in
  // the fixed footer while the error sits at the bottom of the form, so without
  // this the user could tap Save and see no visible response (esp. on mobile).
  useEffect(() => {
    if (actionError && errorRef.current) {
      errorRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, [actionError]);

  function isFormFieldKey(key: string): key is keyof FormState {
    return key in EMPTY_FORM;
  }
  function isAnnotateLocationField(
    key: string,
  ): key is (typeof ANNOTATE_LOCATION_FIELDS)[number] {
    return ANNOTATE_LOCATION_FIELDS.includes(key as (typeof ANNOTATE_LOCATION_FIELDS)[number]);
  }
  function isTranslationField(key: string): boolean {
    return (TRANSLATION_LOCK_FIELDS as readonly string[]).includes(key);
  }

  function updateField(k: string, v: unknown) {
    if (!isFormFieldKey(k)) return;
    if (isAnnotateLocationField(k)) manualEditedFieldsRef.current.add(k);
    if (isTranslationField(k)) {
      // The lock protects human-confirmed text. Clearing the box leaves nothing
      // to protect, so release it — otherwise a field the user emptied (e.g. a
      // Chinese box that held untranslated source text) stays locked for the
      // rest of the session and annotation can never refill it.
      if (typeof v === "string" && v.trim() === "") {
        translationEditedFieldsRef.current.delete(k);
      } else {
        translationEditedFieldsRef.current.add(k);
      }
    }
    setForm((prev) => ({ ...prev, [k]: v as FormState[typeof k] }));
  }

  function toggleCategory(cat: string) {
    setForm((prev) => {
      const arr = prev.category ? [...prev.category] : [];
      const idx = arr.indexOf(cat);
      if (idx >= 0) arr.splice(idx, 1);
      else arr.push(cat);
      return { ...prev, category: arr };
    });
  }

  function handlePaidChoiceChange(choice: "free" | "paid") {
    setPaidChoice(choice);
    setForm((prev) => ({ ...prev, is_paid: choice === "paid" }));
  }

  // OCR / annotate may report is_paid. true -> "paid"; false stays unstated ("")
  // so the publish gate keeps requiring an explicit choice.
  function syncPaidChoiceFromFields(fields: Record<string, unknown>) {
    if (fields.is_paid === true) {
      setPaidChoice("paid");
      setForm((prev) => ({ ...prev, is_paid: true }));
    }
  }

  function applyReturnedFields(fields: Record<string, unknown>) {
    // Phase H client-side merge guard: never re-apply a locked translation field.
    const ignore = Array.from(translationEditedFieldsRef.current);
    const next = pickReturnedFormFields(EMPTY_FORM, fields, ignore);
    if (Object.keys(next).length > 0) setForm((prev) => ({ ...prev, ...next }));
    syncPaidChoiceFromFields(fields);
  }

  function applyOcrFields(fields: Record<string, unknown>) {
    const next = pickReturnedFormFields(EMPTY_FORM, fields);
    for (const key of Object.keys(next)) {
      if (!isAnnotateLocationField(key)) continue;
      autoFilledFieldsRef.current.add(key);
      manualEditedFieldsRef.current.delete(key);
    }
    if (Object.keys(next).length > 0) setForm((prev) => ({ ...prev, ...next }));
    syncPaidChoiceFromFields(fields);
  }

  function getLockedLocationFields() {
    return ANNOTATE_LOCATION_FIELDS.filter((f) => manualEditedFieldsRef.current.has(f));
  }
  function getOverwriteableLocationFields() {
    return ANNOTATE_LOCATION_FIELDS.filter(
      (f) => autoFilledFieldsRef.current.has(f) && !manualEditedFieldsRef.current.has(f),
    );
  }

  // Manual step1 primary-language name/description are native human input. Lock
  // them as provenance so the first annotate run cannot clobber them. Empty or
  // mixed primary language contributes nothing (avoids locking blanks).
  function collectPrimaryProvenanceFields(): string[] {
    const lang = form.primary_language;
    if (!CONTENT_LANGS.includes(lang as Locale)) return [];
    const out: string[] = [];
    const f = form as unknown as Record<string, unknown>;
    for (const base of ["name", "description"]) {
      const key = `${base}_${lang}`;
      const val = f[key];
      if (
        typeof val === "string" &&
        val.trim() !== "" &&
        (TRANSLATION_LOCK_FIELDS as readonly string[]).includes(key)
      ) {
        out.push(key);
      }
    }
    return out;
  }

  function mergeLockedTranslations(opts: { includePrimaryProvenance: boolean }): string[] {
    const edited = Array.from(translationEditedFieldsRef.current);
    if (!opts.includePrimaryProvenance) return edited;
    return Array.from(new Set([...edited, ...collectPrimaryProvenanceFields()]));
  }

  const primaryLang: Locale = CONTENT_LANGS.includes(form.primary_language as Locale)
    ? (form.primary_language as Locale)
    : "ja";

  function beginBusy(kind: "saving" | "extracting" | "annotating") {
    actionLockRef.current = true;
    busyStartedAtRef.current = Date.now();
    flushSync(() => {
      setBusyElapsedMs(0);
      setActionError(null);
      if (kind === "saving") setSaving(true);
      else if (kind === "extracting") setExtracting(true);
      else setAnnotating(true);
    });
  }
  function finishBusy(kind: "saving" | "extracting" | "annotating") {
    actionLockRef.current = false;
    if (kind === "saving") setSaving(false);
    else if (kind === "extracting") setExtracting(false);
    else setAnnotating(false);
  }

  function describePreflight(missing: string[]): string {
    return buildMissingFieldsMessage(missing, tIntake);
  }
  function describeServerError(error: string, limit?: unknown): string {
    if (error === "translationLockFailed") return tIntake("translationLockFailed");
    if (error === "requiredFieldsMissing") return tIntake("requiredFieldsMissing");
    if (error === "aiQuotaExceeded") {
      return tIntake("aiQuotaExceeded", { limit: typeof limit === "number" ? limit : "" });
    }
    if (error === "aiSystemQuotaExceeded") return tIntake("aiSystemQuotaExceeded");
    if (error === "aiQuotaUnavailable") return tIntake("aiQuotaUnavailable");
    if (error === "textTooShort" || error === "textRequired") return tIntake("pasteTooShort");
    if (error === "textTooLong") return tIntake("pasteTooLong", { max: INTAKE_TEXT_MAX_CHARS });
    if (error === "languageRequired") return tIntake("pasteLanguageRequired");
    if (error === "textExtractFailed") return tIntake("pasteExtractFailed");
    return error;
  }

  function handleChooseManual() {
    setActionError(null);
    setMode("manual");
    setStep(1);
  }
  function handleChooseImage() {
    setActionError(null);
    setMode("image");
    setStep(1);
  }

  function handleChooseText() {
    setActionError(null);
    setMode("text");
    setStep(1);
  }

  function handlePasteTextChange(value: string) {
    setPasteText(value);
    if (!pasteLangTouchedRef.current) {
      setPasteLang(value.trim() ? (detectIntakeTextLanguage(value) ?? "") : "");
    }
  }
  function handlePasteLangChange(lang: IntakeTextLang) {
    pasteLangTouchedRef.current = true;
    setPasteLang(lang);
  }

  async function handleExtractText() {
    if (actionLockRef.current) return;
    const text = pasteText.trim();
    if (text.length < INTAKE_TEXT_MIN_CHARS) {
      setActionError(tIntake("pasteTooShort"));
      return;
    }
    if (text.length > INTAKE_TEXT_MAX_CHARS) {
      setActionError(tIntake("pasteTooLong", { max: INTAKE_TEXT_MAX_CHARS }));
      return;
    }
    if (!pasteLang) {
      setActionError(tIntake("pasteLanguageRequired"));
      return;
    }
    beginBusy("extracting");
    try {
      const res = await fetch(cfg.extractTextEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, language: pasteLang }),
        signal: AbortSignal.timeout(58000),
      });
      const data = await readJsonResponse(res);
      if (!res.ok) {
        const errKey = typeof data.error === "string" ? data.error : null;
        throw new Error(errKey ? describeServerError(errKey, data.limit) : tIntake("pasteExtractFailed"));
      }
      // The organizer's language choice wins over anything the model returns.
      applyOcrFields({ ...((data.fields ?? {}) as Record<string, unknown>), primary_language: pasteLang });
      setStep(2);
    } catch (error: unknown) {
      setActionError(getActionErrorMessage(error, tIntake("pasteExtractFailed")));
    } finally {
      finishBusy("extracting");
    }
  }

  function handleSelectImage() {
    posterFileRef.current?.click();
  }
  function handlePosterChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const dataUrl = reader.result as string;
      setPosterPreview(dataUrl);
      setPosterDataUrl(dataUrl);
    };
    reader.onerror = () => setActionError(tIntake("requiredFieldsMissing"));
    reader.readAsDataURL(file);
  }

  async function handleExtractImage() {
    if (actionLockRef.current || !posterDataUrl) return;
    beginBusy("extracting");
    try {
      const res = await fetch(cfg.extractEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image: posterDataUrl }),
      });
      const data = await readJsonResponse(res);
      if (!res.ok) {
        const errKey = typeof data.error === "string" ? data.error : null;
        throw new Error(errKey ? describeServerError(errKey, data.limit) : tIntake("busyExtracting"));
      }
      applyOcrFields((data.fields ?? {}) as Record<string, unknown>);
      setStep(2);
    } catch (error: unknown) {
      setActionError(getActionErrorMessage(error, tIntake("requiredFieldsMissing")));
    } finally {
      finishBusy("extracting");
    }
  }

  // Shared by manual step1, image step2 and text step2.
  async function handleSaveAndTranslate() {
    if (actionLockRef.current) return;
    const missing = collectMissingRequiredFields(form, {
      requirePrimaryContent: true,
      requirePrimaryDescription: mode === "manual",
      requireBusinessHours: true,
      primaryLang: form.primary_language,
      paidChoiceMade: paidChoice !== "",
      // image mode：任一語言 name 有值即可，annotate 會翻譯填滿其他語言空欄。
      allowAnyContentLang: mode === "image",
    });
    if (missing.length > 0) {
      setActionError(describePreflight(missing));
      return;
    }
    beginBusy("annotating");
    let eventId = savedEventId;
    try {
      const saveRes = eventId ? await cfg.updateDraft(eventId, form) : await cfg.createDraft(form);
      if (!saveRes.ok) throw new Error(describeServerError(saveRes.error));
      if (!eventId) {
        eventId = saveRes.data.id;
        setSavedEventId(eventId);
      }
      const res = await fetch(cfg.annotateEndpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          eventId,
          lockedFields: getLockedLocationFields(),
          overwriteableFields: getOverwriteableLocationFields(),
          lockedTranslationFields: mergeLockedTranslations({
            includePrimaryProvenance: mode !== "image",
          }),
        }),
        signal: AbortSignal.timeout(58000),
      });
      const data = await readJsonResponse(res);
      if (!res.ok) {
        const errKey = typeof data.error === "string" ? data.error : null;
        const detail = typeof data.detail === "string" ? data.detail : null;
        const base = errKey ? describeServerError(errKey, data.limit) : tIntake("requiredFieldsMissing");
        throw new Error(detail ? `${base}（${detail}）` : base);
      }
      applyReturnedFields((data.fields ?? {}) as Record<string, unknown>);
      setStep(totalSteps);
    } catch (error: unknown) {
      setActionError(getActionErrorMessage(error, tIntake("requiredFieldsMissing")));
    } finally {
      finishBusy("annotating");
    }
  }

  // Shared by manual step2 and image step3.
  async function handlePublish() {
    if (actionLockRef.current) return;
    // [C2] Client preflight must mirror the server publish gate so clearing
    // primary name/description/business_hours on the review step surfaces the
    // actionable missing-field list instead of a generic server error.
    const missing = collectMissingRequiredFields(form, {
      requirePrimaryContent: true,
      requirePrimaryDescription: true,
      requireBusinessHours: true,
      primaryLang: form.primary_language,
      paidChoiceMade: paidChoice !== "",
    });
    if (missing.length > 0) {
      setActionError(describePreflight(missing));
      return;
    }
    const eventId = savedEventId;
    if (!eventId) {
      setActionError(tIntake("requiredFieldsMissing"));
      return;
    }
    beginBusy("saving");
    try {
      const res = await cfg.publish(eventId, form, {
        lockedTranslationFields: mergeLockedTranslations({
          includePrimaryProvenance: mode !== "image",
        }),
        paidChoiceMade: paidChoice !== "",
        requireBusinessHours: true,
      });
      if (!res.ok) {
        setActionError(describeServerError(res.error));
        return;
      }
      startTransition(() => router.push(cfg.returnPath));
    } catch (error: unknown) {
      setActionError(getActionErrorMessage(error, tIntake("requiredFieldsMissing")));
    } finally {
      finishBusy("saving");
    }
  }

  // Cancel means "leave this wizard". We still try to preserve work as a draft,
  // but that save is best-effort only: a failed or unavailable save must never
  // trap the user on the page. Version skew after a deploy is the common case —
  // the stale bundle calls a Server Action ID the new deployment no longer has,
  // which throws and previously left Cancel permanently unusable until reload.
  async function handleCancel() {
    const noSave =
      mode === "choice" ||
      (mode === "manual" && step === 1) ||
      (mode === "image" && step === 1) ||
      (mode === "text" && step === 1);
    if (noSave) {
      router.push(cfg.returnPath);
      return;
    }
    if (actionLockRef.current) return;
    beginBusy("saving");
    try {
      const res = savedEventId
        ? await cfg.updateDraft(savedEventId, form)
        : await cfg.createDraft(form);
      if (!res.ok) {
        console.error("[intake] cancel draft save failed:", res.error);
      }
    } catch (error: unknown) {
      console.error("[intake] cancel draft save threw:", error);
    } finally {
      finishBusy("saving");
    }
    startTransition(() => router.push(cfg.returnPath));
  }

  // Plain string labels only — never pass a translation function across the
  // server/client boundary (RSC guard).
  const fieldLabels: Record<string, string> = {
    langJa: tIntake("langJa"),
    langZh: tIntake("langZh"),
    langEn: tIntake("langEn"),
    fieldEventNameLang: tIntake("fieldEventNameLang"),
    fieldEventDescLang: tIntake("fieldEventDescLang"),
    fieldEventName: tIntake("fieldEventName"),
    fieldEventDesc: tIntake("fieldEventDesc"),
    fieldStartDate: tIntake("fieldStartDate"),
    fieldEndDate: tIntake("fieldEndDate"),
    fieldVenue: tIntake("fieldVenue"),
    fieldAddress: tIntake("fieldAddress"),
    fieldVenueUrl: tIntake("fieldVenueUrl"),
    fieldBusinessHours: tIntake("fieldBusinessHours"),
    fieldPerformer: tIntake("fieldPerformer"),
    fieldOrganizer: tIntake("fieldOrganizer"),
    fieldOrganizerUrl: tIntake("fieldOrganizerUrl"),
    fieldEventForm: tIntake("fieldEventForm"),
    fieldCoOrganizers: tIntake("fieldCoOrganizers"),
    fieldSponsors: tIntake("fieldSponsors"),
    primaryLanguageLabel: tIntake("primaryLanguageLabel"),
    fieldJaSupport: tIntake("fieldJaSupport"),
    fieldEnSupport: tIntake("fieldEnSupport"),
    fieldZhSupport: tIntake("fieldZhSupport"),
    fieldPromoUrl: tIntake("fieldPromoUrl"),
    fieldSubmissionUrl: tIntake("fieldSubmissionUrl"),
    fieldSourceUrl: tIntake("fieldSourceUrl"),
    fieldPaidLabel: tIntake("fieldPaidLabel"),
    paidFree: tIntake("paidFree"),
    paidPaid: tIntake("paidPaid"),
    fieldPriceInfo: tIntake("fieldPriceInfo"),
    fieldCategory: tIntake("fieldCategory"),
    fieldRecordLinks: tIntake("fieldRecordLinks"),
    sectionBasicInfo: tIntake("sectionBasicInfo"),
    sectionDateLocation: tIntake("sectionDateLocation"),
    sectionOrganizer: tIntake("sectionOrganizer"),
    fieldPublicDisplay: tIntake("fieldPublicDisplay"),
    fieldVisibilityPublic: tIntake("fieldVisibilityPublic"),
    fieldVisibilityPrivate: tIntake("fieldVisibilityPrivate"),
    fieldVisibilityLockedNote: tIntake("fieldVisibilityLockedNote"),
    compareTitle: tIntake("compareTitle"),
    compareHint: tIntake("compareHint"),
    compareOriginal: tIntake("compareOriginal"),
    compareTranslated: tIntake("compareTranslated"),
  };

  const stepDesc =
    mode === "manual"
      ? step === 1
        ? tIntake("manualStep1Desc")
        : tIntake("manualStep2Desc")
      : mode === "text"
        ? step === 1
          ? tIntake("textStep1Desc")
          : step === 2
            ? tIntake("textStep2Desc")
            : tIntake("textStep3Desc")
        : step === 1
          ? tIntake("imageStep1Desc")
          : step === 2
            ? tIntake("imageStep2Desc")
            : tIntake("imageStep3Desc");

  const totalSteps = mode === "manual" ? 2 : 3;
  const isBasicInfoStep =
    (mode === "manual" && step === 1) || (mode !== "manual" && step === 2);
  // Final step of every mode: the three languages are shown side by side.
  const isReviewStep = step === totalSteps;
  const nameDescriptionLangs: Locale[] = isBasicInfoStep ? [primaryLang] : CONTENT_LANGS;
  const showForm = !(mode !== "manual" && step === 1);
  const pasteLength = pasteText.trim().length;
  const busy = saving || extracting || annotating;
  const elapsedSec = Math.floor(busyElapsedMs / 1000);

  const renderPrimaryButton = () => {
    if (mode === "image" && step === 1) {
      return (
        <Button
          type="button"
          onClick={handleExtractImage}
          disabled={busy || !posterDataUrl}
          loading={extracting}
          className="min-w-[11rem] shadow-sm"
        >
          {tIntake("extractImage")}
        </Button>
      );
    }
    if (mode === "text" && step === 1) {
      return (
        <Button
          type="button"
          onClick={handleExtractText}
          disabled={busy || pasteLength < INTAKE_TEXT_MIN_CHARS || !pasteLang}
          loading={extracting}
          className="min-w-[11rem] shadow-sm"
        >
          {tIntake("extractText")}
        </Button>
      );
    }
    if (isReviewStep) {
      return (
        <Button
          type="button"
          onClick={handlePublish}
          disabled={busy}
          loading={saving}
          className="min-w-[11rem] shadow-sm"
        >
          {tIntake("publish")}
        </Button>
      );
    }
    return (
      <Button
        type="button"
        onClick={handleSaveAndTranslate}
        disabled={busy}
        loading={annotating}
        className="min-w-[11rem] shadow-sm"
      >
        {tIntake("saveAndTranslate")}
      </Button>
    );
  };

  if (mode === "choice") {
    return (
      <div className="mx-auto max-w-3xl space-y-6">
        <h1 className="text-2xl font-bold text-fg-strong">{tIntake("chooseTitle")}</h1>
        <Button
          type="button"
          onClick={handleChooseText}
          className="h-24 w-full text-base shadow-sm"
        >
          {tIntake("chooseText")}
        </Button>
        <div className="grid gap-4 sm:grid-cols-2">
          <Button
            type="button"
            variant="secondary"
            onClick={handleChooseImage}
            className="h-24 text-base shadow-sm"
          >
            {tIntake("chooseImage")}
          </Button>
          <Button
            type="button"
            variant="secondary"
            onClick={handleChooseManual}
            className="h-24 text-base shadow-sm"
          >
            {tIntake("chooseManual")}
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div
      className={`mx-auto space-y-6 ${isReviewStep ? "max-w-5xl" : "max-w-3xl"}`}
      style={footerH ? { paddingBottom: footerH + 24 } : undefined}
    >
      <h1 className="text-2xl font-bold text-fg-strong">{tIntake("chooseTitle")}</h1>
      <EventIntakeStepper
        steps={totalSteps}
        current={step}
        labels={
          mode === "manual"
            ? [tIntake("stepBasicInfo"), tIntake("stepReview")]
            : mode === "text"
              ? [tIntake("stepTextPaste"), tIntake("stepImageReview"), tIntake("stepReview")]
              : [tIntake("stepImageUpload"), tIntake("stepImageReview"), tIntake("stepReview")]
        }
      />
      <p className="text-sm text-fg-muted">{stepDesc}</p>

      {mode === "image" && step === 1 && (
        <div className="space-y-4">
          <div className="flex items-center gap-3">
            <Button
              type="button"
              variant="secondary"
              onClick={handleSelectImage}
              disabled={extracting}
              className="min-w-[10rem] shadow-sm"
            >
              {tIntake("selectImage")}
            </Button>
            <input
              type="file"
              ref={posterFileRef}
              className="hidden"
              accept="image/*"
              onChange={handlePosterChange}
            />
          </div>
        </div>
      )}

      {mode === "text" && step === 1 && (
        <div className="space-y-4 rounded-2xl bg-paper/60 p-5">
          <div>
            <label htmlFor="intake-paste-text" className="mb-1 block text-xs text-fg-muted">
              {tIntake("pasteLabel")}
              <span className="text-green-600">{" *"}</span>
            </label>
            <textarea
              id="intake-paste-text"
              rows={12}
              value={pasteText}
              onChange={(e) => handlePasteTextChange(e.target.value)}
              placeholder={tIntake("pastePlaceholder")}
              disabled={extracting}
              className="w-full resize-y rounded-lg border border-line-strong bg-paper px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-green-400"
            />
            <p
              className={`mt-1 text-right text-xs ${
                pasteLength > INTAKE_TEXT_MAX_CHARS ? "font-semibold text-red-600" : "text-fg-subtle"
              }`}
            >
              {pasteLength} / {INTAKE_TEXT_MAX_CHARS}
            </p>
          </div>
          <div>
            <div className="mb-2 block text-xs text-fg-muted">
              {tIntake("pasteLanguageLabel")}
              <span className="text-green-600">{" *"}</span>
            </div>
            <RadioGroup
              value={pasteLang}
              onChange={(v) => handlePasteLangChange(v as IntakeTextLang)}
              disabled={extracting}
              options={CONTENT_LANGS.map((l) => ({
                value: l,
                label: tIntake(l === "ja" ? "langJa" : l === "zh" ? "langZh" : "langEn"),
              }))}
            />
            <p className="mt-2 text-xs text-fg-subtle">{tIntake("pasteLanguageHint")}</p>
          </div>
        </div>
      )}

      {posterPreview && (
        <div className="-mx-6 sm:mx-0 overflow-hidden sm:rounded-xl border border-line bg-surface">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={posterPreview}
            alt="Poster preview"
            onClick={() => setLightboxOpen(true)}
            className="w-full max-h-96 object-contain cursor-zoom-in"
          />
        </div>
      )}

      {lightboxOpen && posterPreview && (
        <PosterLightbox src={posterPreview} onClose={() => setLightboxOpen(false)} />
      )}

      {showForm && (
        <div className="space-y-6">
          <AdminEventForm
            form={form}
            t={tAdmin}
            tCat={tCat}
            tEventForm={tEventForm}
            updateField={updateField}
            toggleCategory={toggleCategory}
            events={isAdmin ? parentEvents : []}
            editingId={null}
            locale={locale}
            fieldLabels={fieldLabels}
            nameDescriptionLangs={nameDescriptionLangs}
            compareTranslations={isReviewStep}
            showParentEvent={cfg.showParentEvent}
            parentEventsStatus={parentEventsStatus}
            onParentEventsOpen={loadParentEvents}
            onRetryParentEvents={loadParentEvents}
            parentEventsLoadingLabel={tIntake("parentEventsLoading")}
            parentEventsLoadErrorLabel={tIntake("parentEventsLoadError")}
            retryParentEventsLabel={tIntake("retryParentEvents")}
            showIsActive={false}
            showSourceUrl={false}
            requiredMarkers
            paidMode="choice"
            paidChoice={paidChoice}
            onPaidChoiceChange={handlePaidChoiceChange}
            hideMixedLanguage
            businessHoursRequired={true}
            descriptionRequired={!(mode === "image" && step === 2)}
            venuePlaceholder={tIntake("fieldVenuePlaceholder")}
          />
        </div>
      )}

      {actionError && (
        <div
          ref={errorRef}
          role="alert"
          aria-live="assertive"
          className="rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm font-semibold text-red-600 whitespace-pre-line dark:text-red-300"
        >
          {actionError}
        </div>
      )}

      <div
        ref={footerRef}
        className="fixed inset-x-0 bottom-0 z-40 overflow-hidden border-t border-line"
      >
        {/* Footer background mirrors SiteBackground (same gradient + #gridPink),
            full-viewport-wide and bottom-anchored so its grid is pixel-aligned to
            the page background. overflow-hidden clips the viewport-tall layer to
            the bar height; the layer is opaque so scrolled content stays hidden. */}
        <div aria-hidden className="pointer-events-none absolute inset-x-0 bottom-0 -z-10 h-screen">
          <div
            className="absolute inset-0"
            style={{ background: "linear-gradient(135deg, #FFFDF5 0%, #FFF1EE 58%, #F7FFE8 100%)" }}
          />
          <div
            className="absolute inset-0 opacity-0 dark:opacity-100"
            style={{ background: "linear-gradient(135deg, #201510 0%, #1b1918 50%, #0d1c11 100%)" }}
          />
          <svg
            className="absolute inset-0 h-full w-full"
            preserveAspectRatio="xMidYMin slice"
            viewBox="0 0 1440 1200"
          >
            <rect width="100%" height="100%" fill="url(#gridPink)" opacity="0.6" />
          </svg>
        </div>

        <div className="mx-auto max-w-3xl space-y-3 px-4 pt-4 pb-4">
          {(extracting || annotating) && (
            <div
              aria-live="polite"
              className="rounded-xl border border-amber-500/20 bg-amber-500/10 p-4 text-sm font-semibold text-amber-700 dark:text-amber-300"
            >
              {extracting
                ? `${tIntake("busyExtracting")} ${elapsedSec}s`
                : `${tIntake("busyTranslating")} ${elapsedSec}s`}
            </div>
          )}
          <div className="flex items-center gap-3">
            <Button
              type="button"
              variant="secondary"
              onClick={handleCancel}
              disabled={busy}
              className="shadow-sm"
            >
              {tIntake("cancel")}
            </Button>
            {renderPrimaryButton()}
          </div>
        </div>
      </div>
    </div>
  );
}
