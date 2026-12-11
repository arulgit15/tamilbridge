"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Globe, BookOpen, PlayCircle, CheckCircle2, ArrowRight, BarChart3 } from "lucide-react";

const LANGUAGES = [
  {
    code: "en",
    label: "English",
    flag: "🌍",
    greeting: "Hello! How are you?",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "va-ṇak-kam! ep-pa-ḍi i-ruk-kīṅ-ga?",
    note: "Learn natural spoken Tamil used in everyday life—plus clear regional notes.",
  },
  {
    code: "ms",
    label: "Bahasa Melayu",
    flag: "🇲🇾",
    greeting: "Helo! Apa khabar?",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "va-ṇak-kam! ep-pa-ḍi i-ruk-kīṅ-ga?",
    note: "Belajar Bahasa Tamil perbualan harian dengan penerangan Bahasa Melayu yang mudah.",
  },
  {
    code: "fr",
    label: "Français",
    flag: "🇫🇷",
    greeting: "Bonjour ! Comment allez-vous ?",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "va-ṇak-kam! ép-pa-di i-rouk-kîn-ga?",
    note: "Apprenez le vrai tamoul oral expliqué clairement en français.",
  },
  {
    code: "de",
    label: "Deutsch",
    flag: "🇩🇪",
    greeting: "Hallo! Wie geht es Ihnen?",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "wa-nak-kam! ep-pa-di i-ruk-kiin-ga?",
    note: "Echtes gesprochenes Tamil für Anfänger – verständlich auf Deutsch erklärt.",
  },
  {
    code: "ja",
    label: "日本語",
    flag: "🇯🇵",
    greeting: "こんにちは！お元気ですか？",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "ワナッカム！エッパディ・イルッキーンガ？",
    note: "日常会話でそのまま使えるタミル語を日本語でわかりやすく解説。",
  },
  {
    code: "ko",
    label: "한국어",
    flag: "🇰🇷",
    greeting: "안녕하세요! 잘 지내세요?",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "와나깜! 에빠디 이룩끼잉가?",
    note: "실생활에서 바로 통하는 타밀어 회화를 한국어로 쉽게 배워보세요.",
  },
  {
    code: "si",
    label: "සිංහල",
    flag: "🇱🇰",
    greeting: "ආයුබෝවන්! කොහොමද?",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "වනක්කම්! එප්පඩි ඉරුක්කීංග?",
    note: "එදිනෙදා කතා කරන සැබෑ දෙමළ භාෂාව සිංහලෙන් පහසුවෙන් ඉගෙන ගන්න.",
  },
];

const MODULES = [
  "A. Alphabet & Sounds",
  "B. Essential Vocabulary",
  "C. Greetings & Intros",
  "D. Family & Friends",
  "E. Daily Conversations",
  "F. Food & Restaurants",
  "G. Shopping & Money",
  "H. Travel & Directions",
  "I. Numbers & Time",
  "J. Questions & Answers",
  "K. Verbs & Sentences",
  "L. Spoken vs Formal",
  "M. Cultural Expressions",
  "N. Intermediate Practice",
];

export default function HomePage() {
  const [selectedLang, setSelectedLang] = useState("en");
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [country, setCountry] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const active = LANGUAGES.find((l) => l.code === selectedLang) || LANGUAGES[0];

  async function handleSubscribe(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setStatusMsg(null);
    try {
      const res = await fetch("/api/subscribe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name,
          email,
          native_language: selectedLang,
          country,
          challenge_enrolled: true,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setStatusMsg(data.error || "Could not submit.");
      } else {
        setStatusMsg("You're in! Check your inbox for your 7-Language Beginner Tamil Starter Guide.");
        setEmail("");
      }
    } catch {
      setStatusMsg("Network error—please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen flex flex-col">
      <header className="border-b border-[#E5E0D8] bg-[#FAF7F2]/95 sticky top-0 z-20 backdrop-blur">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-[#C84B31] text-white font-bold text-lg">
              த
            </span>
            <div>
              <div className="font-extrabold tracking-tight text-lg text-[#161B18]">TAMILBRIDGE</div>
              <div className="text-xs text-[#5C645E]">@tamilbridge.global</div>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Link
              href="/free-guide"
              className="text-sm font-semibold px-3 py-2 rounded-xl hover:bg-white transition"
            >
              Free PDF
            </Link>
            <Link
              href="/7-day-challenge"
              className="text-sm font-semibold px-3 py-2 rounded-xl hover:bg-white transition"
            >
              7-Day Challenge
            </Link>
            <Link
              href="/courses"
              className="text-sm font-semibold px-3 py-2 rounded-xl hover:bg-white transition"
            >
              30-Day Course
            </Link>
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 text-sm font-semibold px-4 py-2 rounded-xl border border-[#E5E0D8] bg-white hover:border-[#146C78] transition"
            >
              <BarChart3 className="w-4 h-4 text-[#146C78]" />
              Operations & Analytics
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1">
        {/* Hero */}
        <section className="max-w-6xl mx-auto px-6 py-14 grid lg:grid-cols-2 gap-10 items-center">
          <div className="space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white border border-[#E5E0D8] text-xs font-bold text-[#146C78]">
              <Globe className="w-3.5 h-3.5" />
              7 LANGUAGES • 1 GLOBAL SPOKEN TAMIL PLATFORM
            </div>
            <h1 className="text-4xl sm:text-5xl font-extrabold leading-tight text-[#161B18]">
              Learn real spoken Tamil from your own language,{" "}
              <span className="text-[#C84B31]">wherever you live.</span>
            </h1>
            <p className="text-lg text-[#5C645E] leading-relaxed">
              Practical everyday Tamil taught naturally in English, Malay, French, German, Japanese,
              Korean, and Sinhala—with authentic Tamil script, clear phonetics, and respectful regional
              dialect notes.
            </p>

            {/* 7-Language Switcher */}
            <div className="flex flex-wrap gap-2">
              {LANGUAGES.map((lang) => (
                <button
                  key={lang.code}
                  type="button"
                  onClick={() => setSelectedLang(lang.code)}
                  className={`px-3.5 py-2 rounded-xl text-sm font-semibold border transition cursor-pointer ${
                    selectedLang === lang.code
                      ? "bg-[#146C78] text-white border-[#146C78]"
                      : "bg-white text-[#161B18] border-[#E5E0D8] hover:border-[#C84B31]"
                  }`}
                >
                  {lang.flag} {lang.label}
                </button>
              ))}
            </div>
          </div>

          {/* Interactive Sample Lesson Card */}
          <div className="bg-white border-2 border-[#E5E0D8] border-l-8 border-l-[#C84B31] rounded-3xl p-8 shadow-sm space-y-5">
            <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-[#146C78]">
              <span>Live Sample • MOD-C-001</span>
              <span>{active.flag} {active.label}</span>
            </div>
            <div className="text-3xl sm:text-4xl font-extrabold text-[#C84B31] leading-snug">
              {active.tamil}
            </div>
            <div className="text-base font-bold text-[#146C78]">{active.phonetic}</div>
            <div className="p-4 rounded-2xl bg-[#FAF7F2] border border-[#E5E0D8] space-y-1">
              <div className="text-xs font-bold text-[#5C645E] uppercase">Meaning</div>
              <div className="text-lg font-bold text-[#161B18]">{active.greeting}</div>
            </div>
            <p className="text-sm text-[#5C645E] leading-relaxed">{active.note}</p>
          </div>
        </section>

        {/* Curriculum Grid */}
        <section className="bg-white border-y border-[#E5E0D8] py-14">
          <div className="max-w-6xl mx-auto px-6 space-y-8">
            <div className="flex items-center gap-2 text-sm font-bold text-[#146C78] uppercase tracking-wider">
              <BookOpen className="w-4 h-4" />
              Structured Curriculum (Modules A–N)
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {MODULES.map((m) => (
                <div
                  key={m}
                  className="p-4 rounded-2xl bg-[#FAF7F2] border border-[#E5E0D8] font-semibold text-sm text-[#161B18]"
                >
                  {m}
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Lead Magnet Funnel */}
        <section className="max-w-4xl mx-auto px-6 py-16">
          <div className="bg-[#161B18] text-[#FAF7F2] rounded-3xl p-8 sm:p-10 space-y-6">
            <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#E6A817]">
              <PlayCircle className="w-4 h-4" />
              Free 7-Language Beginner PDF + 7-Day Challenge
            </div>
            <h2 className="text-3xl font-extrabold">
              Get the Free Spoken Tamil Starter Kit in {active.label}
            </h2>
            <p className="text-[#D4CFC7]">
              Includes our first 30 everyday spoken Tamil phrases, pronunciation cheat sheet, and the
              7-day beginner audio challenge.
            </p>

            <form onSubmit={handleSubscribe} className="grid sm:grid-cols-3 gap-3">
              <input
                type="text"
                placeholder="Your first name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder:text-white/60"
              />
              <input
                type="email"
                required
                placeholder="Your email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder:text-white/60"
              />
              <input
                type="text"
                placeholder="Country (e.g., Japan, Malaysia)"
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder:text-white/60"
              />
              <button
                type="submit"
                disabled={submitting}
                className="sm:col-span-3 inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-[#C84B31] hover:bg-[#b23f27] font-bold text-white transition cursor-pointer"
              >
                {submitting ? "Sending..." : "Send My Free Starter PDF"}
                <ArrowRight className="w-4 h-4" />
              </button>
            </form>

            {statusMsg && (
              <div className="flex items-center gap-2 text-sm text-[#E6A817] font-semibold">
                <CheckCircle2 className="w-4 h-4 shrink-0" />
                <span>{statusMsg}</span>
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}
