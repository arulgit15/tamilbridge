"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowLeft, Download, CheckCircle2, FileText } from "lucide-react";

const LANG_OPTIONS = [
  { code: "en", label: "English" },
  { code: "ms", label: "Bahasa Melayu" },
  { code: "fr", label: "Français" },
  { code: "de", label: "Deutsch" },
  { code: "ja", label: "日本語" },
  { code: "ko", label: "한국어" },
  { code: "si", label: "සිංහල" },
];

export default function FreeGuidePage() {
  const [lang, setLang] = useState("en");
  const [email, setEmail] = useState("");
  const [country, setCountry] = useState("");
  const [unlocked, setUnlocked] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  async function handleUnlock(e: React.FormEvent) {
    e.preventDefault();
    setMsg(null);
    const res = await fetch("/api/subscribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, native_language: lang, country }),
    });
    const data = await res.json();
    if (!res.ok) {
      setMsg(data.error || "Could not unlock guide.");
      return;
    }
    setUnlocked(true);
    setMsg("Unlocked! Download both PDFs below.");
  }

  return (
    <div className="min-h-screen bg-[#FAF7F2] text-[#161B18] p-6 sm:p-10">
      <div className="max-w-3xl mx-auto space-y-8">
        <Link href="/" className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#146C78]">
          <ArrowLeft className="w-4 h-4" /> Back to TamilBridge
        </Link>

        <div className="bg-white border-2 border-[#E5E0D8] border-l-8 border-l-[#C84B31] rounded-3xl p-8 space-y-6">
          <div className="text-xs font-bold uppercase tracking-wider text-[#146C78]">
            Free Beginner Resource • 7 Languages
          </div>
          <h1 className="text-3xl sm:text-4xl font-extrabold">
            Free 7-Language Spoken Tamil Starter PDF & Worksheets
          </h1>
          <p className="text-[#5C645E] leading-relaxed">
            Includes 31 foundational spoken Tamil phrases with authentic Tamil script, clear phonetics,
            Indian & Sri Lankan regional notes, plus printable beginner practice worksheets with answer keys.
          </p>

          <form onSubmit={handleUnlock} className="space-y-4">
            <div className="grid sm:grid-cols-3 gap-3">
              <select
                value={lang}
                onChange={(e) => setLang(e.target.value)}
                className="px-4 py-3 rounded-xl border border-[#E5E0D8] bg-[#FAF7F2] text-sm font-semibold"
              >
                {LANG_OPTIONS.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.label}
                  </option>
                ))}
              </select>
              <input
                type="email"
                required
                placeholder="Your email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="px-4 py-3 rounded-xl border border-[#E5E0D8] bg-[#FAF7F2] text-sm"
              />
              <input
                type="text"
                placeholder="Country (optional)"
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="px-4 py-3 rounded-xl border border-[#E5E0D8] bg-[#FAF7F2] text-sm"
              />
            </div>
            <button
              type="submit"
              className="w-full py-3.5 rounded-xl bg-[#C84B31] hover:bg-[#b23f27] text-white font-bold transition cursor-pointer"
            >
              Unlock Instant PDF Downloads
            </button>
          </form>

          {msg && (
            <div className="flex items-center gap-2 text-sm font-semibold text-[#146C78]">
              <CheckCircle2 className="w-4 h-4" />
              <span>{msg}</span>
            </div>
          )}

          {unlocked && (
            <div className="grid sm:grid-cols-2 gap-4 pt-2">
              <a
                href="/downloads/tamilbridge-7-language-starter-guide.pdf"
                download
                className="flex items-center justify-center gap-2 p-4 rounded-2xl bg-[#146C78] text-white font-bold hover:opacity-95"
              >
                <Download className="w-4 h-4" />
                31-Phrase Starter Guide (PDF)
              </a>
              <a
                href="/downloads/tamilbridge-7-day-worksheets.pdf"
                download
                className="flex items-center justify-center gap-2 p-4 rounded-2xl bg-[#161B18] text-white font-bold hover:opacity-95"
              >
                <FileText className="w-4 h-4" />
                7-Day Worksheets + Key (PDF)
              </a>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
