import { NextResponse } from "next/server";
import fs from "node:fs";
import path from "node:path";

export const dynamic = "force-dynamic";

export async function GET() {
  const byId = new Map<string, Record<string, unknown>>();
  const masterPath = path.resolve(process.cwd(), "..", "curriculum", "lessons_30_master.json");
  if (fs.existsSync(masterPath)) {
    const rawMaster = JSON.parse(fs.readFileSync(masterPath, "utf-8")) as Record<string, unknown>[];
    for (const item of rawMaster) {
      byId.set(String(item.lesson_id), item);
    }
  }
  const lessonsDir = path.resolve(process.cwd(), "..", "curriculum", "lessons");
  if (fs.existsSync(lessonsDir)) {
    const files = fs.readdirSync(lessonsDir).filter((f) => f.endsWith(".json")).sort();
    for (const file of files) {
      const item = JSON.parse(fs.readFileSync(path.join(lessonsDir, file), "utf-8")) as Record<string, unknown>;
      byId.set(String(item.lesson_id), item);
    }
  }
  const lessons = Array.from(byId.values()).sort((a, b) =>
    String(a.lesson_id).localeCompare(String(b.lesson_id))
  );

  let runs: Record<string, unknown>[] = [];
  let analytics: Record<string, unknown>[] = [];
  let markets: Record<string, unknown>[] = [];
  let subscribersCount = 0;
  let source = "local_json";

  const webhook = process.env.APPS_SCRIPT_WEBHOOK_URL?.trim();
  if (webhook) {
    try {
      const res = await fetch(webhook, { cache: "no-store" });
      if (res.ok) {
        const sheetData = await res.json();
        runs = sheetData.runs || [];
        analytics = sheetData.analytics || [];
        markets = sheetData.markets || [];
        subscribersCount = Number(sheetData.subscribers_count || 0);
        source = "google_sheets + local_json";
      }
    } catch {
      // Keep local_json fallback silently
    }
  }

  return NextResponse.json({
    source,
    lessons,
    runs,
    analytics,
    markets,
    subscribersCount,
  });
}
