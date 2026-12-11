"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowLeft, CheckCircle2, BookOpen } from "lucide-react";

const WEEKS = [
  {
    week: "Week 1: Sounds, Greetings & Real Speech",
    topics: [
      "Spoken vs. Formal Tamil (Centamil) + Regional awareness",
      "Short vs. Long vowels & curled ழ (zha) pronunciation",
      "Natural greetings, introductions & essential daily replies",
    ],
  },
  {
    week: "Week 2: Politeness, Family & Daily Requests",
    topics: [
      "The -ங்க (-nga) politeness suffix & kinship terms (அண்ணா, அக்கா)",
      "Expressing wants (எனக்கு வேணும் / வேண்டாம்)",
      "Asking 'E-' questions & instant -ஆ (-aa) yes/no questions",
    ],
  },
  {
    week: "Week 3: Food, Shopping & Travel Survival",
    topics: [
      "Numbers 1–100, prices & polite market negotiation",
      "Ordering tea/food, customizing spice & asking for the bill",
      "Ride directions, distance & time expressions",
    ],
  },
  {
    week: "Week 4: Building Your Own Spoken Sentences",
    topics: [
      "SOV word order & spoken present/past/future contractions",
      "Connectors (அதனால, ஆனா, அப்புறம்) for full conversations",
      "Indian, Sri Lankan & Singapore/Malaysian spoken fluency bridges",
    ],
  },
];

export default function CoursesPage() {
  const [email, setEmail] = useState("");
  const [lang, setLang] = useState("en");
  const [joined, setJoined] = useState(false);

  async function joinWaitlist(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/subscribe", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, native_language: lang, course_waitlist: true }),
    });
    if (res.ok) {
      setJoined(true);
      setEmail("");
    }
  }

  return (
    <div className="min-h-screen bg-[#FAF7F2] text-[#161B18] p-6 sm:p-10">
      <div className="max-w-5xl mx-auto space-y-10">
        <Link href="/" className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#146C78]">
          <ArrowLeft className="w-4 h-4" /> Back to TamilBridge
        </Link>

        <div className="space-y-4">
          <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-[#146C78]">
            <BookOpen className="w-4 h-4" /> 30-Day Structured Beginner Program
          </div>
          <h1 className="text-3xl sm:text-5xl font-extrabold">
            30-Day Real Spoken Tamil Course
          </h1>
          <p className="text-lg text-[#5C645E] max-w-3xl">
            Step-by-step video lessons, native-language explanations (EN, MS, FR, DE, JP, KR, SI),
            audio drills, and printable worksheets—built for complete beginners who want real conversation,
            not textbook stiffness.
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-5">
          {WEEKS.map((w) => (
            <div key={w.week} className="bg-white rounded-3xl border border-[#E5E0D8] p-6 space-y-3">
              <h2 className="font-extrabold text-lg text-[#C84B31]">{w.week}</h2>
              <ul className="space-y-2 text-sm text-[#363D38]">
                {w.topics.map((t) => (
                  <li key={t} className="flex items-start gap-2">
                    <span className="text-[#146C78] font-bold">•</span>
                    <span>{t}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="bg-[#161B18] text-[#FAF7F2] rounded-3xl p-8 space-y-5">
          <h2 className="text-2xl font-extrabold">Join the Early Cohort Waitlist</h2>
          <p className="text-sm text-[#D4CFC7]">
            No false urgency or countdown timers—we are launching structured language editions based on
            learner feedback and early demand.
          </p>
          <form onSubmit={joinWaitlist} className="flex flex-wrap gap-3">
            <select
              value={lang}
              onChange={(e) => setLang(e.target.value)}
              className="px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white text-sm"
            >
              <option value="en" className="text-black">English</option>
              <option value="ms" className="text-black">Malay</option>
              <option value="fr" className="text-black">French</option>
              <option value="de" className="text-black">German</option>
              <option value="ja" className="text-black">Japanese</option>
              <option value="ko" className="text-black">Korean</option>
              <option value="si" className="text-black">Sinhala</option>
            </select>
            <input
              type="email"
              required
              placeholder="Your email address"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="flex-1 min-w-[220px] px-4 py-3 rounded-xl bg-white/10 border border-white/20 text-white placeholder:text-white/60 text-sm"
            />
            <button
              type="submit"
              className="px-6 py-3 rounded-xl bg-[#C84B31] hover:bg-[#b23f27] font-bold text-white text-sm cursor-pointer"
            >
              Notify Me at Launch
            </button>
          </form>
          {joined && (
            <div className="flex items-center gap-2 text-sm font-semibold text-[#E6A817]">
              <CheckCircle2 className="w-4 h-4" />
              <span>Added to waitlist! Meanwhile, grab the Free Starter PDF.</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
