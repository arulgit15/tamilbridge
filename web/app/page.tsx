"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Globe, BookOpen, PlayCircle, CheckCircle2, ArrowRight, BarChart3 } from "lucide-react";

const SAMPLE_CARDS = [
  {
    tag: "Greeting",
    textbook: "நலமாக இருக்கிறீர்களா? (Nalamāga irukkiṟīrgaḷā?)",
    spoken: "வணக்கம்! எப்படி இருக்கீங்க?",
    phonetic: "va-ṇak-kam! ep-pa-ḍi i-ruk-kīṅ-ga?",
    meaning: "Hello! How are you?",
    note: "In real speech, almost nobody uses stiff textbook 'nalamāga'. Say 'ep-pa-ḍi i-ruk-kīṅ-ga?' (or 'su-ga-maa?' in Sri Lankan Tamil).",
  },
  {
    tag: "Introductions",
    textbook: "எனது பெயர்... (Enadu peyar...)",
    spoken: "என் பேரு ... / உங்க பேரு என்ன?",
    phonetic: "en pē-ru ... / uṅ-ga pē-ru en-na?",
    meaning: "My name is ... / What is your name?",
    note: "'Peyar' softens to 'pē-ru' in everyday speech, and 'uṅ-ga' keeps your question polite.",
  },
  {
    tag: "Daily Replies",
    textbook: "ஆம் • இல்லை (Aam • Illai)",
    spoken: "ஆமா • இல்ல • சரி • தெரியாது",
    phonetic: "aa-maa (or ōm) • il-la • sa-ri • te-ri-yaa-du",
    meaning: "Yes • No • Okay • I don't know",
    note: "Tamil Nadu/Malaysia/Singapore use 'ஆமா' (aa-maa); Sri Lankan Tamil commonly uses 'ஓம்' (ōm) for Yes.",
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
  "L. Spoken vs Textbook",
  "M. Cultural Expressions",
  "N. Intermediate Practice",
];

export default function HomePage() {
  const [cardIdx, setCardIdx] = useState(0);
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [country, setCountry] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const active = SAMPLE_CARDS[cardIdx];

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
          country,
          challenge_enrolled: true,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setStatusMsg(data.error || "Could not submit.");
      } else {
        setStatusMsg("You're in! Check below for the starter guide & 7-day challenge.");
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
              <div className="text-xs text-[#5C645E]">@tamilbridge</div>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <Link href="/free-guide" className="text-sm font-semibold px-3 py-2 rounded-xl hover:bg-white transition">
              Starter Guide
            </Link>
            <Link href="/7-day-challenge" className="text-sm font-semibold px-3 py-2 rounded-xl hover:bg-white transition">
              7-Day Challenge
            </Link>
            <Link href="/courses" className="text-sm font-semibold px-3 py-2 rounded-xl hover:bg-white transition">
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
        <section className="max-w-6xl mx-auto px-6 py-14 grid lg:grid-cols-2 gap-10 items-center">
          <div className="space-y-6">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white border border-[#E5E0D8] text-xs font-bold text-[#146C78]">
              <Globe className="w-3.5 h-3.5" />
              ENGLISH → REAL SPOKEN TAMIL
            </div>
            <h1 className="text-4xl sm:text-5xl font-extrabold leading-tight text-[#161B18]">
              Sound like a native Tamil speaker,{" "}
              <span className="text-[#C84B31]">not a textbook.</span>
            </h1>
            <p className="text-lg text-[#5C645E] leading-relaxed">
              Practical everyday spoken Tamil taught clearly in plain English—with authentic Tamil script,
              syllable-by-syllable phonetics, and respectful Indian & Sri Lankan regional notes.
            </p>

            <div className="flex flex-wrap gap-2">
              {SAMPLE_CARDS.map((item, idx) => (
                <button
                  key={item.tag}
                  type="button"
                  onClick={() => setCardIdx(idx)}
                  className={`px-4 py-2 rounded-xl text-sm font-semibold border transition cursor-pointer ${
                    cardIdx === idx
                      ? "bg-[#146C78] text-white border-[#146C78]"
                      : "bg-white text-[#161B18] border-[#E5E0D8] hover:border-[#C84B31]"
                  }`}
                >
                  {item.tag}
                </button>
              ))}
            </div>
          </div>

          <div className="bg-white border-2 border-[#E5E0D8] border-l-8 border-l-[#C84B31] rounded-3xl p-8 shadow-sm space-y-5">
            <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-[#146C78]">
              <span>Spoken vs. Textbook</span>
              <span>{active.tag}</span>
            </div>
            <div className="text-sm text-[#B91C1C] bg-[#FEF2F2] px-4 py-2 rounded-xl line-through font-semibold">
              Textbook: {active.textbook}
            </div>
            <div className="text-3xl sm:text-4xl font-extrabold text-[#C84B31] leading-snug">
              {active.spoken}
            </div>
            <div className="text-base font-bold text-[#146C78]">{active.phonetic}</div>
            <div className="p-4 rounded-2xl bg-[#FAF7F2] border border-[#E5E0D8] space-y-1">
              <div className="text-xs font-bold text-[#5C645E] uppercase">Meaning</div>
              <div className="text-lg font-bold text-[#161B18]">{active.meaning}</div>
            </div>
            <p className="text-sm text-[#5C645E] leading-relaxed">{active.note}</p>
          </div>
        </section>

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

        <section className="max-w-4xl mx-auto px-6 py-16">
          <div className="bg-[#161B18] text-[#FAF7F2] rounded-3xl p-8 sm:p-10 space-y-6">
            <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#E6A817]">
              <PlayCircle className="w-4 h-4" />
              Free English-to-Tamil Starter Kit & 7-Day Challenge
            </div>
            <h2 className="text-3xl font-extrabold">
              Get the Free Spoken Tamil Starter PDF & Worksheets
            </h2>
            <p className="text-[#D4CFC7]">
              Includes our first 31 everyday spoken Tamil phrases, pronunciation cheat sheet, and printable
              practice worksheets.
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
                placeholder="Country (e.g., USA, UK, Singapore)"
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder:text-white/60"
              />
              <button
                type="submit"
                disabled={submitting}
                className="sm:col-span-3 inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-[#C84B31] hover:bg-[#b23f27] font-bold text-white transition cursor-pointer"
              >
                {submitting ? "Sending..." : "Get Free Starter PDF"}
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
