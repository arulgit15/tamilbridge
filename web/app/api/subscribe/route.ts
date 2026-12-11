import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  try {
    const body = await req.json();
    const email = String(body.email || "").trim().toLowerCase();
    const name = String(body.name || "").trim();
    const nativeLanguage = String(body.native_language || "en").trim();
    const country = String(body.country || "").trim();

    if (!email || !email.includes("@")) {
      return NextResponse.json({ error: "Valid email is required." }, { status: 400 });
    }

    const webhook = process.env.APPS_SCRIPT_WEBHOOK_URL?.trim();
    if (!webhook) {
      return NextResponse.json({
        ok: true,
        mode: "local_preview",
        message: "Preview mode: set APPS_SCRIPT_WEBHOOK_URL to save subscribers to your Google Sheet.",
      });
    }

    const resp = await fetch(webhook, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        type: "subscriber",
        name,
        email,
        native_language: nativeLanguage,
        country,
        pdf_downloaded: true,
        course_waitlist: Boolean(body.course_waitlist),
      }),
    });

    if (!resp.ok) {
      return NextResponse.json({ error: "Failed to record subscriber in Google Sheet." }, { status: 502 });
    }

    return NextResponse.json({ ok: true, mode: "google_sheets" });
  } catch (err) {
    return NextResponse.json(
      { error: err instanceof Error ? err.message : "Invalid request" },
      { status: 400 }
    );
  }
}
