import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";
import { createClient as createServiceClient } from "@supabase/supabase-js";
import { openaiApiKey, openaiChat } from "@/lib/llm/openai.server";
import { consumeAccountAiQuota } from "@/lib/llm/accountQuota.server";
import {
  buildTextExtractPayload,
  isIntakeTextLang,
  normalizeIntakeText,
  sanitizeTextExtractFields,
} from "@/lib/intakeTextExtract";

// Paste intake (spec `paste-intake`): pasted announcement text -> form fields.
export async function POST(req: NextRequest) {
  // 1. Authenticate user
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: "unauthorized" }, { status: 401 });

  const serviceClient = createServiceClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.SUPABASE_SERVICE_ROLE_KEY!
  );

  // 1b. Check if banned
  const { data: roleRow } = await serviceClient
    .from("user_roles")
    .select("publish_banned_until")
    .eq("user_id", user.id)
    .maybeSingle();

  if (roleRow?.publish_banned_until) {
    const banDate = new Date(roleRow.publish_banned_until);
    if (banDate > new Date()) {
      return NextResponse.json(
        { error: "publishBanned", raw: banDate.toISOString() },
        { status: 403 }
      );
    }
  }

  // 2. Parse and validate body (before spending quota)
  const body = (await req.json().catch(() => ({}))) as { text?: unknown; language?: unknown };
  const normalized = normalizeIntakeText(body.text);
  if (!normalized.ok) return NextResponse.json({ error: normalized.error }, { status: 400 });
  if (!isIntakeTextLang(body.language))
    return NextResponse.json({ error: "languageRequired" }, { status: 400 });

  const apiKey = openaiApiKey();
  if (!apiKey)
    return NextResponse.json({ error: "OPENAI_API_KEY not configured" }, { status: 500 });

  // 2b. Daily AI quota (#322) — shares the "extract" counter with poster OCR.
  const quotaRefused = await consumeAccountAiQuota(serviceClient, user.id, "extract");
  if (quotaRefused) return quotaRefused;

  // 3. Call the model
  const openaiRes = await openaiChat({
    caller: "web.account.extract-from-text",
    userId: user.id,
    apiKey,
    body: buildTextExtractPayload(normalized.text, body.language),
  });

  if (!openaiRes.ok) {
    return NextResponse.json({ error: "textExtractFailed" }, { status: 502 });
  }

  const openaiData = (await openaiRes.json()) as {
    choices: Array<{ message: { content: string } }>;
  };
  const content = openaiData.choices?.[0]?.message?.content ?? "{}";

  let parsed: unknown;
  try {
    parsed = JSON.parse(content);
  } catch {
    return NextResponse.json({ error: "textExtractFailed" }, { status: 502 });
  }

  return NextResponse.json({
    fields: sanitizeTextExtractFields(parsed, normalized.text, body.language),
  });
}
