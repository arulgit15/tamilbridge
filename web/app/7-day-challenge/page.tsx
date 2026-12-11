"use client";

import React, { useState } from "react";
import Link from "next/link";
import { ArrowLeft, CheckCircle2, Circle, Download } from "lucide-react";

const CHALLENGE_DAYS = [
  {
    day: 1,
    title: "Warm Greetings & Care",
    tamil: "வணக்கம்! எப்படி இருக்கீங்க? • நல்லா இருக்கேன்",
    phonetic: "va-ṇak-kam! ep-pa-ḍi i-ruk-kīṅ-ga? • nal-laa i-ruk-kēn",
    task: "Say the greeting aloud 5 times. Note Sri Lankan Tamil: சுகமா இருக்கிறீங்களா?",
  },
  {
    day: 2,
    title: "Vowel Length & ழ (zha)",
    tamil: "படம் vs பாடம் • தமிழ் • பழம்",
    phonetic: "pa-ḍam (movie) vs paa-dam (lesson) • ta-miḻ • pa-ḻam",
    task: "Hold long 'aa' twice as long; curl tongue tip back gently on ழ without touching palate.",
  },
  {
    day: 3,
    title: "Introductions & Core Replies",
    tamil: "என் பேரு... • உங்க பேரு என்ன? • ஆமா / ஓம் • இல்ல • சரி",
    phonetic: "en pē-ru... • uṅ-ga pē-ru en-na? • aa-maa / ōm • il-la • sa-ri",
    task: "Write a 2-line self-introduction and answer 3 yes/no prompts.",
  },
  {
    day: 4,
    title: "Polite Suffix -ங்க & 'Have You Eaten?'",
    tamil: "சாப்பிட்டீங்களா? • வாங்க • கொடுங்க",
    phonetic: "saap-piṭ-ṭīṅ-ga-ḷaa? • vaaṅ-ga • ko-ḍuṅ-ga",
    task: "Add polite '-ங்க' (-nga) to 3 verbs out loud.",
  },
  {
    day: 5,
    title: "Café & Spice Preferences",
    tamil: "ஒரு டீ கொடுங்க • காரம் கம்மியா போடுங்க",
    phonetic: "o-ru ṭī ko-ḍuṅ-ga • kaa-ram kam-mi-yaa pō-ḍuṅ-ga",
    task: "Roleplay ordering tea and requesting mild spice.",
  },
  {
    day: 6,
    title: "Shopping & Ride Directions",
    tamil: "இது எவ்வளவு? • இங்க நிறுத்துங்க • நேரா போங்க",
    phonetic: "i-du ev-va-ḷa-vu? • iṅ-ga ni-ṟut-tuṅ-ga • nē-raa pōṅ-ga",
    task: "Practice asking price and giving 2 ride directions.",
  },
  {
    day: 7,
    title: "Full Mini Café Conversation",
    tamil: "வணக்கம்! ஒரு காபி கொடுங்க. இது எவ்வளவு?",
    phonetic: "va-ṇak-kam! o-ru coffee ko-ḍuṅ-ga. i-du ev-va-ḷa-vu?",
    task: "Complete the printable 7-Day Practice Worksheet without looking at the key.",
  },
];

export default function ChallengePage() {
  const [completed, setCompleted] = useState<number[]>([]);

  function toggleDay(day: number) {
    setCompleted((prev) => (prev.includes(day) ? prev.filter((d) => d !== day) : [...prev, day]));
  }

  return (
    <div className="min-h-screen bg-[#FAF7F2] text-[#161B18] p-6 sm:p-10">
      <div className="max-w-4xl mx-auto space-y-8">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <Link href="/" className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#146C78]">
            <ArrowLeft className="w-4 h-4" /> Back to TamilBridge
          </Link>
          <a
            href="/downloads/tamilbridge-7-day-worksheets.pdf"
            download
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-[#146C78] text-white text-sm font-bold"
          >
            <Download className="w-4 h-4" /> Printable Worksheets (PDF)
          </a>
        </div>

        <div className="space-y-2">
          <h1 className="text-3xl sm:text-4xl font-extrabold">7-Day Spoken Tamil Beginner Challenge</h1>
          <p className="text-[#5C645E]">
            Progress: <span className="font-bold text-[#C84B31]">{completed.length} / 7 days</span> completed
          </p>
        </div>

        <div className="space-y-4">
          {CHALLENGE_DAYS.map((item) => {
            const done = completed.includes(item.day);
            return (
              <div
                key={item.day}
                onClick={() => toggleDay(item.day)}
                className={`p-6 rounded-2xl border-2 transition cursor-pointer bg-white ${
                  done ? "border-[#146C78]" : "border-[#E5E0D8] hover:border-[#C84B31]"
                }`}
              >
                <div className="flex items-start justify-between gap-4">
                  <div className="space-y-2">
                    <div className="text-xs font-bold uppercase tracking-wider text-[#146C78]">
                      Day {item.day} • {item.title}
                    </div>
                    <div className="text-2xl font-extrabold text-[#C84B31]">{item.tamil}</div>
                    <div className="text-sm font-semibold text-[#146C78]">{item.phonetic}</div>
                    <div className="text-sm text-[#5C645E]">{item.task}</div>
                  </div>
                  {done ? (
                    <CheckCircle2 className="w-6 h-6 text-[#146C78] shrink-0" />
                  ) : (
                    <Circle className="w-6 h-6 text-[#D4CFC7] shrink-0" />
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
