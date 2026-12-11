# Operating Budget, Monetization Strategy & 90-Day Execution Roadmap

> **Financial Honesty Rule:** All revenue scenarios, conversion rates, and break-even numbers below are **planning hypotheses**, not promised income. Platform monetization depends strictly on official Meta eligibility rules and actual audience performance.

---

## 1. Estimated Monthly Operating Budget (Lean Free-Tier vs. Scaled Stack)

### Phase 1–2 Lean Automated Stack (`$0 – $15 / month`)
| Component | Tool | Monthly Cost | Notes |
|---|---|---|---|
| **LLM Script, Localization & QA** | Google Gemini API (Free Tier) | **$0** | Rate-limited per minute/day; spacing 5 cron jobs across IST day keeps usage inside free tier. |
| **Voice-Over & Pronunciation Audio** | Python `edge-tts` + FFmpeg | **$0** | Supports Tamil (`ta-IN`) + EN, MS, FR, DE, JA, KO, SI neural voices locally in CI. |
| **Video & Carousel Rendering** | Playwright Chromium + Pillow + FFmpeg | **$0** | Runs inside GitHub Actions (`ubuntu-latest` public repo = unlimited; private repo = 2,000 free mins/mo). |
| **Automation Scheduler** | GitHub Actions Cron + Google Apps Script | **$0** | 5 daily runs × ~2 min/run = ~300 mins/mo (well inside 2,000 free private-repo minutes). |
| **Database & Media Hosting** | Supabase Free Tier + Vercel/Netlify Free Tier | **$0** | 500MB DB + 1GB Storage (auto-prune or rotate old rendered MP4s after 30 days to stay free). |
| **Optional Domain Name** | `.com` / `.org` domain | **~$1/mo** (~$12/yr) | Recommended once launching PDF lead magnet & landing page. |
| **Total Lean MVP Cost** | | **~$0 – $1/mo** | Zero SaaS lock-in. |

### Scaled Growth Stack (Months 4+, Optional Upgrades)
| Component | Upgrade Option | Est. Cost | When to Upgrade |
|---|---|---|---|
| **Native Studio Voice / Cloning** | ElevenLabs / Google Cloud TTS | $11–$22/mo | Once top 2–3 winning languages are proven at Day 60–90 |
| **Email Marketing & PDF Delivery** | Resend / Brevo / ConvertKit | $0–$29/mo | When subscriber list passes 1,000+ learners |
| **Human Native Proofreading** | Freelance Tamil/native editors (per pack) | $50–$150/mo | Before launching paid courses & downloadable PDF packs |
| **Supabase Pro** | More storage/egress | $25/mo | When video archive + web traffic exceed free tier |

---

## 2. Monetization Strategy & Break-Even Hypotheses

### Learner Conversion Funnel
`IG/FB Reel or Carousel` → `Profile / Bio Link` → `Free 7-Language Beginner Tamil PDF` → `Email 7-Day Challenge Sequence` → `Paid Starter Pack ($9–$19)` → `30-Day Spoken Tamil Course ($49–$79)` → `Live Group Cohort / Membership ($19–$29/mo)`

### Product Ladder (Hypotheses to Validate)
1. **Tier 0 (Lead Magnet — Free):** *7-Language Spoken Tamil Starter PDF + Audio Links*
2. **Tier 1 (Impulse Digital Product — $12–$19):** *300 Everyday Spoken Tamil Phrases + Audio Pack* (localized per winning language)
3. **Tier 2 (Core Self-Paced Course — $49–$79):** *30-Day Real Spoken Tamil Course* (Modules A–L + worksheets + audio drills)
4. **Tier 3 (Recurring / High-Touch — $19/mo or $149 Cohort):** *Weekly Spoken Practice Club / Live Small-Group Classes*
5. **Tier 4 (Partnerships & Expansion):** YouTube Shorts/long-form repurposing (once winning languages are clear), vetted language-app/book affiliates, and educational sponsorships.

### Break-Even Math (Purely Hypothetical Scenarios)
- **Lean Stack ($1/mo domain + $0 SaaS):** Break-even = **1 digital pack sale ($15)** covers a full year of infrastructure.
- **Scaled Stack (~$120/mo with human review + email + TTS):**
  - At **$15** digital pack price (net ~$14 after payment fees): **~9 sales/month** to break even.
  - At **$59** structured course price (net ~$55): **~3 course sales/month** to break even.
  - *Example traffic sensitivity:* If 1,000 monthly bio link clicks convert at 20% to free PDF (200 email subscribers) and 3% of subscribers buy a $15–$59 product (6 buyers), gross revenue = **$90–$354/mo** (unverified hypothesis; actual conversion must be measured in Phase 4).

### Meta Monetization Eligibility Checklist (Verify Before Assuming Platform Income)
Do **not** budget Meta creator payouts into Year-1 operating math until verified directly in Meta Business Suite / Professional Dashboard:
- **Country Availability:** Verify your payout entity's country is eligible for Instagram Bonuses/Gifts/Subscriptions and Facebook In-Stream/Performance Bonuses.
- **Originality Requirement:** Meta explicitly demonetizes recycled, watermarked, or overly templated slideshow spam. Varying scripts, custom audio, and genuine educational narration are mandatory.
- **Language Support:** Confirm supported payout languages for automated ad-placement features, and treat Meta creator payouts strictly as upside—**direct educational products are the primary revenue engine**.

---

## 3. 90-Day Execution Roadmap

| Phase | Days | Core Milestones | Exit Gate |
|---|---|---|---|
| **Phase 1: Foundation** | Days 1–14 | New repo setup; 7-market research; **TamilBridge** brand kit; Modules A–N curriculum; 30-day calendar; first 5 lessons in 7 languages; Supabase schema; automated Gemini + Strict QA + Chromium/FFmpeg Reel & Carousel renderer + local dry-run test. | Local dry-run generates clean 9:16 MP4 + Carousel PNGs across Tamil/CJK/Sinhala + QA passes. |
| **Phase 2: Production & Funnel** | Days 15–30 | Expand to 30 master lessons × 7 languages; generate Free 7-Language Beginner PDF & worksheets; deploy Next.js landing/PDF funnel + Monitoring Dashboard; wire Supabase Storage + Google Apps Script alert sheet. | All 30 lessons queued; web funnel live; Meta Graph API test post verified. |
| **Phase 3: Controlled Launch** | Days 31–60 | Publish Week 1 ramp (2/day) → Week 2 (3/day) → Week 3+ (5/day: 3 Reels + 2 Carousels); sync daily Meta Insights; monitor upload health, comment questions, and country/language splits. | Consistent publishing log + 30 days of clean country/language analytics. |
| **Phase 4: Optimization & Product Pilot** | Days 61–90 | Run Day-60 & Day-90 audience scorecard (saves/1k, shares/1k, watch time, PDF downloads); double down on top 2–3 responsive languages; launch paid starter phrase pack to email list. | Winning markets identified from real data + first paid product live. |
