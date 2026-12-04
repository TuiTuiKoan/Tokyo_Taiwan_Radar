import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";
import { openaiApiKey, openaiChat } from "@/lib/llm/openai.server";
import {
  buildTextExtractPayload,
  isIntakeTextLang,
  normalizeIntakeText,
  sanitizeTextExtractFields,
} from "@/lib/intakeTextExtract";

// Paste intake (spec `paste-intake`): pasted announcement text -> form fields.
export async function POST(req: NextRequest) {
  // 1. Admin auth check
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const { data: roleRow } = await supabase
    .from("user_roles")
    .select("role")
    .eq("user_id", user.id)
    .single();
  if (!roleRow || roleRow.role !== "admin")
    return NextResponse.json({ error: "Forbidden" }, { status: 403 });

  // 2. Parse and validate body
  const body = (await req.json().catch(() => ({}))) as { text?: unknown; language?: unknown };
  const normalized = normalizeIntakeText(body.text);
  if (!normalized.ok) return NextResponse.json({ error: normalized.error }, { status: 400 });
  if (!isIntakeTextLang(body.language))
    return NextResponse.json({ error: "languageRequired" }, { status: 400 });

  const apiKey = openaiApiKey();
  if (!apiKey)
    return NextResponse.json({ error: "OPENAI_API_KEY not configured" }, { status: 500 });

  // 3. Call the model
  const openaiRes = await openaiChat({
    caller: "web.admin.extract-from-text",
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
