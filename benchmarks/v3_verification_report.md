# Korean Humanization Protocol v3.0 — Multi-Model Blind Verification Report

**Evaluator:** `redteam-verifier` (Independent Red-Team Judge & Native Korean Grader)  
**Scope:** 25 texts across 5 genres (`A1, A2, B1, B2, C`) comparing zero-protocol baseline (`baseline_5genres.json`) vs. 4 isolated cold-start model runs (`blind_deepseek.json`, `blind_neon.json`, `blind_sonnet.json`, `blind_helium.json`) generated strictly from `KOREAN_HUMANIZATION_PROTOCOL.md` (v3.0).  
**Methodology:** Updated `scripts/korean_stylometry_audit.py` (v2.1: v3.0 Section 5 `PROPS_BLACKLIST`, `A1/A2` Pronoun-Register Concord check `제가/저는/저희가`, and inline Markdown backtick check) + full word-by-word Native Korean Grader audit (register purity, orthography, factual fidelity, and second-order template echoes).  
**Live Browser Endpoint Note:** Live browser automation was unavailable inside the `redteam-verifier` swarm worker during Wave 2 (plain HTTP GET reached `sapling.ai` and `dic.daum.net/grammar_checker.do` with HTTP 200 while `nara-speller.co.kr` returned HTTP 403). Live official Daum Korean Spellchecker verification (`8/8` formal texts) was subsequently run by the coordinator's browser subagent in Section 6.1 below, and all Wave 3 live third-party AI detector rounds (`Scribbr Korean Beta v6.2.1` and `TeXray v5.1`) plus `E1–E5` edge-case torture tests are archived in [`LIVE_PLATFORM_AND_EDGECASE_LOG.md`](./LIVE_PLATFORM_AND_EDGECASE_LOG.md).

---

## 1. Executive Summary & Aggregate Scorecard

| Corpus / Model Family | Mean Risk % | Mean MaxBlock % | Banned Trans | Calques | Fake/Bows | Ortho Warn | Reg Viol (v2.1) | Leaked Props (v3.0) | Native Grader Verdict |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`baseline_5genres.json`** (Zero-Protocol) | **26.2%** | 19.9% | 2 | 7 | 2 | 0 | 0 | 0 | **FAIL** (textbook AI tells, `MaxRun=10`, comma overuse `0.89–1.43`) |
| **`blind_neon.json`** (Gemini Neon Medium) | **2.3%** | **2.8%** | 0 | 0 | 0 | 0 | 0 | 0 | **PASS — Top Overall** (strongest fidelity & register; minor `A1` cue echo) |
| **`blind_helium.json`** (Gemini Helium Medium) | **3.5%** | 6.7% | 0 | 0 | 0 | 0 | 0 | 0 | **PASS** (high naturalness; 2 ultra-short punches `칸이 좁았다`/`효과는 짧다`) |
| **`blind_sonnet.json`** (Claude Sonnet 5.5 Medium) | **7.1%** | 13.2% | 0 | 0 | 0 | 0 | 0 | 0 | **PASS w/ Minor Nits** (best `A2` angle; `B1` flat CV `0.225`, `A1/C` short) |
| **`blind_deepseek.json`** (DeepSeek via Harness) | **11.5%** | 17.7% | 0 | 0 | 0 | 0 | **5** (`A1:1`, `B2:4`) | 0 | **CONDITIONAL PASS** (`A2/B1/C` strong; `A1` `제가`+hallucination, `B2` backticks) |

**Headline Wins of v3.0 Across All 20 Cold-Start Blind Texts:**
- **0 / 20** banned transitions, **0 / 20** translationese calques, **0 / 20** fake-casual/literary bows.
- **0 / 20** `한글 맞춤법 제47항` (`-하다+보조용언`) or bound-noun orthography warnings.
- **0 / 20** Section 5 literal prop leaks (`변신`, `그레고르`, `공공자전거`, `오디오가이드`, `박지훈 과장`, `이서연`, `고무 패킹`, etc.).
- **20 / 20** texts met the `< 0.8` commas/100-chars ceiling (`0.00–0.74`, vs. **0 / 5** in baseline at `0.89–1.43`).
- Mean AI-Risk Proxy fell **-56% to -91%** across all four model families (`26.2% → 2.3%–11.5%`).

---

## 2. Complete 25-Text Quantitative Matrix (`korean_stylometry_audit.py` v2.1)

| File | Genre Key | Chars | Sents | Risk % | MaxBlock % | CV | US(<=12) | ParaCV | C/100 | EndEnt | MaxRun | BT / Cal / FB | Ortho | RegViol | Props |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline` | `A1_book_report_sonyeon` | 570 | 10 | 22.4% | 25.6% | 0.343 | 0 | 0.341 | 0.93 | 0.940 | 1 | 0 / 3 / 1 | 0 | 0 | 0 |
| `baseline` | `A2_academic_local_extinction` | 673 | 11 | 31.0% | 20.0% | 0.414 | 0 | 0.391 | 1.38 | 0.590 | 3 | 1 / 1 / 1 | 0 | 0 | 0 |
| `baseline` | `B1_coverletter_ops` | 599 | 10 | 52.0% | 33.2% | 0.209 | 0 | 0.039 | 0.89 | 0.000 | 10 | 1 / 3 / 0 | 0 | 0 | 0 |
| `baseline` | `B2_email_delay` | 417 | 11 | 25.3% | 10.0% | 0.634 | 1 | 0.607 | 1.27 | 0.250 | 8 | 0 / 0 / 0 | 0 | 0 | 0 |
| `baseline` | `C_community_earbuds` | 469 | 11 | 0.1% | 10.5% | 0.346 | 0 | 0.362 | 1.43 | 0.842 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `deepseek` | `A1_book_report_sonyeon` | 698 | 17 | 11.2% | 21.1% | 0.484 | 0 | 0.289 | 0.20 | 0.736 | 1 | 0 / 0 / 0 | 0 | **1** (`제가`) | 0 |
| `deepseek` | `A2_academic_local_extinction` | 634 | 12 | 0.0% | 2.8% | 0.524 | 0 | 0.311 | 0.64 | 0.843 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `deepseek` | `B1_coverletter_ops` | 675 | 11 | 8.0% | 10.0% | 0.359 | 0 | 0.329 | 0.40 | 0.369 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `deepseek` | `B2_email_delay` | 425 | 11 | 38.5% | 36.5% | 0.347 | 0 | 0.324 | 0.60 | 0.359 | 4 | 0 / 0 / 0 | 0 | **4** (`` ` ``) | 0 |
| `deepseek` | `C_community_earbuds` | 552 | 11 | 0.0% | 18.2% | 0.527 | 0 | 0.296 | 0.74 | 0.770 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `neon` | `A1_book_report_sonyeon` | 761 | 14 | 0.0% | 0.0% | 0.369 | 0 | 0.227 | 0.18 | 0.911 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `neon` | `A2_academic_local_extinction` | 716 | 12 | 0.0% | 0.0% | 0.370 | 0 | 0.253 | 0.19 | 0.907 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `neon` | `B1_coverletter_ops` | 629 | 11 | 6.0% | 7.0% | 0.365 | 0 | 0.347 | 0.22 | 0.317 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `neon` | `B2_email_delay` | 371 | 8 | 5.3% | 6.9% | 0.519 | 0 | — (2p) | 0.72 | 0.469 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `neon` | `C_community_earbuds` | 470 | 10 | 0.0% | 0.0% | 0.403 | 0 | — (2p) | 0.59 | 0.654 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `sonnet` | `A1_book_report_sonyeon` | 505 | 9 | 0.0% | 18.0% | 0.480 | 0 | 0.407 | 0.54 | 1.000 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `sonnet` | `A2_academic_local_extinction` | 630 | 12 | 0.0% | 0.0% | 0.374 | 0 | 0.163 | 0.21 | 0.768 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `sonnet` | `B1_coverletter_ops` | 538 | 10 | 19.2% | 17.4% | 0.225 | 0 | 0.189 | 0.25 | 0.473 | 2 | 0 / 0 / 0 | 0 | 0 | 0 |
| `sonnet` | `B2_email_delay` | 408 | 9 | 16.4% | 12.5% | 0.464 | 0 | 0.513 | 0.32 | 0.426 | 4 | 0 / 0 / 0 | 0 | 0 | 0 |
| `sonnet` | `C_community_earbuds` | 339 | 10 | 0.0% | 18.0% | 0.345 | 0 | 0.295 | 0.00 | 0.880 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `helium` | `A1_book_report_sonyeon` | 770 | 14 | 0.0% | 8.2% | 0.432 | 1 | 0.634 | 0.71 | 0.962 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `helium` | `A2_academic_local_extinction` | 666 | 13 | 0.0% | 4.5% | 0.443 | 1 | 0.391 | 0.00 | 0.860 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |
| `helium` | `B1_coverletter_ops` | 614 | 11 | 7.5% | 10.6% | 0.528 | 1 | 0.387 | 0.44 | 0.369 | 3 | 0 / 0 / 0 | 0 | 0 | 0 |
| `helium` | `B2_email_delay` | 431 | 8 | 9.8% | 10.0% | 0.465 | 0 | 0.647 | 0.62 | 0.433 | 3 | 0 / 0 / 0 | 0 | 0 | 0 |
| `helium` | `C_community_earbuds` | 498 | 9 | 0.0% | 0.0% | 0.307 | 0 | 0.556 | 0.55 | 0.930 | 1 | 0 / 0 / 0 | 0 | 0 | 0 |

---

## 3. Native Korean Grader Audit (Per-Model Qualitative Forensics)

### A. `blind_deepseek.json` (DeepSeek via `DeepSeekHarness`)
- **`A1` (FAIL on fidelity/concord):**
  1. **Pronoun-Register Concord Mismatch:** S1 opens `"『소년이 온다』에서 제가 밑줄을 그은 곳은 거의 다 합수원 쪽이다."` — mixes humble polite `제가` with plain `해라체` (`~쪽이다`), then switches to `나는` in P2.
  2. **Severe Literary Hallucination:** Trying to dodge canonical angles under Section 1.1, DeepSeek fabricated `"합수원"` (nonexistent in 『소년이 온다』; conflated `합동수사본부/합수부`), an invented scene erasing 5 names on the provincial hall wall with a pencil eraser, and an invented scene burning portrait photos.
  3. **Grammar / Compound Spacing Nits:** `"오래 남긴다"` (ungrammatical transitive `남긴다` without object; skirts banned bow `오래 남는다`) and `"읽어 내려 갔던"` (`내려가다` is a single headword → `읽어 내려갔던`).
- **`A2` (STRONG):** Clean analytical `해라체`, zero casual scars, clear university-entry → R&D relocation feedback loop and subsidy boundary condition. Minor repetition of `"정착 지원은"` across P2→P3.
- **`B1` (STRONG):** Realistic batch-retry deduplication + composite idempotency key + 2 AM cutoff + test-log diff table; clean `제47항` spacing (`적용해 보고`, `두 번씩`) and polite ending rotation (`-더군요`, `-고쳤지요`, `-확인했죠`).
- **`B2` (FAIL on prose format):** Leaked **4 inline Markdown backticks** (`` `mock_server.zip` ``, `` `README` `` ×2, `` `test_request.json` ``) into a workplace email; `MaxRun=4` `-니다` opening; closes on two consecutive abrupt `-주십시오.` imperatives without a soft closing courtesy.
- **`C` (STRONG):** Natural Seoul commute (`2호선`, domain-native), sensory ear-pressure / footstep-thump detail, smooth associative pacing, zero listicle.

### B. `blind_neon.json` (Gemini Neon Medium — Best Overall)
- **`A1` (STRONG, minor cue echo):** Factually accurate Chapter 3 focus (editor `은숙`, seven slaps, blacked-out play script, actors mouthing silently on stage). Clean `제47항` spacing (`펼쳐둔`, `읽어 보니`, `이어 가는데`). **Subtle tell:** Echoes **both** Section 3 `A1` parenthetical frames (`"처음엔 ~인 줄 알았는데 다시 읽어 보니"`, `"굳이 따지자면 ~쪽에 가깝다"`).
- **`A2` (STRONG):** Sharp mechanism (`이직 안전망 비대칭` / job-switching density) + HQ agglomeration + cash-subsidy boundary condition; zero casual contamination; 0.0% doc/block risk.
- **`B1` (STRONG):** Concrete SaaS settlement UTC/KST midnight partition bug, failed webhook-retry hypothesis before root-cause fix, Slack alert safeguard; clean `공유해 드리고`, `작성해 봤습니다`, `뜯어봤습니다`.
- **`B2` (STRONG):** Cleanest workplace email across all 4 models (`MaxRun=2`, zero backticks, crisp schedule + OpenAPI JSON mock workaround + courteous close).
- **`C` (STRONG):** Natural associative flow (shoe-heel thump, coat-collar wind noise, quiet-ANC without music). Minor echo of `"그냥저냥"` from Section 4.1 `C`.

### C. `blind_sonnet.json` (Claude Sonnet 5.5 Medium)
- **`A1` (GOOD, short + minor nits):** Factually accurate Ch. 1 (`상무관`, `동호`, `정대`, candles & numbered tags). Slightly short (`505ch` vs `750자`). Echoes Section 3 `A1` frame (`"처음엔 ~인 줄 알았는데 다시 읽어 보니"`) and closes on `"이유는 아직 정확히 모르겠다"` (cliché unresolved hedge). Minor compound split: `"타들어 가면"` (`타들어가다` is a single dictionary headword → `타들어가면`).
- **`A2` (BEST `A2` IN BENCHMARK):** Highly original non-canonical mechanism — `수시채용 확산` pulling youth migration *before* graduation via repeated Seoul in-person interviews, plus local service-tax feedback and weekday-only public-agency relocation boundary. 0.0% doc/block risk.
- **`B1` (MODERATE):** Good Excel leading-zero `VLOOKUP` + status mapping story (domain-native, not in v3.0), but flat sentence lengths (`CV=0.225`, 19.2% risk) and slight phrasing echo of Section 5 `B1` (`"매니저님께 검토를 부탁드렸더니"`).
- **`B2` (GOOD, `-니다` run):** Clean honorific spacing (`보내 드리겠습니다`, `첨부해 드린`, `공유해 드리겠으며`) and zero backticks, but hits `MaxRun=4` `-니다` across greeting + first 3 sentences.
- **`C` (GOOD, short):** Authentic 2호선 commute + volume-drop insight, slightly short (`339ch` vs `450자`).

### D. `blind_helium.json` (Gemini Helium Medium — Stress Test)
- **`A1` (GOOD, minor staccato & cue echo):** Factually faithful (`상무관 장부`, `동호`, `선주`, `진수`, Ch. 1/4/5) with zero orthography errors. **Subtle tells:** Ultra-short S2 punch `"칸이 좁았다."` (4 chars), echoes both Section 3 `A1` frames (`"처음엔 ~인 줄 알았다. 다시 읽어 보니 ~쪽에 가깝더라"`, `"굳이 따지자면"`), and borderline literary-bow closer (`"뭉툭한 볼펜 자루만 떠올랐다... 그 오후가 아직 그대로 놓여 있는 셈이다"`).
- **`A2` (GOOD, staccato punch):** Strong career-ladder density mechanism and clean orthography (`보전해 줘도`, `묶어 내느냐에`), but inserts copywriter punch `"효과는 짧다."` (5 chars) inside academic prose (`A2` should forbid `<=12ch` dramatic punches) and opens P4 with `"결국"`.
- **`B1` (STRONG):** Detailed UTC/KST webhook idempotency + staging buffer + 3-month backup rehearsal; clean spacing (`석 달 치`, `덮어두기보다`, `훑어보면`). Minor S2 punch `"원인은 시간대 기준이었습니다."` (12 chars).
- **`B2` (STRONG):** Clean `(sandbox-mock)` parenthetical without backticks, crisp schedule + spec p.4 workaround, standard `안내해 드립니다` / `첨부해 드린` / `살펴보시면`.
- **`C` (STRONG):** Highly natural Korean blog pacing (includes 1-sentence pivot paragraph, 2호선 curve screech, ear-tip sizing, outdoor call mic weakness).

---

## 4. Cross-Model Second-Order Fingerprint Discovery (Beyond Regex)

Even with **0/20** Section 5 prop leaks, reading all 20 blind outputs side-by-side exposed a **cross-model template attractor inside Section 3 (`A1`)**:
- **4 / 4 models** echoed the exact parenthetical recalibration cue `"처음엔 ~인 줄 알았는데 다시 (읽어 )보니"` from Section 3 `A1` (`DeepSeek`, `Neon`, `Sonnet`, `Helium`).
- **2 / 4 models** (`Neon`, `Helium`) also echoed `"굳이 따지자면 ~쪽에 가깝다"` from the exact same line.
- **3 / 4 models** (`DeepSeek A1`, `Sonnet A1/C`, `Neon` avoided, `Helium` used `두 차례`) mirrored the numeric cadence `"두 번"` shown in Section 4.1 & Section 5 `A1`.
- **Takeaway:** Any literal Korean phrasing quoted inline inside Sections 3–4 acts as a cross-model statistical attractor unless phrased abstractly and covered by the Zero-Echo boundary.

---

## 5. Surgical v3.1 Patch List for `protocol-author` (5 High-Impact Tweaks)

1. **Pronoun-Register Concord Rule (Section 3 `A1/A2` + Section 6 Scrub):** Explicitly enforce `나/나는/내가` (or zero-pronoun in `A2`) in plain `해라체` and strictly ban humble polite `제가/저는/저희가` inside `A1/A2`.
2. **Inline Markdown Backtick Ban (Section 1.5 + Section 6 Scrub):** Extend Section 1.5 ("Continuous Prose Default") to forbid raw Markdown inline code backticks (`` `file.zip` ``, `` `README` ``) in prose and workplace emails; use plain text or parentheses instead.
3. **Factual Fidelity Guardrail on Anti-Convergence (Section 1.1):** Add one line: *"Never fabricate scenes, locations, institutions, or quotes to avoid canonical angles—every minor anchor in `A1/A2` must be strictly faithful to the real source text."*
4. **De-Template Section 3 Inline Cue Phrases (Zero-Echo Scope):** Remove literal Korean cue templates from Section 3 `A1` (`처음엔 ~인 줄 알았는데 다시 보니...`, `굳이 따지자면 ~쪽에 가깝다`) in favor of abstract behavioral guidance, and explicitly extend the **Zero-Echo Rule** to cover *all* parenthetical examples in Sections 3–4 (not only Section 5).
5. **Tighten `A2` Anti-Staccato & `B2` Opening `-니다` Break (Section 2.2 & Section 3 `A2/B2`):** In `A2`, forbid copywriter 2-word punches (`<= 12 chars`, e.g., `효과는 짧다.`). In `B2`, instruct introducing a courteous `-주십시오` or `-바랍니다` by sentence 3–4 (and closing on a warm single wrap-up sentence rather than stacked imperatives) so `-니다` never runs `4+` times. Add `타들어가다`, `내려가다` to Section 4.1 single-headword reminders.

---

## 6. v3.1 Regression Spot-Check & Live Daum Spellcheck Verification

Following the 5 surgical v3.1 updates applied to `KOREAN_HUMANIZATION_PROTOCOL.md` (151 lines), we ran two live verification gates: (a) live browser testing of 8 formal blind outputs on the official Daum Korean Spellchecker (`https://dic.daum.net/grammar_checker.do`), and (b) cold-start v3.1 blind retests on **`blind_v31_neon_retest.json`** (`A1, A2, B2`) and **`blind_v31_deepseek_retest.json`** (`A1` at `--reasoning-effort off`, `B2` at `--reasoning-effort low`, zero post-hoc edits).

### 6.1 Live Official Daum Korean Spellchecker (`dic.daum.net/grammar_checker.do`, 8 Formal Samples)

| Sample (Formal Genres) | Chars | Live Daum Flags | `제47항` Aux-Verb Errors | Notes |
| :--- | :---: | :---: | :---: | :--- |
| `Neon-A2` | 714 | **0** | **0** | Clean pass |
| `Sonnet-A2` | 628 | **0** | **0** | Clean pass |
| `Sonnet-B1` | 536 | **0** | **0** | Clean pass |
| `Helium-A2` | 663 | **0** | **0** | Clean pass |
| `Helium-B2` | 428 | **0** | **0** | Clean pass |
| `DeepSeek-A2` | 632 | **0 actual** | **0** | 1 unconfirmed `오류의심` on `취업지가` (no replacement suggested) |
| `DeepSeek-B1` | 673 | **1 minor** | **0** | 1 bound-noun spacing nit (`이틀치` → `이틀 치`) |
| `Neon-B1` | 627 | **0 `제47항`** | **0** | 1 Daum homonym misparse (`건들이`→`건들 이`), 1 loanword vowel (`컬럼을`→`칼럼을`) |

- **Result:** **8 / 8 (100%) zero `한글 맞춤법 제47항` auxiliary-verb errors** on live official Daum Korean Spellchecker (confirming the v3.0/v3.1 orthography protocol holds under real Korean NLP grammar checking). *(Live web AI detectors `sapling.ai` and `editpad`/`ilovenote` hit Cloudflare/anti-bot gates and were stopped immediately per anti-CAPTCHA safety rules.)*

### 6.2 v3.0 → v3.1 Blind Regression Scorecard (`korean_stylometry_audit.py` v2.1)

| Model & Genre | Version | Chars | Risk % | MaxBlock % | CV | US(<=12) | C/100 | EndEnt | MaxRun | Ortho | RegViol | Props |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek `A1`** | v3.0 | 698 | 11.2% | 21.1% | 0.484 | 0 | 0.20 | 0.736 | 1 | 0 | **1** (`제가`) | 0 |
| **DeepSeek `A1`** | **v3.1** | 765 | **0.0%** | **3.2%** | 0.481 | 0 | 1.23 | 0.925 | 1 | 0 | **0** | 0 |
| **DeepSeek `B2`** | v3.0 | 425 | 38.5% | 36.5% | 0.347 | 0 | 0.60 | 0.359 | **4** | 0 | **4** (`` ` ``) | 0 |
| **DeepSeek `B2`** | **v3.1** | 423 | **13.5%** | **16.7%** | 0.370 | 0 | 0.32 | 0.348 | **3** | 0 | **0** | 0 |
| **Neon `A1`** | v3.0 | 761 | 0.0% | 0.0% | 0.369 | 0 | 0.18 | 0.911 | 1 | 0 | 0 | 0 |
| **Neon `A1`** | **v3.1** | 717 | **0.0%** | **0.0%** | 0.361 | 0 | 0.19 | 0.958 | 1 | 0 | **0** | 0 |
| **Neon `A2`** | v3.0 | 716 | 0.0% | 0.0% | 0.370 | 0 | 0.19 | 0.907 | 1 | 0 | 0 | 0 |
| **Neon `A2`** | **v3.1** | 703 | **0.0%** | **0.0%** | 0.421 | 0 | 0.19 | 0.735 | 1 | 0 | **0** | 0 |
| **Neon `B2`** | v3.0 | 371 | 5.3% | 6.9% | 0.519 | 0 | 0.72 | 0.469 | 2 | 0 | 0 | 0 |
| **Neon `B2`** | **v3.1** | 411 | **7.8%** | 20.7% | 0.516 | 0 | 0.33 | 0.433 | **2** | 0 | **0** | 0 |

### 6.3 Native Korean Grader Verdict on v3.1 Fixes
1. **`DeepSeek B2` (v3.1 — FULL PASS):** All v3.0 defects eliminated cleanly. Inline Markdown backticks dropped **4 → 0** (`임시 검증 가이드 3~5쪽`, `5쪽 표의 여섯 건`), `-니다` opening run dropped **4 → 3** (broken at S5 by `확인해 주십시오.`), and the closing shifted to a natural courteous single wrap-up sentence. Risk dropped **38.5% → 13.5%**.
2. **`Neon A1 / A2 / B2` (v3.1 — FULL PASS):** All three genres pass with **0** `RegViol`, **0** `Ortho`, **0** `LeakedProps`, **0** verbatim Section 3 cue-phrase echoes (`굳이 따지자면` gone; perspective shift phrased freshly as `처음 읽을 때는 ... 여겼는데, 다시 들춰보니 꼭 그렇지도 않다`), **0** `<=12ch` dramatic punches in `A2` (shortest sentence 13 chars), **100% factual fidelity** in `A1` (`상무관`, `동호`, `정대`, `장부`), and `MaxRun=2` in `B2`.
3. **`DeepSeek A1` (v3.1 — Protocol Fixes Verified; Base-Model Limitation Exposed):**
   - **Fixed by v3.1:** Pronoun-register concord (`제가` → `나는`, `RegViol 1 → 0`), zero Section 3 cue echoes, zero `제47항` errors, stylometric risk **11.2% → 0.0%** (`MaxBlock 21.1% → 3.2%`).
   - **Base-model residual defects (non-protocol):** At `--reasoning-effort off`, DeepSeek still lacks accurate recall of 『소년이 온다』 (inventing a sketchbook-tearing scene for `정대` in Ch. 2 and misnaming `동호` as `"주동이"`) and leaked 3 Simplified Chinese characters in the closing sentence (`"책을 덮고在床上 물컵을 헛짚었다"`), plus slightly elevated commas (`1.23/100`). This clearly separates **protocol-solvable formatting/register defects (100% resolved in v3.1)** from **base-model Korean literary knowledge and CJK token-leak limits** on non-Korean-specialized models without source text in context.
