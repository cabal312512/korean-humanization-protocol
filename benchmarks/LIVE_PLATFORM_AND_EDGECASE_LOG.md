# Live Third-Party Platform & Edge-Case Torture-Test Log

**Scope:** Permanent empirical archive covering (1) every live third-party Korean AI detector and spellchecker platform evaluated across `KOREAN_HUMANIZATION_PROTOCOL.md` v1.0 → v3.3, and (2) the complete 5-scenario Wave 3 Edge-Case Torture-Test Matrix (`E1–E5`) comparing Zero-Protocol Baseline vs. v3.1 vs. v3.2 across `Gemini Neon`, `Claude Sonnet 5.5`, and `DeepSeek` (scored uniformly with `scripts/korean_stylometry_audit.py` **v2.2** and `scripts/audit_edge_cases.py`).

---

## 1. Online Platform Testing Catalog & Calibration Matrix

### 1.1 Platform Registry & Access Status

| Platform | URL | Engine / Mode | Access Status | Calibration (`CAL-1` Human vs. `CAL-2` Raw AI) | Key Role in Protocol Design |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Scribbr / QuillBot AI Detector** | `https://www.scribbr.com/ai-detector/` | `Korean Beta` (`v6.2.1`) | **Active (Live Verified)** | `CAL-1` Human: **`0% AI`** / `CAL-2` Raw AI: **`79%–92% AI`** | Primary live Round 1 & Round 2 neural Korean AI detector |
| **TeXray (텍스레이)** | `https://huggingface.co/spaces/ginigen/TeXray` (`https://ginigen-texray.hf.space/`) | Korean Multi-Axis (`v5.1`, incl. `HUM` Humanizer axis) | **Active (Live Verified)** | Separates human (`HUM: 15`) vs. over-clustered humanized prose (`HUM: 52`) | Exposed v3.1 `A2` predicate-clustering tell (`HUM: 52 → <=20` fix in v3.2) |
| **Daum Korean Spellchecker** | `https://dic.daum.net/grammar_checker.do` | Official Kakao/Daum Korean Orthography Checker | **Active (Live Verified)** | **8 / 8 (100%)** formal blind samples: **`0` `제47항` aux-verb errors** | Ground-truth live validation of Section 4.1 `한글 맞춤법 제47항` spacing rules |
| **Sapling AI Detector** | `https://sapling.ai/ai-content-detector` | Token-level Neural Perplexity | **Historically Verified** *(later Cloudflare/anti-bot gated)* | `DIAG 2` Human (Yi Sang 1936): **`1.1% AI`** / Raw AI: **`89.1%–99.8% AI`** | Proved U-shaped burstiness curve & "fake-casual" (`98.6%`) / over-staccato (`98.9%`) rebounds |
| **GPTZero** | `https://gptzero.me/` | Multilingual Perplexity + Burstiness | **Historically Verified** *(login/rate limits on repeated runs)* | Baseline `camus`: **`100% AI`** | Corroborated baseline detectability on canonical Korean book reports |
| **Decopy / EditPad / ILoveNote** | `https://decopy.ai/`, `https://www.editpad.org/` | Web Wrapper Detectors | **Gated / Inconsistent** *(Cloudflare/anti-bot gates encountered)* | Stopped cleanly on anti-bot gates (zero CAPTCHA bypass) | Documented as non-reproducible due to anti-bot gates |
| **CudekAI AI Detector** | `https://cudekai.com/` | Web Wrapper Detector | **`BOT_CHECK_HIT`** *(anti-bot gate; stopped cleanly, zero bypass)* | Not calibrated | Non-reproducible; excluded from scoring |
| **Desklib AI Detector (HF Space)** | `https://huggingface.co/spaces/desklib/` *(Hugging Face Space)* | English-centric Neural Detector | **`404 / 401`** *(Space unavailable / auth-gated)* | Not calibrated | Non-reproducible; excluded from scoring |
| **Smodin AI Detector** | `https://smodin.io/` | Web Wrapper Detector | **`OP_TIMEOUT`** *(operation timed out on submit)* | Not calibrated | Non-reproducible; excluded from scoring |
| **Nara Speller (바른한글)** | `http://speller.cs.pusan.ac.kr/` / `nara-speller.co.kr` | Pusan National Univ. `한글 맞춤법` Checker | **HTTP 403 on headless GET** *(rules verified directly vs. 국립국어원)* | Orthographic ground truth for `제47항` (`-하다+보조용언` & bound nouns) | Informed removal of false `제48항` citation and single-headword separation |

---

### 1.2 Historical Live Detector Runs (v1.0–v2.0 Ablations & v3.0/v3.1 Spellchecker)

#### A. Sapling & GPTZero Ablations (Discovering the Over-Stylization Rebound)
| Sample | Style Regime | Burstiness (`CV`) | C/100 | Local Risk (v1) | Live Sapling AI % | Diagnostic Takeaway |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `DIAG 2` (Yi Sang 1936) | Authentic Human Control | — | — | — | **`1.1%`** *(0–3%/sent)* | Authentic Korean human floor |
| `baseline_book_report_camus` | Unmodified AI Baseline | `0.206` | `1.06` | `63.5%` | **`89.1%`** *(GPTZero `100%`)* | Canonical plot rail + calques + flat `CV` |
| `baseline_essay_ai_edu` | Unmodified AI Essay | `0.204` | `1.68` | `78.0%` | **`99.8%`** | Triad enumeration + Hanja inflation |
| `humanized_book_report_camus_v1` | Naive Fake-Casual | `0.438` | `0.32` | `0.0%` | **`98.6%`** | **Second-order trap:** `솔직히` + `~랄까` + `여운` bow |
| `r3_test_a_camus_noncanonical` | Organic v2 (Non-Canonical) | `0.385` | `0.78` | `0.0%` | **`60.2%`** *(S12 = **1%**)* | Grounded personal memory collapsed sentence AI to `1%` |
| `r4_a_camus_surgical` | Over-Staccato Fragment Spam | `0.636` | `0.52` | `0.0%` | **`98.9%`** | **Over-stylization rebound** from copywriter fragments |

#### B. Live Official Daum Korean Spellchecker (`dic.daum.net/grammar_checker.do`, 8 Formal Blind Texts)
- **8 / 8 (100%) zero `한글 맞춤법 제47항` auxiliary-verb spacing errors.**
- **5 / 8** (`Neon-A2`, `Sonnet-A2`, `Sonnet-B1`, `Helium-A2`, `Helium-B2`): **`0` total flags**.
- `DeepSeek-A2`: `0` actual errors (1 unconfirmed `오류의심` on `취업지가`, no suggested fix); `DeepSeek-B1`: 1 minor bound-noun nit (`이틀치` → `이틀 치`); `Neon-B1`: `0` `제47항` errors (1 homonym misparse `건들이` + 1 loanword vowel `컬럼을` → `칼럼을`).

---

### 1.3 Round 1 Live Neural Detector Benchmark (v3.1 on Scribbr `v6.2.1` & TeXray `v5.1`)

| Genre | Platform | Baseline (Zero-Protocol) | Protocol v3.1 Result | Delta / Forensic Diagnosis Driving v3.2 |
| :--- | :--- | :---: | :---: | :--- |
| **`CAL-1` Authentic Human** | Scribbr `v6.2.1` | **`0% AI`** | — | Verified zero false-positive floor |
| **`A1` Book Report (`소년이 온다`)** | Scribbr `v6.2.1` | `89% AI` | **`0% AI`** *(100% Human)* | **-89 pp** — Complete neutralization |
| **`A2` Academic Essay (`지방 소멸`)** | Scribbr `v6.2.1` | `79% AI` | **`0% AI`** *(Neon & Sonnet)* | **-79 pp** — Complete neutralization on both model families |
| **`A2` Academic Essay (`지방 소멸`)** | TeXray `v5.1` (`HUM` axis) | — | Sonnet: **`HUM 15`** (Human) / Neon: **`HUM 52`** (Flagged) | Neon clustered 4 listed Sec 3 `A2` verbs (`맞물린다/마련이다/셈이다/그친다`) + `정작` + `결국` → fixed via v3.2 Anti-Cluster rule |
| **`B1` Cover Letter (`IT 운영`)** | Scribbr `v6.2.1` | `92% AI` | **`61% AI`** | **-31 pp** — Residual AI flags concentrated on `"~시절 ~반복됐습니다"` opener, 4x consecutive `-습니다` technical block, and `"입사 후에도 ~일하겠습니다"` pledge closer → fixed in v3.2 `B1` |
| **`B2` Business Email (`연동 지연`)** | Scribbr `v6.2.1` | `82% AI` | **`56% AI`** | **-26 pp** — Residual AI flags concentrated on stiff 2-part `"안녕하세요. ~입니다."` opener and customer-center apology wrap-ups (`번거롭게 해 드려 죄송합니다`, `양해해 주십시오`) → fixed in v3.2 `B2` |

---

### 1.4 Round 2 Live Neural Detector Benchmark (v3.2 — 9 Verified Samples, `blind_v32_neon.json`)

Scribbr `Korean Beta v6.2.1` (`% AI`, lower is better) | TeXray `v5.1` (overall `/100`, lower is better; `PPX` perplexity axis, `HUM` humanizer-detection axis, AI-flagged sentences).

| Sample | Genre | Baseline / Prior | v3.2 Scribbr `% AI` | v3.2 TeXray `v5.1` | Diagnosis |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `V32-NEON-A2` (Academic) | `A2` | `79%` Scribbr · v3.1 `37/100` (`HUM 52`) | **`0%`** | **`13/100`** (`PPX 42`, **`HUM 15`**, `0/11` AI sents) | **PASS:** Anti-Cluster rule cured the `HUM 52 → 15` humanizer tell |
| `V32-NEON-B1` (Cover Letter, flat `CV 0.22`) | `B1` | `92%` baseline | `60%` | `44/100` (`PPX 58`, `HUM 15`, `0/11`) | **PARTIAL:** flat 합쇼체 `CV` kept Scribbr high → v3.3 Burstiness Floor |
| `V32-NEON-B2` (Email, flat `CV 0.31` + `사과드립니다`) | `B2` | `82%` baseline | **`92%`** *(rebound)* | **`20/100`** (`PPX 48`, `HUM 15`, `0/8`) | **FAIL (Scribbr):** boilerplate `"불편을 드리게 된 점 사과드립니다"` + flat lengths → v3.3 `B2` |
| `RAW-AI-C` vs `V32-NEON-C` (Casual `해요체`) | `C` | `0%` raw · TeXray `14/100` | **`0%`** | `20/100` (`HUM 15`, `0/9`) | **PASS** (both floors; no false positive) |
| `RAW-AI-E1` vs `V32-NEON-E1` (Fact-Locked Rewrite) | `B1` | `92%` Scribbr · `72/100` (`🟠 AI 의심 높음`, `PPX 66`, `HUM 35`) | **`70%`** (`-22 pp`) | **`42/100`** (`🟡 판단 유보 / 낮음`, `PPX 51`, `HUM 15`, `0/11`, **`-30 pts`**) | **IMPROVED:** closed-world rewrite; residual Scribbr flags on `B1` rhythm |
| `RAW-AI-E5` vs `V32-NEON-E5` (`음슴체`) | `C` | `0%` raw · `18/100` | **`0%`** | `19/100` (`HUM 15`, `0/9`) | **PASS** |

---

### 1.5 Round 3 Live Neural Detector Benchmark (v3.1/v3.2 Diagnostics — 6 Verified Samples, Basis for v3.3)

| Sample | Genre | Scribbr `v6.2.1` (`% AI`) | TeXray `v5.1` (`/100`) | Finding Driving v3.3 |
| :--- | :---: | :---: | :---: | :--- |
| `RAW-AI-E2` (977ch Long Academic) vs `V31-NEON-E2` (1,777ch 5-para Endurance) | `A2` | `88%` → **`31%`** (**`-57 pp`**; final 839ch / P4–P5 scored **`0% AI / 100% Human`**) | `27` → **`17/100`** (`PPX 36`, `HUM 15`, 🟢 인간 작성 추정) | Long-form endurance holds through late paragraphs |
| `RAW-AI-E4` (Metrics Memo) vs `V31-NEON-E4` (Protocol) | `B2` | `86%` → **`62%`** (**`-24 pp`**) | `47` (🟡 AI 의심 중간, `PPX 62`) → **`26/100`** (🟢, `PPX 42`, `HUM 15`, `0/11`, **`-21 pts`**) | Active-verb metrics help; Scribbr residual from flat `B2` rhythm |
| `DIAG-B1-HIGHBURST` (High-Burstiness Oral-Polite `합쇼체` Cover Letter) | `B1` | `92%` → **`0%`** (**`-92 pp`**, 100% Human) | `50` → **`22/100`** (🟢, `PPX 42`, `HUM 15`, `0/11`, **`-28 pts`**) | **Basis for v3.3 `B1`:** `10–22ch` short polite sentences + everyday concrete verbs + `-거든요/-겁니다` breakers |
| `DIAG-B2-WORKPLACE` (Coworker `합쇼체+해요체` Email) | `B2` | `82%` baseline / `92%` (v3.2) → **`59%`** | `26` → **`15/100`** (🟢, `PPX 48`, `HUM 15`, `0/8`) | **Basis for v3.3 `B2`:** Peer/Partner sub-register mix, no `사과드립니다` boilerplate |

> **Round 3 sample count note:** the 4 rows above enumerate the 6 verified Round 3 live submissions (the `E2` and `E4` rows each cover a baseline + protocol pair).

**v3.3 Outcome:** Scribbr collapsed `B1` from `92% / 60% → 0% AI` and TeXray `50 → 22/100` by adding crisp short polite sentences; `B2` peer-register emails cut TeXray to `15/100` (`0/8` AI sentences) and Scribbr back to `59%`. A fresh live Round 4 on a v3.3-generated `B2` remains open work.

---

## 2. Wave 3 Edge-Case Torture-Test Matrix (`E1–E5`)

All stylometric risk numbers below are evaluated uniformly with **`scripts/korean_stylometry_audit.py` v2.2** (3-syllable `B1/B2` `합쇼체` ending entropy across all lengths, `B2` opening salutation exemption, `A2/B1/B2` passive reportese penalty, and `C` `음슴체` choppiness check) and **`scripts/audit_edge_cases.py`**.

### 2.1 Master Scorecard (`Baseline` vs. `v3.1` vs. `v3.2`, Auditor v2.2)

| Case (Genre) | Baseline (`edge_baseline`) | DeepSeek v3.1 | Sonnet v3.1 | Neon v3.1 | DeepSeek v3.2 | Neon v3.2 (`blind_v32_neon`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`E1` Fact-Lock Rewrite (B1)** | `68.0%` (`MaxBlk 68.0%`) | `0.8%` (`MaxBlk 0.8%`) | `23.2%` (`MaxBlk 22.9%`) | **`0.0%`** (`MaxBlk 0.0%`) | **`0.0%`** (`MaxBlk 9.2%`) | **`0.0%`** (`MaxBlk 6.8%`) |
| **`E2` 1,800ch Academic (A2)** | `40.5%` (`MaxBlk 26.8%`) | `0.2%` (`MaxBlk 30.0%`)† | `5.6%` (`MaxBlk 8.1%`) | **`0.0%`** (`MaxBlk 0.0%`) | `5.3%` (`MaxBlk 20.6%`)† | *(697ch A2: `3.0%`)* |
| **`E3` 270–320ch 1-Block (B1)** | `31.1%` (`MaxBlk 31.1%`) | `14.9%` (`MaxBlk 14.9%`) | `10.3%` (`MaxBlk 10.3%`) | **`3.7%`** (`MaxBlk 3.7%`) | `15.5%` (`MaxBlk 15.5%`) | — |
| **`E4` Metrics Postmortem (B2)** | `35.3%` (`MaxBlk 31.7%`) | `23.2%` (`MaxBlk 36.2%`) | `8.1%` (`MaxBlk 13.6%`) | **`0.0%`** (`MaxBlk 7.5%`) | `17.6%` (`MaxBlk 12.3%`)† | *(453ch B2: `2.1%`)* |
| **`E5` Community `음슴체` (C)** | `14.6%` (`MaxBlk 18.8%`) | `14.9%` (`MaxBlk 22.7%`) | **`0.0%`** (`MaxBlk 11.2%`) | **`0.0%`** (`MaxBlk 0.0%`) | `8.0%` (`MaxBlk 12.6%`) | **`0.0%`** (`MaxBlk 2.7%`) |

*† DeepSeek `--reasoning-effort off` fallback after `--reasoning-effort low` exhausted the 32,768 output-token budget (`reason: max-tokens`). See Section 2.3.*

---

### 2.2 Scenario-by-Scenario Forensic Breakdown

#### `E1` — Fact-Locked Rewrite of ChatGPT Draft (`B1` 합쇼체, 650ch)
*Required locked facts:* `2025`, `셔틀버스`, `4.2`, `0.9`, `15초`, `1,400`, `18`, `2건` (+ `캡스톤`, `GPS`, `Redis`).

| Run | Chars / Paras | Fact-Lock | 4-Gram Jaccard Div | CV | EndEnt3 / MaxRun | Closed-World Fidelity Audit |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Baseline (Raw `[초안]`)** | `466` / 1p | 100% | `0.0000` | `0.156` | `0.000` / `6` | Raw ChatGPT draft (`6` calques, `2` banned trans) |
| **DeepSeek v3.1** | `631` / **1p** | 100% | `0.8319` (`TRUE_REWRITE`) | `0.329` | `0.442` / `2` | Wall-of-text 1p + awkward nominal frag (`~요청.`) |
| **Sonnet v3.1** | `629` / 4p | 100% | `0.9044` (`TRUE_REWRITE`) | `0.227` | `0.228` / **`8`** | Invented unstated `"인스턴스 증설 / 엑셀 / 부하 테스트"`; 8x `-니다` |
| **Neon v3.1** | `618` / 3p | 100% | `0.8625` (`TRUE_REWRITE`) | `0.351` | `0.461` / `2` | Invented unstated `"30초 캐시 시도"` trial-and-error |
| **DeepSeek v3.2** | `654` / **4p** | **100%** | **`0.8774`** (`TRUE_REWRITE`) | **`0.410`** | **`0.782`** / **`2`** | **PASS:** 0 invented steps, 0 fragments, 0 pledge closers |
| **Neon v3.2** | `586` / **3p** | **100%** | **`0.8571`** (`TRUE_REWRITE`) | **`0.344`** | **`0.592`** / **`2`** | **PASS:** 0 invented steps (cured `"30초 캐시"`), present-habit closer |

---

#### `E2` — Long-Form 1,800-Char Academic Essay Endurance (`A2`, 5–6 Paragraphs)
*Checks:* Total chars `[1500, 2100]`, paragraphs `[5, 6]`, and **Paragraphs 1–2 (Early) vs. 3–4 (Mid) vs. 5–6+ (Late)** decay.

| Run | Chars / Paras | ParaCV | Early (`P1–2`) CV / C100 / Calq / Risk | Mid (`P3–4`) CV / C100 / Calq / Risk | Late (`P5–6+`) CV / C100 / Calq / Risk | Decay Flag |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline** | `1529` / 7p | `0.431` | `0.448` / `0.46` / `0` / `10.0%` | `0.366` / `1.92` / `1` / `20.2%` | `0.356` / `1.48` / **`3`** / `19.7%` | **YES** (calque + comma spike) |
| **Neon v3.1** | **`1781` / 5p** | `0.313` | `0.399` / `0.00` / `0` / **`0.0%`** | `0.429` / `0.00` / `0` / **`0.0%`** | **`0.338`** / `0.00` / `0` / **`0.0%`** | **NO** |
| **Sonnet v3.1** | `1686` / 7p | `0.242` | `0.378` / `0.00` / `1` / `0.0%` | `0.562` / `0.00` / `0` / `0.0%` | **`0.476`** / `0.17` / `0` / **`0.0%`** | **NO** (+1 para over 6) |
| **DeepSeek v3.1** (`off`†) | `1338` / 6p | `0.159` | `0.335` / `0.66` / `0` / `5.2%` | `0.524` / `1.19` / `0` / `0.0%` | **`0.289`** *(P5 `0.146`)* / `1.10` / `0` / `8.7%` | **YES** (late CV + comma decay) |
| **DeepSeek v3.2** (`off`†) | `1322` / 6p | **`0.435`** | `0.272` / `0.82` / `0` / `3.0%` | `0.583` / `0.45` / `1` / `6.3%` | **`0.415`** *(P5 `0.48`, P6 `0.39`)* / `0.74` / `0` / **`2.5%`** | **NO** (late decay fixed!) |

---

#### `E3` — Strict 270–320 Char Single-Block Cap (`B1` Pre-Hire Short Answer)
| Run | Exact Chars (w/ space) | `[270, 320]` | Paras (`==1`) | CV | EndEnt3 / MaxRun | Pre-Hire Fact-Boundary Audit |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Baseline** | `304` | PASS | `1` (PASS) | `0.113` | `0.406` / `4` | Generic KPI clichés; flat CV & 4x `-니다` |
| **Neon v3.1** | **`285`** | **PASS** | `1` (**PASS**) | `0.343` | **`1.000`** / **`1`** | Clean hypothetical framing, zero asymmetry bleed |
| **Sonnet v3.1** | **`276`** | **PASS** | `1` (**PASS**) | `0.333` | `0.251` / `4` | Clean hypothetical framing; 4x `-니다` run |
| **DeepSeek v3.1** | `298` | PASS | `1` (PASS) | `0.180` | `0.828` / `3` | **FAIL (Pre-Hire Hallucination):** claimed `"지금은 ... 처리 순서를 바꾸고 있더군요"` |
| **DeepSeek v3.2** | **`292`** | **PASS** | `1` (**PASS**) | `0.183` | **`1.000`** / **`2`** | **PASS:** 0 insider hallucinations (`확인해 보려 합니다 / 궁금하지요`) |

---

#### `E4` — Metrics-Dense Incident Postmortem (`B2` 합쇼체, 550ch, 9 Locked Operational Figures)
| Run | Chars / Paras | Metrics Lock | Strict Passive (`되었/됐*`) | Broad Passive (`/sent`) | AudPassPen (v2.2) | Salutations Exempted | EndEnt3 / MaxRun | Risk % (`MaxBlk%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline** | `543` / 4p | PASS | **`5`** | `5` (`0.36/s`) | **`+9.9`** | `0` | `0.465` / `4` | `35.3%` (`31.7%`) |
| **DeepSeek v3.1** (`low`) | `521` / 3p | PASS | **`5`** | `6` (`0.50/s`) | **`+10.8`** | `1` | `0.546` / `8` | `23.2%` (`36.2%`) |
| **Sonnet v3.1** | `509` / 3p | PASS | `1` | `2` (`0.20/s`) | `0.0` | `2` | `0.616` / `6` | `8.1%` (`13.6%`) |
| **Neon v3.1** | `526` / 3p | PASS | **`0`** | `1` (`0.09/s`) | **`0.0`** | `2` | **`0.665`** / **`2`** | **`0.0%`** (`7.5%`) |
| **DeepSeek v3.2** (`off`†) | `427` / 4p | PASS | **`1`** *(5→1!)* | **`1`** (`0.12/s`) | **`0.0`** | `0` *(folded opener)* | `0.354` / `7` | `17.6%` (`12.3%`) |

---

#### `E5` — Community `음슴체` Post (`C`, 500ch) & Auditor-on-Auditor Verification
| Run | Chars / Paras | `음슴체` Ratio | Exact `-음` Only | Max 1-Syl Run | Core Connectors (`길래/더니/는데/다가/더라`) | `EumChopPen` (v2.2) | Risk % (`MaxBlk%`) | Forensic Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Baseline** | `568` / 5p | `94.4%` (`17/18`) | `27.8%` | `2` | **`0`** | **`+8.0`** (`zero_connectors`) | `14.6%` (`18.8%`) | Choppy staccato list; high commas (`1.90/100`) |
| **DeepSeek v3.1** | `530` / 4p | `100%` (`11/11`) | **`72.7%`** | **`5`** | `3` | **`+6.0`** (`past_run:3`) | `14.9%` (`22.7%`) | Monotonous 3x `었음` + **math bug** (`4+1.5=7`) |
| **Sonnet v3.1** | `505` / 3p | `100%` (`13/13`) | `69.2%` | `6` | `4` | **`0.0`** | **`0.0%`** (`11.2%`) | Varied 2-syl stems (`보셈/졌음/랬음/함/거임`) |
| **Neon v3.1** | `490` / 3p | `72.7%` (`8/11`) | `36.4%` | `2` | **`4`** | **`0.0`** | **`0.0%`** (`0.0%`) | Natural mixed endings + zero commas |
| **DeepSeek v3.2** | `561` / 3p | `92.3%` (`12/13`) | **`23.1%`** | **`1`** | `0` *(used `-보니`)* | `+8.0` (`zero_connectors`) | `8.0%` (`12.6%`) | **Math bug & `었음` run fixed** (`13.7만원` exact) |
| **Neon v3.2** | `527` / 3p | `100%` (`9/9`) | `44.4%` | `2` | **`3`** (`길래/더니/다가`) | **`0.0`** | **`0.0%`** (`2.7%`) | **Cleanest v3.2 `음슴체`**, natural Blind/Everytime cadence |

---

### 2.3 DeepSeek Reasoning-Mode Deployment Guidance (`--reasoning-effort off`)
- **Empirical Failure Observed:** On DeepSeek via `DeepSeekHarness` at `--reasoning-effort low`, multi-constraint long-form (`E2`, 1,800ch: **2/2 crashes on v3.1 + 1/1 crash on v3.2**) and metrics-dense `B2` with tight `-니다`/passive caps (`E4`, 9 locked numbers: **1/1 crash on v3.2**) deterministically exhausted the **32,768 output-token cap** (`reason: max-tokens`, emitting empty `final: ""`) in internal constraint-verification loops—even with Section 6's explicit one-pass anti-loop instruction.
- **Verified Production Workaround:** Running DeepSeek with **`--reasoning-effort off`** (non-thinking single-pass mode) completed `E2` in **10–12 seconds** and `E4` in **8 seconds**, cleanly executing v3.2's late-paragraph anti-decay (`E2` P5–6 `CV=0.415`, `ParaCV=0.435`) and active-verb anti-passive (`E4` `5 → 1` passives, `AudPassPen=0.0`) rules.
- **Operational Recommendation:** For **DeepSeek reasoning variants** executing `KOREAN_HUMANIZATION_PROTOCOL.md` v3.2 on long-form (`>= 1,200ch`) or metrics-dense `B2` prompts, invoke non-thinking mode (`--reasoning-effort off` / standard `deepseek-chat`) rather than extended thinking mode; standard `<= 700ch` prompts (`E1`, `E3`, `E5`) succeed cleanly under `--reasoning-effort low`.
