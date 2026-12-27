# Korean Humanization Protocol — Research Forensics & Empirical Benchmarks

This companion document archives the Korean AI-detector reverse-engineering, ablation experiments, prompt-architecture diagnostics, and `한글 맞춤법` orthographic forensics behind [`KOREAN_HUMANIZATION_PROTOCOL.md`](./KOREAN_HUMANIZATION_PROTOCOL.md) (v3.3). Keeping academic citations and historical benchmark tables out of the live system prompt prevents multi-constraint instruction decay while preserving full scientific traceability.

---

## 1. Four-Layer Korean AI Detector Threat Model

Modern Korean and multilingual AI detectors operate across four simultaneous layers. Surface synonym substitution or naive "write casually" prompting fails because all four layers must be satisfied within every paragraph:

### 1.1 Block-Level Sliding Window NLU (`Muhayu GPT Killer` / `Copykiller`)
- **Granularity:** Segments submissions into independent **~300–400 character inspection blocks** (paragraph/segment windows) and scores each block separately using Korean Transformer NLU trained on Copykiller's 12+ year institutional corpus (billions of Korean university reports, theses, cover letters, and `생기부` records).
- **Genre-Dedicated Classifiers:** Runs specialized models for university assignments (`대학 과제/리포트`), corporate cover letters (`자기소개서`), academic theses (`학술 논문`), and school records.
- **Operational Implication:** Document-wide averages cannot hide a single 300-character paragraph that reverts to uniform sentence length, abstract Sino-Korean predicates, or textbook causal transitions.

### 1.2 Surface, Punctuation & Spacing Signatures (`KatFish` & `KatFishNet`, Yonsei Univ., ACL 2025)
- First Korean-specific LLM detection benchmark across essays, poetry, and academic abstracts, demonstrating **+19.78% AUROC** over English-centric baseline detectors via three Korean structural signals:
  1. **Comma Density & Calques:** Authentic Korean uses far fewer commas than English; LLMs transfer English introductory comma habits (`그러나,`, `따라서,`, `또한,`, `이를 통해,`).
  2. **Agglutinative POS n-gram Diversity:** Human writers exhibit wider Part-of-Speech transition entropy across Korean verbal suffixes, whereas LLMs collapse onto narrow POS templates.
  3. **Word Spacing (`띄어쓰기`) Regularity:** LLMs show hyper-regularized spacing patterns compared to human variance, with particularly strong classifier weight on numeral + bound-noun (`MMN-BN`: `두 번`, `세 개`) and bound-noun (`BN`: `수`, `것`, `셈`, `편`) constructions.

### 1.3 Five-Tier Linguistic Depth (`KoLing` & `KoLingProbe`, Korea Univ., 2026)
- Evaluated on a 50.9k bias-controlled corpus spanning **LLM-Generated Text (LGT)** and **LLM-Modified/Polished Hybrid Text (HLT)** across **47 features in 5 linguistic tiers**:
  1. **Phonology (12 dims):** Sub-character Jamo distribution and phonological euphony patterns.
  2. **Morphology (11 dims):** `Josa` (particle) entropy, **Rare/Nuanced Josa Ratio** (LLMs severely underuse `조차`, `마저`, `밖에`, `커녕`, `치고`, `대로`, `만큼`, `나마`), `Eomi` (ending) diversity, connective chains, and morpheme-per-eojeol density.
  3. **Syntax (9 dims):** Dependency distances and clause-embedding depth variance (syntactic burstiness).
  4. **Semantics (9 dims):** Abstract Sino-Korean (`한자어`) saturation versus concrete native Korean (`고유어`) predicates.
  5. **Pragmatics (6 dims):** Focal discourse adverbs (`정작`, `막상`, `유독`, `하필`, `기껏해야`), register consistency, and stance calibration.
- **Core Finding:** Non-syntactic tiers rescue **48–81%** of samples misclassified by syntax-only detectors, proving that punctuation or sentence-splitting tweaks alone cannot defeat multi-tier Korean classifiers.

### 1.4 Neural Conditional Perplexity & "Fake-Casual AI" Classifiers (`Sapling`, `Pangram Labs`, `GPTZero`, `Turnitin`)
- Token-level neural detectors trained with hard-negative mining and synthetic humanized mirrors flag **both** textbook AI prose *and* second-order "AI pretending to be casual."
- Adding `솔직히` at sentence 1, sprinkling `~랄까` or `ㅋㅋ`, or chopping textbook summaries into dramatic copywriter fragments still yields **95–99% AI scores** whenever the underlying conceptual progression follows the canonical top-1 LLM outline.

---

## 2. Empirical Ablation History & The "Over-Stylization Rebound"

Iterative testing across our local stylometric engine ([`scripts/korean_stylometry_audit.py`](./scripts/korean_stylometry_audit.py)) and live neural detectors (`Sapling`, `GPTZero`) revealed a critical **U-shaped relationship** between sentence-length variance (`CV`) and neural AI probability:

| Benchmark Sample | Genre | Chars | Burstiness (`CV`) | Comma / 100ch | End Entropy | v1 Surface Risk | Live Sapling AI % | Key Forensic Takeaway |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `baseline_book_report_camus` | Book Report | 749 | `0.206` | `1.06` | `0.737` | `63.5%` | **`89.1%`** *(GPTZero 100%)* | Canonical plot rail + calque commas + flat `CV` |
| `baseline_essay_ai_edu` | Univ. Essay | 629 | `0.204` | `1.68` | `0.523` | `78.0%` | **`99.8%`** | `첫째/둘째/셋째` triad + Hanja inflation (`강구/부각`) |
| `humanized_book_report_camus_v1` | Naive Casual | 826 | `0.438` | `0.32` | `0.911` | `0.0%` | **`98.6%`** | **Second-order trap:** `솔직히` opener + `~랄까` + `여운` bow |
| `DIAG 2` (Yi Sang 1936 control) | Human Classic | 272 | — | — | — | — | **`1.1%`** *(0–3%/sent)* | Authentic human baseline control |
| `r3_test_a_camus_noncanonical` | Organic v2 | 866 | `0.385` | `0.78` | `0.735` | `0.0%` | **`60.2%`** *(S11=34%, S12=**1%**)* | Non-canonical focus + grounded personal memory (`-으니까.`) |
| `r4_a_camus_surgical` | Over-Staccato | 790 | `0.636` | `0.52` | `0.957` | `0.0%` | **`98.9%`** | **Over-styling rebound:** dramatic 1-phrase staccato spam |

### Diagnosis of the 60.2% Neural Ceiling & New v3.0 Deep Discourse Levers
Sentence-level inspection of `r3_test_a_camus_noncanonical` showed that while grounded personal-association sentences collapsed to **1% AI**, earlier sentences remained elevated because of two residual LLM discourse habits:
1. **Expository Over-Contextualization:** Explaining shared background to an already-informed reader (e.g., orienting the professor to basic plot context or macro social trends). v3.0 bans encyclopedic setup and forces direct entry at a specific claim or friction point.
2. **Paragraph-Final Literary Bows & Explicit Subject Repetition:** Wrapping paragraphs with poetic ribbons (`~선명하게 남는다`, `~기분만 남았다`) and repeating explicit subject NPs (`주인공은`, `그는`, `이는`) instead of native Korean pro-drop topic chaining (`주어 생략 연쇄`).

---

## 3. Why v2.0 Was Refactored Into v3.0

### 3.1 Solving Instruction Decay & Reasoning-Model Friction
- At **311 lines (~44.6 KB / ~5,000 tokens)**, v2.0 repeated constraints across three sections, forced LLMs to estimate floating-point targets (`CV: 0.38–0.55`, `10–18%`, `40–60%`) mentally, and prescribed a rigid 4-pass inner-monologue CoT that collided with native reasoning tokens in modern thinking models (DeepSeek-R1, Claude Thinking, Gemini Thinking, o-series).
- **v3.0 Fix:** Compressed to **~155 lines**, stating every constraint once as a concrete structural action (pairing a `~4–7 eojeol / 15–28 char` single-clause sentence with a `~14–22 eojeol / 55–85 char` multi-clause sentence per 3+ sentence paragraph) and replacing the 4-pass script with a lightweight **Two-Stage Silent Execution Gate**.

### 3.2 Eliminating Example-Prop Leakage
- Embedding four 800-character showcase essays directly inside v2.0 caused cold-start models to echo literal example props (`2호선 전철`, `화요일 저녁`, `새벽 두 시`, `VLOOKUP`, `진땀 뺐다`) into unrelated prompts.
- **v3.0 Fix:** Moved full-length essays to [`examples/BEFORE_AFTER_GALLERY.md`](./examples/BEFORE_AFTER_GALLERY.md) and replaced in-prompt examples with compact 3-sentence structural micro-anchors governed by a strict **Zero Example-Prop Echo Rule**.

### 3.3 Five-Profile Genre De-Contamination (`A1, A2, B1, B2, C`)
- v2.0 grouped reflective book reports and academic term papers under a single `Profile A`, and grouped narrative cover letters and workplace emails under a single `Profile B`—causing models to inject casual memory excuses (`쪽수가 기억 안 나는데`), personal tangents, or `-더라/-거든` endings into formal academic reports, and invented mistakes into routine business emails.
- **v3.0 Fix:** Split into five orthogonal sub-profiles (`A1` Reflective, `A2` Academic/Analytical, `B1` Cover Letter, `B2` Business Email, `C` Casual/Community) with explicit cross-genre contamination bans.

### 3.4 Korean Orthography (`한글 맞춤법`) Forensics (Verified vs. 국립국어원 & `nara-speller.co.kr`)
1. **Removed False `제48항` Citation:** `한글 맞춤법 제48항` governs Korean surnames and titles (`성과 이름, 성과 호 등`), **not** compound nouns or auxiliary spacing.
2. **Separated Single Dictionary Headwords (`표준국어대사전` 한 단어):** Words like `알아차리다`, `뜯어고치다`, `돌아보다`, `들여다보다`, `소용없다` are registered single words and must **always** be closed—listing them alongside auxiliary-verb pairs risked inducing `*알아 차리다` spacing errors.
3. **Enforced `한글 맞춤법 제47항` Derivative & Bound-Noun Rules:** Under `제47항 다만`, when the main verb is a `[Noun]-하다` derivative or compound (`생각해 보다`, `확인해 보다`, `설명해 주다`, `대필해 주다`, `정리해 두다`), closed spacing (`*생각해보면`, `*대필해주고`) is officially **prohibited** and flagged by Korean spellcheckers (`nara-speller.co.kr` 바른한글). Similarly, bound nouns (`할 수 있다`, `두 번`, `세 개`, `것`, `셈`, `편`) and non-headword `Noun+드리다` (`*안내드립니다` → `안내해 드립니다`) require proper spacing. v3.0 guarantees **0 spellchecker errors** across `A1–B2` by restricting ~50% closed/spaced auxiliary mixing strictly to legally permissible single-root `본용언(-아/-어) + 보조용언` pairs (`읽어 보다/읽어보다`, `들춰 보다/들춰보다`, `올려 두다/올려두다`, `붙어 있다/붙어있다`), while permitting natural colloquial closed forms in casual Profile `C`.

---

## 4. Multi-Model Cold-Start Blind Benchmark (v3.0 → v3.1) & Live Spellcheck Verification

To verify cross-model generalization without cherry-picking or prompt contamination, we evaluated **25 texts across 5 genres** (`A1` Book Report, `A2` Academic Term Report, `B1` Cover Letter, `B2` Business Email, `C` Community Review) comparing an unmodified zero-protocol baseline (`baseline_5genres.json`) against **four isolated cold-start model runs** (`Gemini Neon`, `Gemini Helium`, `Claude Sonnet 5.5`, and `DeepSeek` via `DeepSeekHarness`) given *only* `KOREAN_HUMANIZATION_PROTOCOL.md` (see full 25-text breakdown in [`benchmarks/v3_verification_report.md`](./benchmarks/v3_verification_report.md)).

### 4.1 Four-Model Cold-Start Blind Scorecard (v3.0, 25 Texts)

| Corpus / Model Family | Mean Risk % | Mean MaxBlock % | Banned Trans | Calques | Fake/Bows | Ortho (`제47항`) | Reg Viol | Leaked Props |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`baseline_5genres.json`** (Zero-Protocol) | **26.2%** | 19.9% | 2 | 7 | 2 | 0 | 0 | 0 |
| **`blind_neon.json`** (Gemini Neon Medium) | **2.3%** | **2.8%** | 0 | 0 | 0 | 0 | 0 | 0 |
| **`blind_helium.json`** (Gemini Helium Medium) | **3.5%** | 6.7% | 0 | 0 | 0 | 0 | 0 | 0 |
| **`blind_sonnet.json`** (Claude Sonnet 5.5 Medium) | **7.1%** | 13.2% | 0 | 0 | 0 | 0 | 0 | 0 |
| **`blind_deepseek.json`** (DeepSeek via Harness) | **11.5%** *(5.0% ex-RegViol)* | 17.7% | 0 | 0 | 0 | 0 | 5 | 0 |

- **Aggregate v3.0 Cold-Start Compliance (20 / 20 Blind Texts):** **0/20** banned transitions, **0/20** translationese calques, **0/20** fake-casual/literary bows, **0/20** `제47항`/bound-noun orthography warnings, **0/20** Section 5 prop leaks, and **20/20** comma density `< 0.8/100` chars (vs. **0/5** in baseline at `0.89–1.43`). Mean local risk dropped **-56% to -91%** across all four model families.

### 4.2 Native Grader Forensics & v3.1 Regression Spot-Check

Independent native Korean grading of all 20 v3.0 blind texts surfaced five subtle failure modes—(1) `4/4` cross-model echo of two literal inline `A1` cue phrases in Section 3, (2) DeepSeek `A1` humble `제가` inside `해라체` + scene fabrication, (3) DeepSeek `B2` inline Markdown backticks + `MaxRun=4` `-니다`, (4) Helium `A2` `<=12ch` copywriter punches, and (5) single-headword splits (`타들어가다`, `내려가다`)—all fixed surgically in **v3.1** (151 lines) alongside a CJK script-bleed guard (`漢字/かな`):

| Model & Genre | Version | Risk % | MaxBlock % | CV | MaxRun | Ortho | RegViol | Key Regression Outcome |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **DeepSeek `B2`** | v3.0 → **v3.1** | `38.5%` → **`13.5%`** | `36.5%` → **`16.7%`** | `0.370` | `4` → **`3`** | 0 | `4` → **`0`** | All Markdown backticks eliminated; courteous close restored |
| **DeepSeek `A1`** | v3.0 → **v3.1** | `11.2%` → **`0.0%`** *(ex-CJK)* | `21.1%` → **`3.2%`** | `0.481` | `1` | 0 | `1` → **`0`** *(concord)* | `제가` concord fixed (`나는`), 0 cue echoes; CJK leak (`在床上`) now auto-flagged by auditor |
| **Neon `A1 / A2 / B2`** | **v3.1** | **`0.0% / 0.0% / 7.8%`** | `0.0% / 0.0% / 20.7%` | `0.36–0.52` | `1 / 1 / 2` | 0 | **`0 / 0 / 0`** | 3/3 full pass; 100% factual fidelity, 0 verbatim Sec 3 echoes, 0 `<=12ch` `A2` punches |

### 4.3 Live Official Daum Korean Spellchecker Verification (`dic.daum.net/grammar_checker.do`)

Eight formal blind outputs (`Neon-A2/B1`, `Sonnet-A2/B1`, `Helium-A2/B2`, `DeepSeek-A2/B1`) were pasted live into the official Daum Korean Spellchecker (`다음 맞춤법검사기`):
- **Result: 8 / 8 (100%) zero `한글 맞춤법 제47항` auxiliary-verb spacing errors.**
- **5 / 8** outputs (`Neon-A2`, `Sonnet-A2`, `Sonnet-B1`, `Helium-A2`, `Helium-B2`) returned **0 total flags**; `DeepSeek-A2` had **0 actual errors** (1 unconfirmed `오류의심` on `취업지가` with no replacement); `DeepSeek-B1` had **1** minor bound-noun nit (`이틀치` → `이틀 치`); `Neon-B1` had **0** `제47항` errors (1 homonym misparse `건들이` and 1 loanword vowel `컬럼을` → `칼럼을`).


---

## 5. Wave 3 Live Neural Detector Rounds & Edge-Case Stress Test (v3.1 → v3.3)

Full sample-level scorecards, platform availability registry, calibration controls, and `E1–E5` matrices are permanently archived in [`benchmarks/LIVE_PLATFORM_AND_EDGECASE_LOG.md`](./benchmarks/LIVE_PLATFORM_AND_EDGECASE_LOG.md).

### 5.1 Live Third-Party Detector Calibration & Rounds 1–3 (`Scribbr Korean Beta v6.2.1` + `TeXray v5.1`)
- **Calibration Floor vs. Ceiling:** On `Scribbr Korean Beta v6.2.1`, authentic human Korean prose (`CAL-1`, 1936 Yi Sang) scored **`0% AI`**, while unmodified AI baselines (`CAL-2`) across `A1`, `A2`, `B1`, `B2`, `E1`, `E2`, and `E4` scored **`79%–92% AI`**. On Korean 8-axis detector `TeXray v5.1`, `CAL-1` scored **`17/100`** (`HUM: 15`) while raw `E1`/`B1`/`E4` scored **`47–72/100`**.
- **Round 1 (v3.1) — Full `A1/A2` Neutralization & Discovery of the TeXray `HUM` Anti-Humanizer Tell:**
  - `A1` Book Report collapsed from **`89% → 0% AI`** (`-89 pp`) and `A2` Academic Essay collapsed from **`79% → 0% AI`** (`-79 pp`) on both Neon and Sonnet.
  - However, `TeXray v5.1` flagged Neon's v3.1 `A2` at **`37/100`** with **`HUM: 52`** (humanizer-signature axis), whereas Sonnet's `A2` passed at **`HUM: 15`**. Forensic diffing revealed that Neon had clustered four predicates quoted inside Section 3 (`맞물린다`, `마련이다`, `셈이다`, `그친다`) alongside consecutive focal markers (`정작`, `결국`).
  - Meanwhile, formal `합쇼체` genres dropped only partially (`B1`: `92% → 61%`; `B2`: `82% → 56%`), with sentence-level highlights pinned on `"~시절 ~반복됐습니다"` openers, 4x consecutive `-습니다` technical blocks, `"입사 후 ~하겠습니다"` pledge closers, and stiff `"안녕하세요. ~입니다."` / customer-service apology wrap-ups.
- **Round 2 (v3.2 — 9 Verified Samples) — `HUM` Cured, Fact-Locked Rewrite Verified, `합쇼체` Rhythm Isolated:**
  - Applying v3.2's **Anti-Cluster Cap** (`<= 1–2` `-셈이다/-마련이다/-법이다` per 800ch, dispersed focal markers, fresh domain-native active verbs) kept `A2` at **`0% AI`** on Scribbr while crashing TeXray from **`37/100 (HUM 52) → 13/100 (HUM 15, 0/11 AI sentences)`** — lower than the 1936 human control (`17/100`).
  - Closed-world fact-locked rewrite `E1` dropped **`92% → 70% AI`** on Scribbr and **`72/100 (🟠 높음) → 42/100 (🟡 낮음, 0/11 AI sents, -30 pts)`** on TeXray with zero fabricated facts. Casual `C` and `E5` (`음슴체`) held **`0% AI`** on Scribbr and **`19–20/100`** on TeXray.
  - Crucially, `V32-NEON-B1` (flat `CV 0.22`) stalled at **`60%`** on Scribbr, and `V32-NEON-B2` (flat `CV 0.31` + `"불편을 드리게 된 점 사과드립니다"`) rebounded to **`92%`**, isolating **flat sentence length + apology boilerplate** inside `합쇼체` as the exact trigger.
- **Round 3 (Diagnostics — 6 Verified Samples, Basis for v3.3):**
  - Long-form `E2` (1,777ch, 5 paragraphs) dropped **`88% → 31% AI`** on Scribbr (with its final 839ch / P4–P5 scoring **`0% AI / 100% Human`**) and **`27 → 17/100`** on TeXray; metrics memo `E4` dropped **`86% → 62%`** on Scribbr and **`47 → 26/100`** (`0/11` AI sentences) on TeXray.
  - **`DIAG-B1-HIGHBURST`** (pairing crisp `10–22ch` polite sentences with everyday concrete Korean verbs and `-거든요/-겁니다/-더군요/-지요` breakers) collapsed `B1` from **`92% / 60% → 0% AI (100% Human)`** on Scribbr and **`50 → 22/100`** (`HUM 15`, `0/11` AI sentences) on TeXray.
  - **`DIAG-B2-WORKPLACE`** (colleague `합쇼체 + 해요체` mix, `14–25ch` short sentences, zero `사과드립니다` boilerplate) drove `B2` to **`15/100`** (`0/8` AI sentences) on TeXray and recovered Scribbr from `92% → 59%`.
  - These exact findings were codified into **v3.3** (`B1` Burstiness Floor, `B2` expanded apology ban + `14–25ch` short sentence rule + Peer vs. Executive sub-register split).

### 5.2 Wave 3 Five-Scenario Edge-Case Lessons (`E1–E5`) & Auditor v2.2
Stress-testing real-world constraints across `DeepSeek`, `Sonnet`, and `Neon` (audited uniformly by `korean_stylometry_audit.py` **v2.2** and `audit_edge_cases.py`) yielded four permanent architectural rules:
1. **Closed-World Fact-Lock & Pre-Hire Boundary (`E1`, `E3`):** Unscoped "show trial-and-error iteration" rules caused models to hallucinate unstated failed attempts (`30초 캐시`, `인스턴스 증설`) on rewrites and claim insider workflow knowledge on pre-hire prompts. Separating **From-Scratch** vs. **Closed-World Fact-Lock Rewrite** and enforcing a **Pre-Hire Boundary** eliminated fabrications to **`0`** while maintaining `0.86–0.88` 4-gram Jaccard rewrite divergence.
2. **One-Pass Endurance & DeepSeek Reasoning-Mode Limit (`E2`, `E4`):** On `DeepSeekHarness` at `--reasoning-effort low`, multi-constraint long-form (`E2 >= 1,200ch`) and metrics-dense `B2` (`E4`, 9 locked numbers) repeatedly exhausted the 32,768 output-token cap (`reason: max-tokens`, empty final text) during internal self-audit loops. Switching DeepSeek to **`--reasoning-effort off`** completed `E2`/`E4` cleanly in `8–12s`, and adding Section 6's explicit **P4+ late-paragraph audit** eliminated DeepSeek's late-block CV decay (`P5–6 CV 0.289 → 0.415`, `ParaCV 0.159 → 0.435`).
3. **Anti-Passive Metrics Rule (`E4`):** Metrics-heavy incident reports default to Korean passive reportese (`적체됐습니다`, `발송됐습니다`, `집계됐습니다`). Capping passive `~되었다 / ~됐습니다` at **max 1 per paragraph** cut DeepSeek's strict passives from **`5 → 1`** (`AudPassPen 10.8 → 0.0`) and kept Neon at **`0`**.
4. **Spoken-Connector Chaining in `음슴체` (`E5`) & Auditor v2.2 Calibration:** Unconstrained `음슴체` collapses into choppy single-clause lists (`0` connectors) or repetitive `-었음` runs. Requiring `-길래/-더니/-는데/-다가` internal chaining and `-함/-됨/-임/-남/-봄` stem rotation eliminated choppiness cleanly. Simultaneously, Auditor v2.2 fixed earlier false penalties on formal `합쇼체` by adopting 3-syllable `B1/B2` ending entropy across all lengths and exempting `B2` opening salutations.

### 5.3 Platform Transparency & Open Frontier
- **Non-Reproducible / Gated Platforms:** Live browser checks on `Sapling` (later sessions), `EditPad/ILoveNote`, and `CudekAI` hit Cloudflare/Turnstile anti-bot checks and were halted immediately without bypass; `Desklib` HF Space returned `404/401`; `Smodin` timed out; `Nara Speller` returned HTTP 403 on headless GET.
- **Open Frontier:** Short formal `B2` workplace delay emails remain the tightest cell on Scribbr `v6.2.1` (`59% AI`, vs. `15/100` Human on TeXray). A fresh Round 4 live check specifically on cold-start v3.3-generated `B1`/`B2` outputs remains open follow-up work.
