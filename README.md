<div align="center">

# Korean Humanization Protocol

**An empirically reverse-engineered Korean stylometric & discourse specification (v3.3), 5-profile genre router, and zero-dependency Python Korean orthography & AI-detectability audit suite.**

[![Protocol](https://img.shields.io/badge/Protocol-v3.3%20%7C%20159%20Lines-0f766e?style=for-the-badge)](./KOREAN_HUMANIZATION_PROTOCOL.md)
[![Live Detectors](https://img.shields.io/badge/Live%20Detectors-Scribbr%20v6.2.1%20%7C%20TeXray%20v5.1-0891b2?style=for-the-badge)](./benchmarks/LIVE_PLATFORM_AND_EDGECASE_LOG.md)
[![Live Spellcheck](https://img.shields.io/badge/Daum%20Spellcheck-8%2F8%20Zero%20%EC%A0%9C47%ED%95%AD%20Errors-16a34a?style=for-the-badge)](./benchmarks/v3_verification_report.md)
[![Cold-Start Blind](https://img.shields.io/badge/Blind%20Tested-4%20Model%20Families%20%7C%205%20Edge%20Cases-2563eb?style=for-the-badge)](./RESEARCH_AND_BENCHMARKS.md)
[![Audit CLI](https://img.shields.io/badge/Audit%20Engine-Pure%20Python%203%20(v2.2)-4f46e5?style=for-the-badge)](./scripts/korean_stylometry_audit.py)
[![License: MIT](https://img.shields.io/badge/License-MIT-d97706?style=for-the-badge)](./LICENSE)

*Plug-and-play system specification verified blind across Claude, Gemini, and DeepSeek — zero Unicode hacks, zero homoglyphs, zero deliberate typos, zero CJK script bleed.*

</div>

---

> [!IMPORTANT]
> **Positioning & Trade-Offs (Read First): Detector-Targeted Generation vs. Human Polishing**
>
> This protocol is built **primarily for adversarial AI-detector evasion** via **from-scratch generation** or **full structural rewrites** (completely dismantling and rebuilding sentence/paragraph skeletons) — it is **NOT** a gentle copy-editor or readability polisher for preserving your own draft's voice.
>
> - **Where it helps human readability:** Stripping translationese (`번역투`), English-calque commas (`그러나,`), redundant `-시키다`, `~할 수 있다` hedging, and fixing `한글 맞춤법 제47항` spacing (`8/8` zero errors on Daum Spellchecker) genuinely reduces stiff "AI flavor."
> - **Where hard rules can feel unnatural to human readers:** Because many constraints are aggressively tuned to break detector statistics — **Top-3 canonical angle ban**, **max 2 consecutive `-습니다/-니다`**, mandatory **`10–22ch` / `14–25ch` short sentences per paragraph**, banning conventional `B2` greetings/apologies and `B1` pledge closers, disproportionate `A1` focus on one minor scene, and dispersed focal markers (`정작/막상/조차`) — over-literal execution can make the prose feel **blunt, unconventional, overly stylized, or slightly awkward** to conservative Korean readers, especially in formal `B1`/`B2` contexts.
> - **When NOT to use this:** Do **not** feed a well-written human draft into this protocol expecting light grammar/tone smoothing; its rewrite mode intentionally discards the original structure (`4-gram Jaccard` divergence `0.86–0.88`).

---

## Table of Contents

- [Why Naive Korean "Humanization" Fails](#why-naive-korean-humanization-fails)
- [Iterative Evolution (v1.0 → v3.3)](#iterative-evolution-v10--v33)
- [Architecture & Two-Stage Execution Gate](#architecture--two-stage-execution-gate)
- [Five Orthogonal Genre Sub-Profiles](#five-orthogonal-genre-sub-profiles)
- [Empirical Verification & Live Platform Benchmarks](#empirical-verification--live-platform-benchmarks)
  - [1. Live Third-Party AI Detectors (Scribbr v6.2.1 & TeXray v5.1)](#1-live-third-party-ai-detectors-scribbr-v621--texray-v51)
  - [2. Live Official Daum Korean Spellchecker (8/8 Formal Texts)](#2-live-official-daum-korean-spellchecker-88-formal-texts)
  - [3. Four-Model Cold-Start Blind Test (25 Texts) & v3.1 Regression](#3-four-model-cold-start-blind-test-25-texts--v31-regression)
  - [4. Five-Scenario Edge-Case Stress Tests (E1–E5) & DeepSeek Reasoning Note](#4-five-scenario-edge-case-stress-tests-e1e5--deepseek-reasoning-note)
- [Quick Start](#quick-start)
- [Repository Map & Archived Test Logs](#repository-map--archived-test-logs)
- [Integrity Policy, Caveats & Open Frontier](#integrity-policy-caveats--open-frontier)

---

## Why Naive Korean "Humanization" Fails

Generic prompts like *"write naturally in Korean"* or *"vary sentence lengths"* consistently fail against modern Korean AI detectors for three empirically verified reasons:

1. **Multi-Layer Korean Detection (Surface + Morphosyntax + Discourse):**
   Korean detectors combine **300–400 character block-level NLU windows** (Muhayu **GPT Killer / Copykiller**), **English-calque punctuation & spacing classifiers** (**KatFishNet**, ACL 2025), **5-tier agglutinative linguistic probes** covering `Josa` entropy, `Eomi` diversity, and pragmatic focal markers (**KoLingProbe**, 2026), and **neural perplexity + anti-humanizer classifiers** (**Scribbr/QuillBot Korean Beta**, **TeXray**, **Sapling**, **Pangram**, **GPTZero**). Fixing only synonyms or commas leaves block-level rhythm and discourse progression untouched.
2. **The U-Shaped "Over-Stylization & Fake-Casual Rebound":**
   During ablation testing on live neural detectors, naive casual prompting (`솔직히` openers, `~랄까`, `ㅋㅋ` pasted onto summary prose) scored **`98.6% AI`**, and aggressive copywriter staccato fragments (`CV 0.636`) rebounded to **`98.9% AI`** — worse than unmodified AI (`89.1%`). Similarly, clustering too many "humanizer" stance frames (`-셈이다`, `-마련이다`, `-법이다`) in one essay triggered **TeXray's `HUM` (anti-humanizer) axis at `52/100`**.
3. **The `합쇼체` Uniformity Trap & Prompt-Bloat Decay:**
   ChatGPT's default Korean voice is uniform-length `합쇼체` (`CV ~0.22–0.31`) wrapped in boilerplate openers/closers (`~시절 ~반복됐습니다`, `입사 후 ~하겠습니다`, `불편을 드리게 된 점 사과드립니다`). Meanwhile, bloated 300+ line prompts suffer from multi-constraint instruction decay, example-prop leakage, and cross-genre contamination (e.g., injecting casual anecdotes or `-더라` into academic term papers).

**[`KOREAN_HUMANIZATION_PROTOCOL.md`](./KOREAN_HUMANIZATION_PROTOCOL.md) (v3.3)** solves all three problems inside a **lean, leak-free 159-line specification** grounded in verified `국립국어원 한글 맞춤법` orthography and backed by complete multi-model blind and live-detector logs.

---

## Iterative Evolution (v1.0 → v3.3)

Every major revision was driven by a concrete empirical failure caught during blind red-teaming or live detector runs (full forensics in [`RESEARCH_AND_BENCHMARKS.md`](./RESEARCH_AND_BENCHMARKS.md)):

| Version | Triggering Empirical Failure | Architectural Fix Shipped | Verified Impact |
| :---: | :--- | :--- | :--- |
| **v1.0 → v2.0** | Fake-casual (`98.6% AI`) & staccato (`98.9% AI`) rebounds on Sapling; 1-pass prose flattened on middle blocks | Top-3 canonical angle ban, oral-to-written 75–80% transmutation, per-paragraph burstiness | First organic breakthrough (`S12 = 1% AI` on grounded personal recall) |
| **v3.0** | v2.0 was bloated (311 lines / 44.6 KB), cited false `제48항`, caused `*생각해보면/*대필해주고` spellcheck errors, leaked example props, and blended genres | Cut to **~155 lines**; split into **5 orthogonal sub-profiles (`A1–C`)**; fixed `한글 맞춤법 제47항` & bound-noun spacing; moved long examples out; Two-Stage Silent Gate | **0/20** prop leaks, **0/20** `제47항` errors, **-56% to -91%** local risk across 4 cold-start models |
| **v3.1** | `4/4` blind models echoed Section 3 inline cue phrases; DeepSeek `A1` mixed `제가`+`해라체` & fabricated scenes; DeepSeek `B2` leaked backticks; Helium used `<=12ch` `A2` punches | Widened Zero-Echo to Sections 1–5; pronoun-register concord lock; factual fidelity & backtick bans; CJK script-bleed guard (`漢字/かな`) | **8/8 (100%)** zero `제47항` errors on live **Daum Spellchecker**; Scribbr `A1` `89%→0%`, `A2` `79%→0%` |
| **v3.2** | Live Round 1 showed TeXray `HUM 52` on clustered `A2` predicates; `E1` rewrites invented unstated steps; `E3` pre-hire invented insider workflows; `E4` had heavy passive reportese | **Anti-Cluster Cap** (`<=1–2` stance frames/800ch, domain-native verbs); **Closed-World Fact-Lock** & **Pre-Hire Boundary**; max-1 passive `~되었다/~됐습니다` per paragraph; `음슴체` spoken-connector chaining | TeXray `A2` **`37→13/100`** (`HUM 52→15`); `E1` **`0`** invented steps (`TeXray 72→42`); `E4` passives **`5→1`** |
| **v3.3** *(Current)* | Live Round 2 showed flat-`CV` `합쇼체` (`B1` `60%`, `B2` `92%` w/ `사과드립니다`) still caught by Scribbr `v6.2.1` | **`B1` Burstiness Floor** (`10–22ch` crisp polite pivots + everyday verbs + `-거든요/-겁니다/-더군요/-지요`); **`B2` full apology-boilerplate ban**, `14–25ch` short sentence rule, **Peer (`합쇼체+해요체`) vs. Executive** sub-register | `DIAG-B1-HIGHBURST`: Scribbr **`92%→0% AI`**, TeXray **`50→22/100`**; `DIAG-B2-WORKPLACE`: TeXray **`26→15/100`**, Scribbr `92%→59%` |

---

## Architecture & Two-Stage Execution Gate

| Detection Layer | Representative Systems | Signals Targeted | v3.3 Protocol Countermeasure |
| :--- | :--- | :--- | :--- |
| **1. Block-Level NLU Windows** | Muhayu **GPT Killer** / Copykiller | Independent ~300–400ch paragraph scoring; late-paragraph decay | Per-paragraph short (`15–28ch`) + long (`55–85ch`) contrast; explicit P4+ endurance audit; visible paragraph asymmetry |
| **2. Surface & Orthography** | **KatFishNet** (ACL 2025), Daum / Nara Speller | English-calque commas (`그러나,`), hyper-regular spacing, illegal `-하다` closures | Comma cap (`< 0.8/100ch`), `제47항` legal single-root auxiliary variance (`읽어 보다/읽어보다`), strict `0` spellcheck errors in `A1–B2` |
| **3. 5-Tier Agglutinative Linguistics** | **KoLingProbe** (2026), **TeXray v5.1** | Low `Josa` entropy, monotonous `-습니다/-니다`, passive reportese, `HUM` over-clustering | Dispersed focal markers (`2–3/800ch`), max-2 `-습니다/-니다` cap, active-verb metrics (`<=1` passive/para), pro-drop topic chaining |
| **4. Neural Perplexity & Framing** | **Scribbr v6.2.1**, **Sapling**, **Pangram**, **GPTZero**, **Turnitin** | Top-1 textbook outlines, SparkNotes prefaces, literary bows, HR/apology templates, staccato spam | **Top-3 Angle Ban**, expository & literary-bow bans, Closed-World Fact-Lock, `0` fragments in `A2/B1/B2` (`<=1/500ch` in `A1/C`) |

```mermaid
flowchart LR
    A["Stage 1: Silent Pre-Draft Setup<br/>Lock ONE Profile (A1/A2/B1/B2/C)<br/>Detect From-Scratch vs. Fact-Lock Rewrite<br/>Ban Top-3 Canonical Angles<br/>Pick 1 Verifiable Domain Anchor"] --> B["One-Pass Linear Korean Draft<br/>Per-Block Short + Long Contrast<br/>Implicit Subject Chaining (주어 생략)<br/>Active Domain Verbs & Zero Scaffolding"]
    B --> C["Stage 2: Silent Post-Draft Scrub<br/>P4+ Decay & Burstiness Floor Check<br/>Max-2 -습니다/-니다 & Anti-Cluster Cap<br/>Fact-Lock, 제47항, Concord & CJK Check"]
    C --> D["Clean Native Korean Output<br/>(Zero Metadata / Zero Commentary)"]
```

---

## Five Orthogonal Genre Sub-Profiles

Hard cross-genre contamination bans ensure academic term papers never inherit book-report tangents and workplace emails never inherit cover-letter story arcs:

| Profile | Target Genres | Register & Core Structural Controls |
| :---: | :--- | :--- |
| **`A1`** | Book Reports & Personal Essays (`독후감 / 감상문 / 개인 에세이`) | Spoken-transmuted `해라체` (`나/내가` only, zero `제가/저는`); **40–50%** length on 1 verifiable minor scene; 1–2 organic `-니까./-더라./-셈이다.`; low-key unresolved concrete close (zero moralizing or emotional bows) |
| **`A2`** | Academic Essays & Term Reports (`학술 에세이 / 전공 리포트 / 논술`) | Pure objective analytical `해라체` (zero 1st-person pronouns, zero personal anecdotes, zero `-더라/-거든`, zero fragments or `<=12ch` punches); narrow structural mechanism + explicit boundary condition; fresh domain-specific active verbs (`<=1–2` stance frames/800ch) |
| **`B1`** | Narrative Cover Letters (`자기소개서`) | Polite `합쇼체` with **max 2 consecutive `-습니다`** broken by `-더군요/-지요/-죠/-거든요/-겁니다`; **Burstiness Floor** (`10–22ch` crisp polite sentence per paragraph); direct artifact/discrepancy opener; present-tense work-habit closer (zero `"입사 후 ~하겠습니다"` pledges); Closed-World Fact-Lock on rewrites & Pre-Hire Boundary |
| **`B2`** | Business Emails & Workplace Notes (`비즈니스 이메일 / 실무 보고·공지`) | Colleague-style folded opener (no stiff `안녕하세요. ~입니다.` template; full customer-center apology ban incl. `사과드립니다`/`양해 부탁`); point-first update + workaround; `14–25ch` short sentence per paragraph; max-2 `-니다`; active-verb metrics (`<=1` passive `~됐습니다`/para); **Peer (`합쇼체+해요체`)** vs. **Executive (`순수 합쇼체`)**; zero backticks |
| **`C`** | Casual Blogs, Reviews & Community (`일상글 / 블로그 / 커뮤니티`) | Conversational `해요체` or requested `반말/음슴체`; lived associative order (context → sensory friction → candid takeaway); natural particle ellipsis; zero `장점/단점` listicles or `솔직히`/`ㅋㅋ` wallpaper; in `음슴체`, spoken-connector chaining (`-길래/-더니/-는데/-다가`) + varied stems (`-함/-됨/-임/-남/-봄`) |

---

## Empirical Verification & Live Platform Benchmarks

All raw corpora, automated audit JSONs, native Korean forensic grades, and platform transcripts are permanently archived in [`benchmarks/`](./benchmarks/). Nothing is cherry-picked: calibration controls, rebounds, gated sites, and remaining open frontiers are reported transparently.

### 1. Live Third-Party AI Detectors (`Scribbr Korean Beta v6.2.1` & `TeXray v5.1`)

Full sample-by-sample rounds (24+ live submissions across Rounds 1–3) and historical Sapling/GPTZero ablations are archived in [`benchmarks/LIVE_PLATFORM_AND_EDGECASE_LOG.md`](./benchmarks/LIVE_PLATFORM_AND_EDGECASE_LOG.md).

- **Calibration Controls:** Authentic human Korean (`CAL-1` 1936 Yi Sang prose) scored **`0% AI`** on Scribbr `v6.2.1` and **`17/100`** on TeXray `v5.1` (`1.1% AI` on historical Sapling). Unmodified AI baselines (`CAL-2`) scored **`79%–92% AI`** on Scribbr `v6.2.1` (`89.1%–99.8%` on historical Sapling, `100%` on GPTZero).

| Genre / Benchmark Scenario | Scribbr `v6.2.1` (`% AI`)<br/>Baseline → Protocol | TeXray `v5.1` (`/100`, lower = human)<br/>Baseline / Prior → Protocol | Key Forensic Takeaway |
| :--- | :---: | :---: | :--- |
| **`A1` Book Report** (`소년이 온다`, v3.1) | `89%` → **`0%`** (`-89 pp`) | — | Full neutralization (100% Human) |
| **`A2` Academic Essay** (`지방 소멸`, v3.1 → v3.2) | `79%` → **`0%`** (`-79 pp`) | v3.1 `37` (`HUM 52`) → **`13`** (`HUM 15`, `0/11` sents) | v3.2 Anti-Cluster rule cured the humanizer tell (scored lower than 1936 human control) |
| **`E2` 1,800ch Long-Form Academic** (5 paras, v3.1) | `88%` → **`31%`** (`-57 pp`; P4–P5 **`0%`**) | `27` → **`17`** (`PPX 36`, `HUM 15`) | Late-paragraph endurance holds across 1,777 chars |
| **`B1` Cover Letter** (v3.1 → v3.2 → **v3.3 basis**) | `92%` → `61%` → `60%` → **`0%`** (`-92 pp`) | `50` → **`22`** (`HUM 15`, `0/11` sents) | `DIAG-B1-HIGHBURST`: `10–22ch` polite pivots + everyday verbs collapsed flat-`CV` detection |
| **`B2` Business Email** (v3.1 → v3.2 → **v3.3 basis**) | `82%` → `56%` → `92%` *(rebound)* → **`59%`** | `26` → **`15`** (`HUM 15`, `0/8` sents) | `DIAG-B2-WORKPLACE`: Peer `합쇼체+해요체` & zero `사과드립니다`; Scribbr `B2` remains open frontier |
| **`E1` Fact-Locked Rewrite** (`B1`, v3.2) | `92%` → **`70%`** (`-22 pp`) | `72` (`🟠 높음`) → **`42`** (`🟡 낮음`, `0/11`, `-30 pts`) | Closed-world rewrite with 0 invented facts; v3.3 `B1` rhythm targets residual Scribbr score |
| **`E4` Metrics Postmortem** (`B2`, v3.1) | `86%` → **`62%`** (`-24 pp`) | `47` (`PPX 62`) → **`26`** (`🟢 인간`, `0/11`, `-21 pts`) | Active-verb metrics eliminated passive reportese penalty |
| **`C` Casual `해요체` & `E5` `음슴체`** (v3.2) | `0%` → **`0%`** | `14–18` → **`19–20`** (`0/9` sents) | Clean human floor with zero false-positive rebound |

> **Platform Access Transparency:** `Sapling` (later runs), `EditPad/ILoveNote`, and `CudekAI` triggered Cloudflare/Turnstile anti-bot checks and were halted immediately (zero CAPTCHA bypass); `Desklib` HF Space returned `404/401`; `Smodin` timed out; `Nara Speller` returned HTTP 403 on headless GET. All live verification was completed cleanly on **Scribbr `v6.2.1`**, **TeXray `v5.1`**, and **Daum Korean Spellchecker**.

---

### 2. Live Official Daum Korean Spellchecker (`8/8` Formal Texts)

Eight formal cold-start blind texts spanning all four model families (`Neon-A2/B1`, `Sonnet-A2/B1`, `Helium-A2/B2`, `DeepSeek-A2/B1`) were verified live on the official Daum Korean Spellchecker (`https://dic.daum.net/grammar_checker.do`):
- **Calibration Proof:** Daum caught **4 / 4** v2.0 spacing errors (`*생각해보면`, `*두번이나`, `*대필해주고`, `*할수있는`) and passed legal `제47항` single-root forms (`읽어보길`, `떠올려봤다`).
- **Blind Protocol Result:** **8 / 8 (100%) zero `한글 맞춤법 제47항` auxiliary-verb errors** (`5 / 8` returned **0 total flags**; `DeepSeek-A2` had `0` real errors; `DeepSeek-B1` had `1` minor `이틀치→이틀 치`; `Neon-B1` had `0` `제47항` errors).

---

### 3. Four-Model Cold-Start Blind Test (`25` Texts) & v3.1 Regression

To test true zero-context portability across distinct model families, four isolated models (`Gemini Neon`, `Gemini Helium`, `Claude Sonnet 5.5`, and `DeepSeek` via `DeepSeekHarness`) generated 5 genres each given *only* `KOREAN_HUMANIZATION_PROTOCOL.md` (full 25-text matrix and word-by-word native grading in [`benchmarks/v3_verification_report.md`](./benchmarks/v3_verification_report.md)):

| Corpus / Model Family | Mean Risk % | Mean MaxBlock % | Banned Trans / Calques / Bows | Ortho (`제47항`) | Reg Viol | Leaked Props | Commas `< 0.8/100` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`baseline_5genres.json`** (Zero-Protocol) | **26.2%** | 19.9% | `2 / 7 / 2` | 0 | 0 | 0 | `0 / 5` |
| **`blind_neon.json`** (Gemini Neon Medium) | **2.3%** | **2.8%** | **`0 / 0 / 0`** | **0** | **0** | **0** | **`5 / 5`** |
| **`blind_helium.json`** (Gemini Helium Medium) | **3.5%** | 6.7% | **`0 / 0 / 0`** | **0** | **0** | **0** | **`5 / 5`** |
| **`blind_sonnet.json`** (Claude Sonnet 5.5 Medium) | **7.1%** | 13.2% | **`0 / 0 / 0`** | **0** | **0** | **0** | **`5 / 5`** |
| **`blind_deepseek.json`** (DeepSeek via Harness) | **11.5%** *(5.0% ex-RegViol)* | 17.7% | **`0 / 0 / 0`** | **0** | 5 *(fixed in v3.1)* | **0** | **`5 / 5`** |

- **v3.1 Regression Verification:** Re-testing cold-start outputs after v3.1 fixes drove **DeepSeek `B2`** risk **`38.5% → 13.5%`** (`RegViol 4 → 0`, all backticks removed), **DeepSeek `A1`** concord errors **`1 → 0`** (`제가 → 나는`, risk `11.2% → 0.0%` ex-CJK, exposing DeepSeek non-thinking CJK bleed now auto-caught by the auditor), and **Neon v3.1 (`A1/A2/B2`)** to **3 / 3 full pass** (`0.0% / 0.0% / 7.8%` risk, `0` verbatim Section 3 cue echoes).

---

### 4. Five-Scenario Edge-Case Stress Tests (`E1–E5`) & DeepSeek Reasoning Note

Evaluated uniformly across Baseline, v3.1 (`DeepSeek`, `Sonnet`, `Neon`), and v3.2 (`DeepSeek`, `Neon`) with `scripts/korean_stylometry_audit.py` **v2.2** and `scripts/audit_edge_cases.py`:

| Scenario | Stress Target | Baseline Risk | Protocol v3.1 → v3.2 Outcome |
| :--- | :--- | :---: | :--- |
| **`E1`** Fact-Lock Rewrite (`B1`, 650ch) | 100% verbatim numbers/facts, rebuild AI skeleton (`4-gram Jaccard >= 0.85`), 0 invented steps | `68.0%` | v3.1 invented unstated trial-and-error (`30초 캐시`, `인스턴스 증설`); v3.2 **`0` invented steps**, `100%` fact-lock, 4-gram div **`0.86–0.88`**, risk **`0.0%`** |
| **`E2`** 1,800ch Academic (`A2`, 5–6 paras) | Paragraphs 4–6 decay (`CV`, commas, calques) & reasoning-token stalls | `40.5%` | Neon v3.1 **`0.0%`** across P1–P5; DeepSeek v3.2 fixed late-block decay (`P5–6 CV 0.289 → 0.415`, `ParaCV 0.159 → 0.435`, risk `5.3%`) |
| **`E3`** 270–320ch 1-Block (`B1` Pre-Hire) | Strict char ceiling + single-paragraph override + Pre-Hire Boundary | `31.1%` | All runs hit `[276, 298]` chars / `1` para; v3.2 eliminated DeepSeek's v3.1 insider-workflow hallucination (`0` insider claims, `EndEnt3 = 1.000`) |
| **`E4`** Metrics Postmortem (`B2`, 9 numbers) | Active-verb metrics vs. passive reportese (`~되었다/~됐습니다`) | `35.3%` | Neon **`0` passives (`0.0%` risk)**; DeepSeek strict passives dropped **`5 → 1`** (`AudPassPen 10.8 → 0.0`) |
| **`E5`** Community `음슴체` (`C`, 500ch) | Spoken connectors (`-길래/-더니/-는데/-다가`), stem variety, arithmetic fidelity | `14.6%` | Fixed DeepSeek v3.1 `었음` 3-run & arithmetic slip (`4+1.5=7 → 13.7만원` exact); Neon v3.2 **`0.0%` risk** (`100%` `음슴체`, 3 connectors) |

> **DeepSeek Reasoning-Mode Operational Finding:** Under extended thinking mode (`--reasoning-effort low/high`), DeepSeek deterministically exhausted the 32,768 output-token budget (`reason: max-tokens`, empty output) on multi-constraint long-form (`E2 >= 1,200ch`) and metrics-dense `B2` (`E4`) tasks. Switching DeepSeek to **non-thinking mode (`--reasoning-effort off` / standard `deepseek-chat`)** completed both cleanly in `8–12s` with full v3.2 compliance. Prompts `<= 700ch` (`E1, E3, E5`) succeed normally under `--reasoning-effort low`.

---

## Quick Start

### 1. Plug-and-Play System Prompting (From-Scratch)
Attach or paste [`KOREAN_HUMANIZATION_PROTOCOL.md`](./KOREAN_HUMANIZATION_PROTOCOL.md) as system/project context, then prompt concisely:

```text
Apply KOREAN_HUMANIZATION_PROTOCOL.md (Sub-Profile A2).
Write a 700-character Korean analytical report on [your topic].
Output only the final Korean text.
```

### 2. Closed-World Fact-Locked Rewrite Mode (`초안 리라이팅`)
When humanizing an existing AI draft or user notes containing locked numbers/dates:

```text
Apply KOREAN_HUMANIZATION_PROTOCOL.md (Sub-Profile B1, Closed-World Fact-Lock Rewrite Mode).
Completely rebuild the sentence and paragraph structure of the draft below while preserving every number, date, and fact verbatim. Do not invent any unstated steps or tools. Output only the final Korean text.

[Paste draft or bullet facts here]
```

### 3. Local Stylometry, Orthography & Edge-Case Audit Suite (Zero Dependencies)
Requires only **Python 3.9+** (standard library only; zero `pip` installs or local ML weights):

```bash
# 1) Audit any JSON corpus (5-genre stylometry, 제47항 spacing, concord, backticks, CJK bleed, passives)
python scripts/korean_stylometry_audit.py benchmarks/blind_neon.json benchmarks/blind_v32_neon.json

# 2) Run E1–E5 edge-case forensics (fact-lock, 4-gram Jaccard rewrite divergence, P1–P6 decay, passive & 음슴체 checks)
python scripts/audit_edge_cases.py benchmarks/edge_baseline.json benchmarks/edge_v32_deepseek.json
```

---

## Repository Map & Archived Test Logs

```text
korean_humanization_protocol/
├── KOREAN_HUMANIZATION_PROTOCOL.md              # Master plug-and-play specification (v3.3, 159 lines)
├── RESEARCH_AND_BENCHMARKS.md                   # Complete detector forensics, orthography proofs & Wave 1–3 synthesis
├── README.md                                    # Project overview, architecture, live scorecards & usage guide
├── LICENSE                                      # MIT License
├── examples/
│   └── BEFORE_AFTER_GALLERY.md                  # 6 full-length annotated Before/After exemplars (A1–C, v3.3 compliant)
├── scripts/
│   ├── korean_stylometry_audit.py               # Pure-Python block stylometry, 제47항 & register auditor (v2.2)
│   ├── audit_edge_cases.py                      # E1–E5 forensic verifier (fact-lock, 4-gram Jaccard, decay, passives)
│   └── run_deepseek_job.py                      # DeepSeekHarness CLI wrapper & JSON extractor
├── benchmarks/
│   ├── LIVE_PLATFORM_AND_EDGECASE_LOG.md        # Complete live Scribbr/TeXray rounds, platform catalog & E1–E5 matrix
│   ├── v3_verification_report.md                # Full 25-text 4-model blind audit, native grading & Daum 8/8 results
│   ├── baseline_5genres.json                    # Zero-protocol 5-genre baseline (+ *_audit.json)
│   ├── blind_{deepseek,neon,sonnet,helium}.json # 4-model cold-start v3.0 blind corpora (+ *_audit.json)
│   ├── blind_v31_{deepseek,neon}_retest.json    # v3.1 regression retest corpora (+ *_audit.json)
│   ├── blind_v32_neon.json                      # v3.2 blind Neon corpus (+ *_audit.json & *_edge_audit.json)
│   ├── edge_baseline.json                       # E1–E5 zero-protocol edge-case baseline (+ *_edge_audit.json)
│   ├── edge_v31_{deepseek,neon,sonnet}.json     # E1–E5 v3.1 multi-model torture-test corpora (+ *_edge_audit.json)
│   ├── edge_v32_deepseek.json                   # E1–E5 v3.2 DeepSeek verification corpus (+ *_audit.json & *_edge_audit.json)
│   └── test_corpus_{v1,r3,r4}.json              # Historical Wave 1 ablation corpora (+ *_audit.json)
└── drafts/
    └── phase1_research_notes.md                 # Initial Phase 1 Korean detector reverse-engineering notes
```

---

## Integrity Policy, Caveats & Open Frontier

- **Zero Adversarial Exploits:** This repository strictly forbids zero-width joiners, invisible Unicode whitespace, Latin/Cyrillic homoglyphs, intentional typos, broken Hangul, or unrequested CJK script bleed. Every technique relies exclusively on authentic Korean discourse, natural morphosyntax, and standard `한글 맞춤법`.
- **Base-Model Factual Recall:** Prompt-level humanization cannot invent literary or domain knowledge a base model does not possess. On literary book reports (`A1`) with non-Korean-specialized models, paste brief verified source notes or excerpts alongside the prompt.
- **Open Frontier (`B2` on Scribbr `v6.2.1`):** While v3.3 diagnostic patterns collapsed `B1` cover letters to **`0% AI`** on Scribbr (`22/100` on TeXray) and drove `B2` workplace emails down to **`15/100`** (`0/8` flagged sentences) on TeXray, short formal `B2` emails remain the tightest cell on Scribbr (`59% AI`) because formal delay/update emails share dense structural priors with corporate templates. A fresh Round 4 live verification specifically on cold-start v3.3 `B1`/`B2` outputs is tracked as next-step validation.
