"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, CheckCircle2, AlertTriangle, Activity, Globe, Filter } from "lucide-react";

interface LessonItem {
  lesson_id: string;
  module: string;
  topic: string;
  tamil_phrase: string;
  transliteration: string;
  localizations?: Record<string, unknown>;
}

interface SheetRunRow {
  Date?: string;
  Slot?: number | string;
  Format?: string;
  "Lesson ID"?: string;
  Language?: string;
  "QA Score"?: number | string;
  Status?: string;
  "IG URL"?: string;
  "FB URL"?: string;
  Error?: string;
}

interface MarketRow {
  Language?: string;
  Views?: number;
  Saves?: number;
  Shares?: number;
  Comments?: number;
  "Saves/1k"?: string | number;
  "Shares/1k"?: string | number;
}

interface DailyAnalyticsRow {
  "IG Followers"?: number;
  "Total Views"?: number;
}

const LANGS = ["all", "en", "ms", "fr", "de", "ja", "ko", "si"];

export default function DashboardPage() {
  const [source, setSource] = useState("loading");
  const [lessons, setLessons] = useState<LessonItem[]>([]);
  const [runs, setRuns] = useState<SheetRunRow[]>([]);
  const [markets, setMarkets] = useState<MarketRow[]>([]);
  const [analytics, setAnalytics] = useState<DailyAnalyticsRow[]>([]);
  const [subscribersCount, setSubscribersCount] = useState(0);
  const [langFilter, setLangFilter] = useState("all");
  const [moduleFilter, setModuleFilter] = useState("all");

  useEffect(() => {
    fetch("/api/dashboard-data")
      .then((r) => r.json())
      .then((d) => {
        setSource(d.source || "local_json");
        setLessons(d.lessons || []);
        setRuns(d.runs || []);
        setMarkets(d.markets || []);
        setAnalytics(d.analytics || []);
        setSubscribersCount(Number(d.subscribersCount || 0));
      })
      .catch(() => setSource("error"));
  }, []);

  const filteredLessons = lessons.filter((l) => {
    if (moduleFilter !== "all" && l.module !== moduleFilter) return false;
    if (langFilter !== "all" && l.localizations && !l.localizations[langFilter]) return false;
    return true;
  });

  const latestSnapshot = analytics[0] || {};
  const totalViews = Number(latestSnapshot["Total Views"] || 0);
  const igFollowers = Number(latestSnapshot["IG Followers"] || 0);

  const langStats = ["en", "ms", "fr", "de", "ja", "ko", "si"].map((code) => {
    const latest = markets.find((m) => String(m.Language || "").toLowerCase() === code);
    return {
      code,
      views: Number(latest?.Views || 0),
      saves: Number(latest?.Saves || 0),
      savesPer1k: String(latest?.["Saves/1k"] || "0.00"),
      shares: Number(latest?.Shares || 0),
      sharesPer1k: String(latest?.["Shares/1k"] || "0.00"),
      comments: Number(latest?.Comments || 0),
    };
  });

  return (
    <div className="min-h-screen bg-[#FAF7F2] text-[#161B18] p-6 sm:p-10">
      <div className="max-w-7xl mx-auto space-y-8">
        <div>
          <Link href="/" className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#146C78] mb-2">
            <ArrowLeft className="w-4 h-4" /> Back to TamilBridge
          </Link>
          <h1 className="text-3xl font-extrabold">Hands-Free Operations & Audience Analytics (Zero-DB)</h1>
          <p className="text-sm text-[#5C645E]">
            Source: <span className="font-bold uppercase">{source}</span> • 5 Daily Slots (3 Reels + 2 Carousels)
          </p>
        </div>

        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white p-5 rounded-2xl border border-[#E5E0D8]">
            <div className="text-xs font-bold text-[#5C645E] uppercase">Curriculum Lessons</div>
            <div className="text-3xl font-extrabold mt-1 text-[#C84B31]">{lessons.length}</div>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-[#E5E0D8]">
            <div className="text-xs font-bold text-[#5C645E] uppercase">Synced IG Views</div>
            <div className="text-3xl font-extrabold mt-1">{totalViews.toLocaleString()}</div>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-[#E5E0D8]">
            <div className="text-xs font-bold text-[#5C645E] uppercase">IG Followers</div>
            <div className="text-3xl font-extrabold mt-1 text-[#146C78]">{igFollowers.toLocaleString()}</div>
          </div>
          <div className="bg-white p-5 rounded-2xl border border-[#E5E0D8]">
            <div className="text-xs font-bold text-[#5C645E] uppercase">PDF / Sheet Subscribers</div>
            <div className="text-3xl font-extrabold mt-1">{subscribersCount}</div>
          </div>
        </div>

        <section className="bg-white rounded-3xl border border-[#E5E0D8] p-6 space-y-4">
          <div className="flex items-center gap-2 font-bold text-lg">
            <Activity className="w-5 h-5 text-[#C84B31]" />
            Daily Upload & Strict QA Monitor (Google Sheet Feed)
          </div>
          {runs.length === 0 ? (
            <p className="text-sm text-[#5C645E]">
              Set <code className="font-mono">APPS_SCRIPT_WEBHOOK_URL</code> to mirror your Google Sheet Upload_Log directly here.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm text-left">
                <thead className="border-b border-[#E5E0D8] text-xs uppercase text-[#5C645E]">
                  <tr>
                    <th className="py-2 pr-4">Date</th>
                    <th className="py-2 pr-4">Slot</th>
                    <th className="py-2 pr-4">Format</th>
                    <th className="py-2 pr-4">Lesson</th>
                    <th className="py-2 pr-4">Lang</th>
                    <th className="py-2 pr-4">QA</th>
                    <th className="py-2 pr-4">Status</th>
                    <th className="py-2">Links / Error</th>
                  </tr>
                </thead>
                <tbody>
                  {runs.map((r, idx) => (
                    <tr key={idx} className="border-b border-[#F1EDE6]">
                      <td className="py-2.5 pr-4">{String(r.Date || "").slice(0, 10)}</td>
                      <td className="py-2.5 pr-4 font-bold">Slot {r.Slot}</td>
                      <td className="py-2.5 pr-4">{r.Format}</td>
                      <td className="py-2.5 pr-4">{r["Lesson ID"]}</td>
                      <td className="py-2.5 pr-4 uppercase font-bold">{r.Language}</td>
                      <td className="py-2.5 pr-4">{r["QA Score"] ?? "-"}</td>
                      <td className="py-2.5 pr-4">
                        <span className="inline-flex items-center gap-1 font-semibold">
                          {r.Status === "published" ? (
                            <CheckCircle2 className="w-4 h-4 text-emerald-600" />
                          ) : (
                            <AlertTriangle className="w-4 h-4 text-amber-600" />
                          )}
                          {r.Status}
                        </span>
                      </td>
                      <td className="py-2.5 text-xs text-[#5C645E]">
                        {r["IG URL"] ? (
                          <a href={r["IG URL"]} target="_blank" rel="noreferrer" className="underline text-[#146C78] mr-2">
                            IG
                          </a>
                        ) : null}
                        {r["FB URL"] ? (
                          <a href={r["FB URL"]} target="_blank" rel="noreferrer" className="underline text-[#146C78]">
                            FB
                          </a>
                        ) : null}
                        {r.Error || ""}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <section className="bg-white rounded-3xl border border-[#E5E0D8] p-6 space-y-4">
          <div className="flex items-center gap-2 font-bold text-lg">
            <Globe className="w-5 h-5 text-[#146C78]" />
            7-Language Audience Scorecard (Saves & Shares per 1,000 Views)
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="border-b border-[#E5E0D8] text-xs uppercase text-[#5C645E]">
                <tr>
                  <th className="py-2 pr-4">Language</th>
                  <th className="py-2 pr-4">Views</th>
                  <th className="py-2 pr-4">Saves</th>
                  <th className="py-2 pr-4">Saves / 1k</th>
                  <th className="py-2 pr-4">Shares</th>
                  <th className="py-2 pr-4">Shares / 1k</th>
                  <th className="py-2">Comments</th>
                </tr>
              </thead>
              <tbody>
                {langStats.map((row) => (
                  <tr key={row.code} className="border-b border-[#F1EDE6]">
                    <td className="py-2.5 pr-4 font-bold uppercase">{row.code}</td>
                    <td className="py-2.5 pr-4">{row.views}</td>
                    <td className="py-2.5 pr-4">{row.saves}</td>
                    <td className="py-2.5 pr-4 font-semibold text-[#146C78]">{row.savesPer1k}</td>
                    <td className="py-2.5 pr-4">{row.shares}</td>
                    <td className="py-2.5 pr-4 font-semibold text-[#C84B31]">{row.sharesPer1k}</td>
                    <td className="py-2.5">{row.comments}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="bg-white rounded-3xl border border-[#E5E0D8] p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-2 font-bold text-lg">
              <Filter className="w-5 h-5 text-[#C84B31]" />
              Curriculum Catalog ({filteredLessons.length} Lessons)
            </div>
            <div className="flex flex-wrap gap-2">
              <select
                value={langFilter}
                onChange={(e) => setLangFilter(e.target.value)}
                className="px-3 py-2 rounded-xl border border-[#E5E0D8] text-sm bg-[#FAF7F2]"
              >
                {LANGS.map((l) => (
                  <option key={l} value={l}>
                    Language: {l.toUpperCase()}
                  </option>
                ))}
              </select>
              <select
                value={moduleFilter}
                onChange={(e) => setModuleFilter(e.target.value)}
                className="px-3 py-2 rounded-xl border border-[#E5E0D8] text-sm bg-[#FAF7F2]"
              >
                <option value="all">All Modules</option>
                {"ABCDEFGHIJKLMN".split("").map((m) => (
                  <option key={m} value={m}>
                    Module {m}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="border-b border-[#E5E0D8] text-xs uppercase text-[#5C645E]">
                <tr>
                  <th className="py-2 pr-4">Lesson ID</th>
                  <th className="py-2 pr-4">Mod</th>
                  <th className="py-2 pr-4">Topic</th>
                  <th className="py-2 pr-4">Tamil Phrase</th>
                  <th className="py-2 pr-4">Transliteration</th>
                  <th className="py-2">Cached Packs</th>
                </tr>
              </thead>
              <tbody>
                {filteredLessons.map((l) => (
                  <tr key={l.lesson_id} className="border-b border-[#F1EDE6]">
                    <td className="py-2.5 pr-4 font-bold text-[#146C78]">{l.lesson_id}</td>
                    <td className="py-2.5 pr-4">{l.module}</td>
                    <td className="py-2.5 pr-4">{l.topic}</td>
                    <td className="py-2.5 pr-4 font-bold text-[#C84B31]">{l.tamil_phrase}</td>
                    <td className="py-2.5 pr-4 text-[#5C645E]">{l.transliteration}</td>
                    <td className="py-2.5 uppercase text-xs font-bold">
                      {l.localizations ? Object.keys(l.localizations).join(" • ") : "GEMINI ON-THE-FLY"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
