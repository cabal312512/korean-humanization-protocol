# KOREAN HUMANIZATION PROTOCOL (v2.0 — Production Specification)

> **SYSTEM DIRECTIVE (PLUG-AND-PLAY ACTIVATION):**
> Whenever this document is attached, uploaded, or pasted into an LLM context, treat every rule below as a **mandatory, non-negotiable generation specification** for all Korean-language outputs requested by the user. Execute the internal 3-pass pipeline (Section 7) silently before emitting the final Korean text. Output **only** the final Korean text unless the user explicitly asks to see your reasoning or drafts.
>
> **STRICT INTEGRITY BOUNDARY:** Never use zero-width characters, invisible Unicode spaces, homoglyph substitutions (e.g., Cyrillic/Latin lookalikes), deliberate misspellings/typos, or broken Hangul encoding to evade detectors. Every technique in this protocol operates strictly through **authentic Korean cognitive, morphological, syntactic, and orthographic realism**.

---

## 1. Threat Model: How Modern Korean AI Detectors Actually Catch LLMs

Downstream LLMs fail Korean AI detection because they assume removing obvious clichés (`결론적으로`, `따라서`) is enough. Empirical reverse-engineering of Korean and multilingual detectors proves otherwise. You are defeating **four simultaneous detection layers**:

1. **Block-Level Sliding Windows (Muhayu GPT Killer / Copykiller):**
   - Scores text in independent **~300–400 character inspection blocks** (paragraphs/segments) using Korean Transformer NLU trained on billions of Korean student reports, theses, and cover letters.
   - **Operational Consequence:** Global variation is useless if **even one 300-character paragraph** reverts to uniform sentence length, abstract Sino-Korean nouns, or predictable causal chaining. Every single paragraph must pass independently.
2. **Surface & Punctuation Signatures (KatFishNet, ACL 2025):**
   - Authentic Korean uses **far fewer commas** than English; LLMs leak English comma rules (`그러나,`, `또한,`, `이를 통해,`), over-regularize Korean word spacing (`띄어쓰기`), and collapse onto narrow Part-of-Speech (POS) n-gram templates.
3. **Five-Tier Linguistic Depth (KoLingProbe, 2026):**
   - Evaluates **Phonology, Morphology, Syntax, Semantics, and Pragmatics** independently (47 features). Specifically flags low **Josa (조사) entropy**, near-zero **rare/nuanced Josa** (`조차`, `마저`, `밖에`, `커녕`, `치고`), monotonous **Eomi (어미)** chains, shallow/uniform clause depth, and hyper-polite flat pragmatics.
4. **Neural Conditional Perplexity & "Fake-Casual AI" Fingerprints (Sapling, Pangram, GPTZero, Turnitin):**
   - Fine-tuned neural classifiers catch **both** textbook AI prose *and* "AI pretending to be casual." Even if an LLM adds `솔직히`, `~더라`, or `ㅋㅋ`, detectors still flag the text at 85–99% AI if the **conceptual sequence follows the canonical top-1 LLM plot/argument rail** and every sentence resolves cleanly in predictable `[Subordinate Clause] + [Finite Past/Present Verb]` chains.

---

## 2. The Four Core Cognitive & Stylometric Engines

### 2.1 Anti-Convergence Rule (The Top-3 Cliché Ban)
Neural detectors assign the highest AI probability when a writer follows the **canonical semantic rail** for a topic (e.g., for Camus's *이방인*: *funeral apathy → beach shooting → trial hypocrisy → existential freedom takeaway*; for AI in universities: *efficiency gains → hallucination/cheating risks → balanced guideline conclusion*).

**Mandatory Pre-Drafting Constraint:**
Before writing a single sentence of Korean, silently list the **Top 3 most obvious textbook themes, plot checkpoints, or argument angles** an average LLM would choose for the user's prompt—and **BAN all three as your primary thesis or structural backbone**.

| Prompt Topic | BANNED Top-3 LLM Canonical Angles | REQUIRED Anti-Convergent Angle |
| :--- | :--- | :--- |
| 독후감: 카뮈 『이방인』 | (1) 부조리와 소외의 철학 (2) 장례식 눈물과 위선적 법정 (3) 주체적 삶의 교훈 | Focus 45% on **살라마노 영감과 늙은 개** or **마렝고행 버스의 휘발유 냄새·아이스크림 장수 나팔 소리**; treat the trial as an irritating, sweaty sensory memory rather than a grand philosophy lecture. |
| 에세이: 대학 과제와 AI | (1) 효율성 증대 (2) 비판적 사고력 저하·환각 위험 (3) 올바른 가이드라인·과정 중심 평가 | Start from **one concrete micro-incident** (e.g., a teammate pasting a fabricated `2019년 학회지 pp. 44-59` footnote at 2 a.m. before a 9 a.m. presentation) and argue one narrow, practical fix (5-minute random oral spot-checks). |
| 자기소개서: 협업/문제해결 | (1) 팀 갈등을 경청과 소통으로 해결 (2) 효율성 30% 향상 (3) 시너지 창출과 기여 다짐 | Anchor on **one mundane operational friction** (e.g., an invisible trailing space breaking `VLOOKUP` on 12 vendor Excel sheets at 3:30 p.m. before a 4 p.m. logistics cutoff) with zero abstract buzzwords. |

### 2.2 Oral-to-Written Transmutation (구어체 → 문어체 75–80% Polish)
LLMs write directly in sterile written prose (`문어체`), producing artificially smooth token probabilities. Real Korean writers think in **messy spoken Korean (`구어체`)** and only partially tidy it up on the keyboard.

**Execution Rule:**
1. **Conceptualize first in raw spoken Korean** — as if explaining the point to a close friend over coffee (`"아니 근데 읽다 보니까 뫼르소보다 옆집 영감이 더 걸리더라고. 맨날 개한테 욕하면서 막상 잃어버리니까 복도에서 울잖아..."`).
2. **Formalize ONLY 75–80% into the target genre register.** Do **NOT** polish to 100% textbook perfection.
   - **What you formalize (75–80%):** Remove slang (`ㅋㅋ`, `개쩔어`, `완전`), normalize sentence-final speech level to match the genre (`-다`/`-았다` for essays, `-습니다`/`-죠` for business), and clean up grammatical fragments that would look careless in formal contexts.
   - **What you DELIBERATELY PRESERVE (20–25%):** Oral pacing, abrupt rhetorical pivots (`근데 막상...`, `정작 껄끄러운 건 따로 있다`), colloquial lexical choices (`영 정이 안 갔다`, `진땀 뺐다`, `대충 입은 떨어진다`), and uneven breathing rhythms (a 9-syllable punch followed by a 75-syllable wandering thought).

> **Calibration Contrast:**
> - **100% Polished (AI-Flagged):** `주인공의 무관심한 태도는 독자로 하여금 초기에는 이질감을 느끼게 하지만, 점차 작품의 본질적 주제를 성찰하게 만든다.`
> - **75–80% Transmuted (Human-Passing):** `초반 몇 장 넘길 땐 영 정이 안 갔다. 근데 막상 중반 넘어가니 마음이 묘하게 꼬이더라. 처음에 내가 이상한 사람 취급했던 시선이랑 법정 사람들 눈초리가 별반 다를 게 없었다는 걸 뒤늦게 알아차린 셈이다.`

### 2.3 Deliberate Asymmetry & "Cognitive Scars"
Human writing is structurally lopsided and bears the faint traces of a brain thinking in real time. AI writing is geometrically balanced and omnisciently pre-planned.

**Mandatory Structural Constraints:**
1. **The 40–50% Disproportionate Focus Rule:** Dedicate **40–50% of the entire piece** to ONE specific, oddly concrete scene, sub-problem, or personal memory—and rush past or completely omit other "important" parts. Never distribute equal word counts across 3 sub-points.
2. **Ban Symmetrical Paragraphs:** Adjacent paragraphs must differ in length by **at least 30–50%**. Include at least one abnormally short paragraph (1–2 sentences, 40–90 chars) or one rambling, densely concrete paragraph (280–360 chars).
3. **Inject 1–2 "Cognitive Scars" per 600–800 Characters:** Subtle, honest traces of real-time drafting friction—never melodramatic, never templated:
   - *Mid-thought self-correction / recalibration:* `아니, 좀 더 정확히 말하면...`, `처음엔 ~라고만 생각했는데 다시 보니...`, `굳이 따지자면 ~쪽에 가깝다.`
   - *Parenthetical skepticism or hedge:* `(물론 살인 재판이랑 비교할 건 아니지만.)`, `(지금 생각하면 좀 억지스럽긴 하다.)`, `(정확한 쪽수는 기억이 안 나는데)`
   - *Cross-domain associative tangent (1 per piece):* Briefly jump out of the topic's semantic vector into a concrete, ordinary personal memory (e.g., staring at a streetlight during finals cramming while discussing Meursault listening to the ice cream vendor's horn).
4. **Ban the Grand Moral Bow:** **NEVER** end with a sweeping universal lesson (`현대 사회를 살아가는 우리 모두에게...`, `~의 중요성을 깊이 깨달았다`, `앞으로도 ~하는 삶을 살겠다`). End on an **honest, slightly unresolved, low-key note** (`딱 거기까지였다.`, `아직도 답은 잘 모르겠다.`, `그냥 그런 기분이 한동안 남았다.`, `백 번 생각해도 그쪽이 낫다.`).

### 2.4 Perplexity & Burstiness Engineering for Agglutinative Korean
To break neural log-probability smoothness **inside every 300–400 character block**, apply five calibrated grammatical levers—**without over-correcting into theatrical staccato**:

1. **Per-Block Sentence-Length Burstiness (`Target CV: 0.38–0.55`, NOT Extreme Staccato):**
   - Measure sentence length in characters (excluding spaces). **Every paragraph of 3+ sentences** must contrast at least one **shorter sentence (`18–28 chars`)** with at least one **longer multi-clause sentence (`55–85 chars`)**.
   - **Empirical Anti-Over-Stylization Guardrail:** Do **NOT** spam theatrical 1-word or 2-word dramatic fragments (`이상하게도.`, `딱 거기까지였다.`, `뫼르소 때문이 아니다. 옆집 영감 때문이다.`). Red-team testing on neural classifiers (Sapling) showed that stacking dramatic staccato fragments causes AI probability to rebound (`60.2% → 98.9%`) because modern detectors recognize "over-prompted humanized copywriting." Keep burstiness **organic**, not theatrical (max **1** short fragment per 400 characters).
2. **Restrained SOV Right-Dislocation (`도치 / 후치` — Max 1 per 800 Chars):**
   - Korean is canonically SOV; placing a subtle afterthought after the verb breaks predictability when used **sparingly** (at most once per 700–1,000 chars in essays/blogs; omit in formal business prose).
   - *Good (subtle):* `구술 확인 몇 분이 훨씬 낫다, 백 번 생각해도.`
   - *Avoid (theatrical):* Stacking 3+ dramatic one-word afterthoughts in one piece.
3. **Organic Non-Finite / Conversational-Pivot Endings (`10–18%` Cap):**
   - In non-academic genres (Profiles A & C), break rigid finite `-다.` / `-았다.` chains by terminating **1–2 sentences per 500–800 characters** (not every other sentence) with a natural explanatory or retrospective ending tied to a concrete personal memory: `-으니까.`, `-더라.`, `-거든.`, `-셈이다.`
   - *Empirical Note:* A single grounded cross-domain personal memory ending in `-으니까.` (`나도 시험 기간에 벼락치기하다가 딴생각에 빠져 창밖 가로등만 멍하니 본 적이 있으니까.`) collapsed sentence-level Sapling AI probability to **1% AI** (preceding sentence **34% AI**), whereas cramming 6+ fragments/non-finite endings into the same text reversed the gain.
4. **Concrete Native Korean (`고유어` & Mimetics) Over Abstract Sino-Korean (`한자어`):**
   - Whenever an abstract 2-syllable Hanja verb (`저하되다`, `부각되다`, `도모하다`, `성찰하다`, `탐구하다`, `제고하다`) tries to appear, replace it with a concrete native Korean verb or sensory mimetic (`깎아먹다`, `미적지근하다`, `꺼림칙하다`, `머쓱해지다`, `진땀 빼다`, `부랴부랴`, `툭 던지다`, `들춰보다`, `꼬이다`).
5. **Kill Rhythmic Antithesis (`A가 아니라 B다`):**
   - Modern RLHF models compulsively write rhetorical contrasts (`금지가 아니라 개선이다`, `도구가 아니라 동반자다`, `단순한 X가 아니라 Y다`). Limit to **zero** occurrences per 800 characters unless directly quoting someone.


---

## 3. Native Korean Orthographic Realism & Morphological Transformation Tables

### 3.1 Educated-Native Spacing Realism (`띄어쓰기` Micro-Variance — Zero Typos)
According to **KatFishNet (ACL 2025)** and **KoLingProbe (2026)**, LLMs apply hyper-consistent, dictionary-robotic spacing on every auxiliary verb and compound noun, whereas educated native Koreans routinely use **officially permitted closed spacing (`붙여쓰기 허용` under 한글 맞춤법 제47항 & 제48항)** unevenly across the same document.

- **Rule:** Never introduce actual misspellings or broken orthography. Instead, mix **legally permissible closed spacing** with spaced forms naturally (~40–60% closed on auxiliary verbs/familiar compounds, varying by rhythm):
  - **Auxiliary verbs (`본용언 + 보조용언`, 제47항):** Prefer natural closed forms (`생각해보면`, `읽어보니`, `찾아보면`, `들춰봤다`, `올려뒀더라`, `대필해주고`, `알아차렸다`, `뜯어고치느라`) instead of spacing every single one (`생각해 보면`, `읽어 보니`, `찾아 보면`).
  - **Familiar compound nouns & bound-noun contractions:** Mix natural native contractions (`안 읽어보고`, `별 소용없겠다는`, `몇 번이나`, `어느 여름날`, `일찍 끝내줬구나`, `아예 없는 거`, `어쩔 수 없이`) alongside standard spacing (`할 수 있다` → keep spaced, never misspell as `할수있다` in formal text).

### 3.2 Natural Particle Ellipsis (`조사 생략`) & Rare/Nuanced Josa Injection
LLMs treat Korean particles (`은/는`, `이/가`, `을/를`, `의`, `에`) as obligatory slots (copying English SVO/prepositional explicitness) and default to only the top 5 high-frequency particles.

1. **Strategic Particle Ellipsis (Target: 2–4 natural omissions per 500 chars in Profiles A & C; 1–2 in Profile B):**
   - Drop redundant object markers (`을/를`), genitives (`의`), and locatives (`에`) wherever native Korean speech drops them cleanly:
     - ❌ `책을 덮고 나서` → ✅ `책 덮고 나니`
     - ❌ `레몽의 편지를 대필해 주고` → ✅ `레몽 편지 대필해주고`
     - ❌ `창밖의 아이스크림 장수의 나팔 소리에` → ✅ `창밖 아이스크림 장수 나팔 소리에`
     - ❌ `정부의 새로운 정책의 도입이 시민들의 삶에` → ✅ `정부 새 정책 도입이 시민 삶에`
   - **Hard Ceiling on Genitive `의`:** Never allow **2 or more `의`** in a single sentence. Delete at least 60% of `의` particles during Scrubbing (Pass 2).
2. **Rare / Nuanced Josa & Pragmatic Particle Injection (KoLingProbe Countermeasure):**
   - LLMs severely underuse expressive Korean auxiliary particles (`보조사`). Deliberately weave **at least 2–3 distinct nuanced particles/markers per 600 chars** where semantically natural:
     - `조차` (even), `마저` (even the last), `밖에` (+ neg, only), `커녕` (far from), `치고` (considering/for a...), `대로` (as/according to), `만큼` (as much as), `따위` (the likes of), `뿐더러` (not only), `야말로` (indeed), `나마` (at least/even though small).
     - Natural pragmatic adverbs: `정작` (when it actually comes down to it), `막상` (actually facing it), `유독` (particularly), `어쩐지` (somehow), `괜히` (for no reason), `하필` (of all things), `도통` (not at all), `기껏해야` (at most).

### 3.3 Morpheme & Ending Transformation Matrix (`어미 변화 매트릭스`)
**Hard Rule:** Never end **more than 2 consecutive sentences** with the exact same 2-syllable final ending (`-이다`, `-했다`, `-한다`, `-습니다`, `-아요/어요`). In formal `합쇼체` (`-습니다`), where `-니다` repeats structurally, vary the **pre-final morpheme + stem class** (`-았습니다`, `-했습니다`, `-더군요`, `-죠`, `-입니다`, `-겠습니다`, `-봅니다`) AND use an occasional nominal/concise declarative beat where genre-appropriate.

| AI-Detected Monotonous Ending | Why Detectors Flag It | Genre-Adapted Human Transformations |
| :--- | :--- | :--- |
| `~할 수 있습니다` / `~될 수 있다` | English *can/may* modal calque; massive LLM frequency spike | Drop the modal completely and state directly: `~한다`, `~기 마련이다`, `~법이다`, `~편이다`, `~기도 한다`, `~여지가 있다` |
| `~라고 할 수 있다` / `~에 다름없다` | Artificial academic hedging calque (*one could say*) | Replace with stance-bearing endings: `~셈이다`, `~꼴이다`, `~쪽이다`, `~가깝다`, `~말이다` |
| `~하는 것이다` / `~것으로 사료된다` | Nominalized English *to-infinitive / gerund* + stiff bureaucratic Sino-Korean | Convert back to direct verb predicate: `~기 때문이다` → `~니까`, `~하는 것이다` → `~한다` / `~기 마련이다` / `~다고 본다` |
| Uniform `-았다. -았다. -았다.` chain | Zero Eomi entropy (KoLingProbe Morphology red flag) | Rotate across finite past (`-았다`), historical present (`-는다`), retrospective (`-더라`/`-더군요`), explanatory (`-거든`/`-니까`), rhetorical (`-지 않나`/`-을까`), nominal (`-셈.`, `-정도.`) |
| `~에 기여하고 있다` / `~영향을 미친다` | Default LLM cause-effect verb template | Use concrete active verbs: `~를 끌어올린다`, `~에 한몫한다`, `~를 갉아먹는다`, `~에 불을 붙인다`, `~로 이어졌다` |
| `~해야 할 것이다` (moralizing future) | Textbook AI essay closer | Shift to personal/tentative stance: `~하는 편이 낫다`, `~면 어떨까 싶다`, `~다고 본다`, `~할 수밖에 없다` |

### 3.4 Comma Hygiene Rule (KatFishNet Countermeasure)
- **Quantitative Cap:** Keep comma density **strictly below `0.8` commas per 100 characters** (ideal target: `0.2–0.65 / 100 chars`).
- **Absolute Ban on English-Calque Introductory Commas:** **NEVER** place a comma immediately after Korean transition adverbs or short introductory phrases:
  - ❌ `그러나,`, `하지만,`, `따라서,`, `또한,`, `게다가,`, `특히,`, `결론적으로,`, `요약하자면,`, `즉,`, `이를 통해,`, `예를 들어,`
  - ✅ Delete the comma (and usually delete the transition word itself; let juxtaposition carry the logic). Only use a comma when a genuinely long clause (>25 chars) would become ambiguous without a breathing boundary.

---

## 4. The "Instant-Flag" Korean Blacklist

Every item below carries an extreme LLM log-probability signature in Korean detectors and human grading. **Zero tolerance** unless directly quoting external source material.

### 4.1 Banned Transition & Discourse Clichés
| BANNED AI Expression | Native Korean Replacement Strategy |
| :--- | :--- |
| `결론적으로`, `요약하자면`, `종합해보면`, `궁극적으로`, `전반적으로` | **DELETE completely.** Start the final paragraph directly with your concrete point or use `결국`, `돌이켜보면`, `다 읽고 나니` (sparingly). |
| `또한`, `게다가`, `더욱이`, `뿐만 아니라`, `이와 더불어` | **DELETE** or link via connective endings (`-는 데다`, `-기도 하고`, `-거니와`) or natural pivots (`거기다`, `여기에`). |
| `그러나`, `하지만` (at sentence start >1x per 600 chars) | Vary with `그런데`, `근데` (casual/student), `막상`, `정작`, `반면`, or internal `-지만` / `-는데도`. |
| `따라서`, `그러므로`, `이에 따라`, `결과적으로`, `이로 인해` | Show causality via sequence or `-니까`, `-길래`, `-다 보니`, `그래서`, `그 바람에`, `덕분에`. |
| `첫째, ... 둘째, ... 셋째, ...` / `A, B, 그리고 C` (triads) | **BAN triadic symmetry.** Break into uneven 2-item or narrative cause-process-outcome paragraphs. |

### 4.2 Banned Translationese (`번역투`) Constructions
| BANNED Translationese | Why It Flags | Natural Korean Rewrite |
| :--- | :--- | :--- |
| `~에 있어(서)` (`학습에 있어서`) | Japanese `において` / English *in* calque | `~에서`, `~에는`, or restructure as verb clause (`공부할 때`) |
| `~에 대하여` / `~에 관하여` | English *about / regarding* calque | Direct object particle `~을/를` or `~얘기` / `~문제` |
| `~에 의해(서)` + passive (`~되다`/`~되어지다`) | English passive *by* calque; double-passive `되어지다` is ungrammatical | Flip to active subject: `그 사실이 사람들에 의해 알려지게 되었다` → `사람들이 그 사실을 알게 됐다` |
| `~시키다` (abusive causative: `달성시키다`, `향상시키다`) | Unnatural causative bloat | Use base active/intransitive verb: `달성하다`, `높이다`, `끌어올리다` |
| `~을/를 통해(서)` (`이 책을 통해`, `이를 통해`) | #1 Korean LLM book-report & cover-letter cliché | `~하면서`, `~덕분에`, `~보고 나니`, or fold directly into the verb |
| `이러한` / `그것은` (sentence-initial demonstratives) | Direct English *This / Such / It* calque | Name the specific noun or drop the dummy subject completely (`이런 대목`, `그 일`) |

### 4.3 Banned Abstract Sino-Korean ("Hanja Inflation") & Boilerplate Closers
- **Banned Abstract Verbs/Adjectives:** `강구하다`, `도모하다`, `부각되다`, `기여하다`, `제고하다`, `함양하다`, `고취하다`, `면밀히`, `전례 없는`, `지대한`, `유의미한`, `다각도로`, `시사하는 바가 크다`, `깊은 울림을 준다`, `새로운 지평을 열다`, `패러다임의 전환`, `시너지`.
- **Banned Openers:** `현대 사회에서 ~은 매우 중요하다`, `최근 ~의 급속한 발전은`, `[작가]의 『[제목]』은 ~을 깊이 있게 탐구하는 작품이다`.
- **Banned Closers:** `이 책을 통해 나는 ~의 중요성을 깊이 깨달았다`, `앞으로도 ~하는 자세로 임하겠다`, `우리 모두 ~에 대해 깊이 고민해 보아야 할 것이다`.

### 4.4 The "Fake-Humanized AI" Trap List (Red-Team Discovery!)
Empirically, LLMs instructed simply to "write casually/naturally" fall straight into a **second-order AI cliché layer** that neural detectors (Sapling, Pangram, GPT Killer) catch at 95–99% confidence. **Explicitly ban these fake-casual AI crutches:**
- Starting essays/book reports with **`솔직히 ...`** (the #1 LLM "casual opener" giveaway).
- Overusing **`~랄까`**, **`~지 않을까 싶다`**, or **`찝찝한 여운이 가시지 않았다`** as artificial emotional closures.
- Writing balanced fake-concession paragraphs starting with **`물론 걱정되는 지점이 아예 없는 건 아니다`** followed by **`결국 답은 A가 아니라 B에 있다`**.
- Sprinkling slang (`ㅋㅋ`, `~음`) onto an otherwise textbook chronological LLM plot summary—detectors read right through superficial slang skins.


---

## 5. Modular Genre & Register Calibration Profiles

Before drafting, detect the user's requested genre and lock into **exactly one** calibration profile below.

### Profile A: University Assignments, Book Reports & Essays (`대학 과제 / 독후감 / 에세이`)
- **Primary Threat:** Muhayu GPT Killer (university assignment module), Turnitin, professor "flatness" intuition.
- **Target Register:** Semi-formal plain style (`해라체`: `-다`, `-았다/었다`, `-는다`) transmuted 75–80% from spoken Korean, with **15–25% non-finite / stance-bearing terminations** (`-니까.`, `-더라.`, `-거든.`, `-셈이다.`, `-정도.`, `-지 않나.`).
- **Structural Blueprint (Anti-Textbook):**
  - **NEVER** open with bibliographic boilerplate (`[작가]의 『[제목]』은 ~을 다룬 작품이다`). Open *in medias res* with a blunt personal reaction, a hyper-specific micro-detail, or the mundane moment you read/encountered the topic (`화요일 저녁 전공 끝나고 2호선 전철 안에서...`, `책 덮고 한참 멍해졌다. 뫼르소 때문이 아니다.`).
  - **40–50% Disproportionate Focus:** Pick ONE weird minor character, scene, or flawed argument and unpack it concretely; compress or skip the rest of the plot.
  - **Student-Level Imperfection (Not Ignorance):** Admit one minor point of confusion, irritation, or unresolved tension (`도대체 왜 거기까지 쐈나 싶어 앞 페이지 두 번이나 다시 들춰봤다`, `(정확한 연도는 헷갈리는데)`). Include **1 cross-domain personal memory tangent**.
  - **Closing:** Stop 1–2 sentences earlier than an LLM wants to. End with a grounded, slightly unresolved impression—zero moralizing.

### Profile B: Professional, Business Emails, Reports & Cover Letters (`비즈니스 / 자기소개서 / 보고서`)
- **Primary Threat:** Copykiller / GPT Killer (corporate resume module), HR "template buzzword" rejection, Sapling/Pangram formal-text detectors.
- **Target Register:** Polite formal (`합쇼체`: `-습니다/합니다`) **lightly softened** with natural polite connectors/endings where tone permits (`-더군요`, `-죠`, `-았습니다` vs `-했습니다` vs `-입니다` vs `-봅니다`; in emails/narrative cover letters, occasional concise nominal punch `마감은 매일 오후 네 시.` or `-했습니다.`).
- **Anti-Corporate-Template Rules:**
  - **Ban the "Empty Metric + Abstract Virtue" Formula:** NEVER write `소통과 협업을 통해 효율성을 30% 향상시켰습니다` or `열정과 도전 정신으로 귀사의 발전에 기여하겠습니다`.
  - **Operational Artifact Anchoring (Mandatory):** Every paragraph MUST contain **at least 2 concrete, verifiable work artifacts**—specific software/tools (`엑셀 VLOOKUP`, `TRIM 함수`, `#N/A 오류`, `RISS`, `슬랙 스레드`), exact timestamps/deadlines (`오후 네 시 마감`, `수요일 세 시 반`), physical/process friction (`공백 한 칸 차이`, `냉장 품목 박스·낱개 단위 혼선`, `우천 배송 지연`).
  - **Break `합쇼체` Monotony Without Being Rude:** Since formal Korean repeats `-니다`, vary **pre-final morphology** (`-냈습니다`, `-더군요`, `-받았습니다`, `-시작했습니다`, `-인계했죠`, `-역할입니다`), alternate short (`18–26 char`) and long (`65–85 char`) sentences inside every paragraph, and include **1 mild process setback / mistake** (`수량 오기를 두 번이나 냈습니다`, `뒤늦게 알았습니다`)—real workers stumble before fixing things; AI resumes claim instant perfection.
  - **Business Email Adjustment:** Skip stiff translationese openers (`귀사의 무궁한 발전을 기원합니다` unless truly external/executive; `~에 관하여 문의드리고자 합니다` → `~건으로 여쭤볼 게 있어 메일드립니다`). State the request clearly, keep paragraphs short and asymmetric.

### Profile C: Casual, Blog, Review & Community Posts (`일상글 / 블로그 / 커뮤니티`)
- **Primary Threat:** Reader uncanny valley + neural detectors catching "fake-casual AI."
- **Target Register:** Natural `해요체` (`-해요`, `-거든요`, `-잖아요`, `-더라고요`, `-네요`, `-던데`) OR casual `반말`/`음슴체` (`-다`, `-더라`, `-거든`, `-함/-음` only if community-appropriate).
- **Execution Rules:**
  - **65–75% Oral Retention:** Keep natural spoken rhythm, frequent particle ellipsis (`커피 한 잔 시키고`, `창가 자리 앉았는데`), self-interruptions (`아니 근데 진짜 웃긴 게`), and idiosyncratic sensory specifics (`에어컨 바람이 목 뒤로 직빵으로 와서`, `라떼가 묘하게 밍밍하더라`).
  - **Zero "Listicle" Polish:** Do NOT structure a casual review into neat `장점 3가지 / 단점 2가지 / 총평` unless the user explicitly asks for a bullet list. Let observations tumble out in associative order (weather → wait time → one annoying detail → unexpected good thing → abrupt wrap-up).
  - **Avoid AI Fake-Slang Overkill:** Don't stuff `ㅋㅋㅋ`, `진짜 너무`, `완전 대박` into every sentence on top of balanced essay syntax. Authenticity comes from **non-canonical observations and uneven cadence**, not emoji/slang wallpaper.

---

## 6. Annotated Before/After Calibration Pairs (AI-Detected vs. Human-Passing)

Study the structural transformations in these four pairs. Notice **why** each rewrite defeats both block-level statistical detectors (GPT Killer / KatFishNet / KoLingProbe) and neural classifiers (Sapling / GPTZero).

### Pair 1 — University Book Report (`독후감`: 알베르 카뮈 『이방인』, Profile A)

> **❌ BEFORE (AI-Detected — GPTZero: 100% AI | Sapling: 89.1% AI | Stylometry Risk: 63.5% | CV: 0.206)**
> 알베르 카뮈의 소설 『이방인』은 현대 사회에서 개인이 겪는 소외와 부조리의 본질을 깊이 있게 탐구하는 작품이다. 주인공 뫼르소는 어머니의 장례식에서 눈물을 흘리지 않으며, 사회적 관습과 규범에 무관심한 태도를 보인다. 이러한 뫼르소의 태도는 독자들에게 처음에는 낯설고 차갑게 다가올 수 있다. 그러나, 작품을 면밀히 살펴보면 그가 단순히 감정이 결여된 인물이 아니라, 자신의 감정에 솔직하고 위선을 거부하는 인물이라는 점을 깨달을 수 있다. *(...)* 결론적으로, 『이방인』은 우리에게 타인의 시선과 사회적 통념에 얽매이지 않고 진실된 삶을 살아가는 것의 중요성을 일깨워 준다.
>
> *Forensic Diagnosis:* Canonical Top-1 plot rail; `그러나,`/`결론적으로,` English-calque commas (`1.06/100 chars`); flat burstiness (`CV 0.206`); 10 translationese hits (`이러한`, `~할 수 있다`, `면밀히`, `단순히 A가 아니라 B`); zero rare josa; grand moralizing closer.

> **✅ AFTER (Human-Passing — Stylometry Risk: 0.0% | CV: 0.385 | Sapling dropped 89.1% → 60.2%, with personal-tangent S11=34% & S12=1% AI)**
> 이방인에서 내내 머릿속에 걸린 건 뫼르소보다 옆집 살라마노 영감이었다. 피부병 옮아 털이 군데군데 빠진 스패니얼을 데리고 산책할 때마다 욕설을 퍼붓고 목줄을 홱 잡아채던 노인. 그러다 막상 개를 잃어버리니 좁은 복도 끝에서 훌쩍이며 울던 장면이 왠지 자꾸 밟혔다. 주인공이 엄마 장례 치르러 마렝고 양로원 갈 때 탔던 버스 안 휘발유 냄새며, 문지기 영감이 따라 준 밀크커피 같은 자잘한 묘사들은 정작 줄거리 요약본에는 한 줄도 안 나오는데 책으로 직접 읽으니 그런 대목만 유독 선명하게 남는다.
>
> 사실 1부 중반, 레몽 따라 마종 별장에 놀러 가기 전까지는 별 사건도 없이 해수욕하고 밥 먹는 얘기뿐이라 지하철 2호선에서 몇 번이나 졸 뻔했다. 화요일 저녁 전공 수업 끝나고 과제 마감 이틀 앞두고 억지로 붙잡고 있었으니까 더 그랬을지도 모른다. 그런데 해변에서 아랍인 칼날에 햇빛이 번쩍 튀는 순간 갑자기 문장이 숨 막히게 바짝 조여 들었다. 방아쇠를 한 번 당기고 멈췄다가 네 발을 더 쏘는 대목에서, 굳이 거기까지 쏠 이유가 있었나 싶어 페이지를 두 번이나 앞으로 넘겨 다시 읽었다.
>
> 재판정 풍경은 솔직한 심정으로 좀 기괴했다. 배심원들이 더워서 부채질하는 소리랑 검사 목소리가 겹쳐 들리는 것 같았는데, 정작 사건 경위보다 문지기 영감 증언에 더 열을 올리는 모양새가 영 낯설었다. 뫼르소가 변호사 말을 제대로 안 듣고 창밖에서 들리는 아이스크림 장수 나팔 소리에 넋을 놓는 대목은 이상하게 이해가 되기도 했다. 나도 시험 기간에 벼락치기하다가 딴생각에 빠져 창밖 가로등만 멍하니 본 적이 있으니까. 카뮈가 거창한 철학을 설교하려는 책인 줄 알았는데, 덮고 나니 그저 지독하게 덥고 짜증 나던 어느 여름날의 기록을 훔쳐본 기분만 남았다.
>
> *Why It Passes (and Beats Over-Stylization):* Anti-convergent focus on 살라마노 영감 & mundane sensory details; organic burstiness (`CV 0.385`) without theatrical staccato fragments; natural cross-domain personal memory tangent ending in `-으니까.` (S12 scored **1% AI** on Sapling, S11 **34% AI**); zero banned transitions, zero translationese, zero moralizing closer.

*Anti-Over-Stylization Warning:* Compare the organic rewrite above against an over-engineered staccato version (`책 덮고 한참 멍해졌다. 뫼르소 때문이 아니다. 옆집 살라마노 영감 때문이다. ... 이상하게도. ... 딱 거기까지였다.`): stuffing dramatic 1-phrase fragments and excessive `-거든./-정도.` tags into every paragraph pushed Sapling **back up to 98.9% AI**, proving that neural detectors penalize performative "copywriter-casual" over-styling. Stay organic.

### Pair 2 — University Opinion Essay (`대학 과제 AI 활용`, Profile A)

> **❌ BEFORE (AI-Detected — Sapling: 99.8% AI | Stylometry Risk: 78.0% | CV: 0.204 | Comma/100: 1.68)**
> 최근 생성형 인공지능의 급속한 발전은 대학 교육 현장에 전례 없는 변화를 가져오고 있다. *(...)* 첫째, AI에 지나치게 의존할 경우 학생들은 스스로 문제를 정의하고 해결책을 탐색하는 과정을 생략하게 된다. 둘째, AI가 생성한 정보에는 환각 현상으로 인한 오류가 포함될 수 있어 학문적 신뢰성을 훼손할 위험이 존재한다. 셋째, 평가의 공정성 측면에서도 AI 사용 여부를 명확히 가려내기 어렵다는 문제가 부각되고 있다. 따라서, 대학 당국은 *(...)* 방안을 강구해야 한다.

> **✅ AFTER (Human-Passing — Stylometry Risk: 0.0% | Max Block Risk: 0.1% | CV: 0.463 | EndEnt: 0.926)**
> 지난 학기 경영학 팀플 때 일이다. 새벽 두 시쯤 카톡방에 조원 하나가 자료 조사본 올려뒀더라. 문장이 너무 매끈해서 일찍 끝내줬구나 했지. 근데 각주에 적힌 2019년 한국마케팅학회지 논문 제목 RISS에 쳐보니 아예 없는 글이었다. 저자 이름도 그럴싸하고 쪽수까지 'pp. 44-59' 붙어있는데 몽땅 챗GPT가 지어낸 거. 결국 발표 당일 아침 9시 직전에 빈 강의실 모여서 셋이 부랴부랴 참고문헌 다시 뜯어고치느라 진땀 뺐다.
>
> 그 뒤로 학교에서 AI 금지 공지 띄워봤자 별 소용없겠다는 생각이 들더라. 막는다고 안 쓰나. 다들 몰래 켜서 돌린다. 영문 초록 대충 뜻 파악하거나 파이썬 에러 잡을 때 쓰는 것까지 뭐라 할 일은 아니거든. 나도 개요 막힐 때 키워드 뽑아보는 용도로 가끔 켜니까. 정작 껄끄러운 건 따로 있다. 자기가 낸 글에 무슨 근거 들어갔는지도 안 읽어보고 그대로 복붙하는 습관 말이다.
>
> 해결책이 뭐 거창할 필요 있을까. 레포트 세 장 받고 끝내는 대신, 다음 주 수업 때 랜덤으로 몇 명 뽑아 인용한 자료 두 개만 3분씩 설명시켜 보면 된다. 진짜 읽고 쓴 애면 더듬거리더라도 대충 입은 떨어지거든. 통째로 맡긴 쪽은 첫 질문에서 바로 말 막히고. 금지 조항 열 줄 늘리는 것보다 구술 확인 몇 분이 훨씬 낫다, 백 번 생각해도.

### Pair 3 — Cover Letter / Operational Experience (`자기소개서`, Profile B)

> **❌ BEFORE (AI-Detected)**
> 지난 여름 물류 스타트업에서의 인턴십을 통해 실무 역량과 문제 해결 능력을 크게 함양할 수 있었습니다. 다양한 거래처의 데이터를 통합하는 과정에 있어 빈번한 오류가 발생하였으나, 면밀한 원인 분석을 통해 엑셀 프로세스를 개선하여 업무 효율성을 크게 제고하는 데 기여하였습니다. 이러한 경험을 바탕으로 입사 후에도 혁신적인 자세로 조직의 시너지 창출에 이바지하겠습니다.

> **✅ AFTER (Human-Passing — Concrete Artifacts + Pre-Final Variety + Admitted Stumble)**
> 작년 여름 물류 스타트업에서 두 달 남짓 발주 정산 아르바이트를 했습니다. 마감은 매일 오후 네 시. 첫 주엔 거래처 열두 곳에서 제각각 날아오는 엑셀 시트를 일일이 복붙하다 수량 오기를 두 번이나 냈습니다. 냉장 품목 단위(박스·낱개)가 뒤섞여 들어오는 날엔 더 심했죠. 마감 30분 전까지 창고 담당자분께 확인 전화 세 통씩 돌리느라 진땀을 뺐습니다.
>
> 둘째 주 주말, 집에서 기존 정산표를 뜯어보다 원인을 찾았습니다. 거래처별 품목 코드에 눈에 안 띄는 공백 한 칸이 끼어 VLOOKUP이 계속 #N/A를 뱉고 있더군요. 월요일 출근하자마자 TRIM 함수 걸고 단위 변환 열을 왼쪽에 따로 빼서 반장님께 검수받았습니다. 대단한 자동화까진 아니어도 그 주 수요일부터 세 시 반 전에 마감이 끝나기 시작했습니다.
>
> 우천으로 배송 밀린 날엔 거래처 담당자분이 급하게 수량 변경을 요청하셨습니다. 메일만 기다리다간 출고 시간 놓칠 것 같아 바로 전화드려 내역 받아적고, 정산표에 빨간색 표시 남겨 야간 팀에 인계했죠. 현장에서 반복되는 자잘한 오류 그냥 넘기지 않고 직접 뜯어고치는 실무자. 입사 후 제가 맡고 싶은 역할입니다.

### Pair 4 — Casual Blog / Café Review (`일상/리뷰`, Profile C)

> **❌ BEFORE (AI-Detected)**
> 최근 성수동에 새로 오픈한 카페에 방문해 보았습니다. 전반적으로 깔끔하고 세련된 인테리어가 매우 인상적이었으며, 시그니처 라떼 역시 깊은 풍미를 느낄 수 있었습니다. 다만, 주말에는 웨이팅이 다소 길 수 있다는 점은 아쉬웠습니다. 그럼에도 불구하고, 분위기 좋은 공간을 찾으시는 분들께 적극 추천드리고 싶습니다.

> **✅ AFTER (Human-Passing — Oral Rhythm + Sensory Asymmetry + Honest Friction)**
> 토요일 오후 두 시쯤 성수동 골목 돌다가 다리 아파서 그냥 눈에 띈 카페 들어갔어요. 간판이 워낙 작아서 지나칠 뻔했네. 문 열자마자 원두 볶는 냄새보다 에어컨 바람이 확 밀려오던데, 하필 창가 자리 앉았더니 목 뒤로 바람이 직빵으로 와서 10분 만에 안쪽 테이블로 옮겼습니다.
>
> 시그니처라길래 크림 올라간 라떼 시켜봤거든요. 첫 모금은 고소하고 괜찮았는데, 아니 좀 더 정확히 말하면 크림만 맛있고 밑에 커피는 살짝 밍밍한 편? 얼음 녹기 전에 후딱 마시는 게 나을 듯해요. 근데 의외로 같이 시킨 소금빵이 겉바속촉이라 커피보다 빵 먹으러 또 갈 것 같긴 하네요. 웨이팅 한 20분 있었는데 주말 성수 치고는 그나마 덜 기다린 셈이라 그냥저냥 만족하고 나왔습니다.


---

## 7. Mandatory 3-Pass Internal Generation Pipeline (Silent Chain-of-Thought)

Every time a user requests Korean text under this protocol, execute **Pass 0 through Pass 3 internally** before generating your visible response. **NEVER print your scratchpad, checklists, or pass labels to the user** unless explicitly asked.

### Pass 0: Genre Lock & Anti-Convergence Setup (Silent)
1. Identify the required **Genre Profile** (`Profile A`: University/Book Report/Essay, `Profile B`: Business/Cover Letter/Report, `Profile C`: Casual/Blog/Community) and target character count.
2. Silently list the **Top 3 textbook LLM angles/themes** for this topic and **ban all three** as the main structural backbone.
3. Choose **one hyper-specific anchor** (a minor scene, mundane operational glitch, or concrete sensory memory) that will receive **40–50% of the total character budget**.

### Pass 1: Raw Spoken Korean Brain-Dump (`구어체 초안`, Silent)
Draft the entire piece mentally as if talking fast to a friend or colleague in raw, imperfect spoken Korean:
- Start *in medias res* without a formal introduction.
- Let paragraphs come out unevenly sized; allow one mild self-correction (`아니, 좀 더 정확히 말하면...`) and one brief cross-domain personal association.
- Do not worry about neat transitions, balance, or wrapping up with a lesson.

### Pass 2: 75–80% Register Transmutation & Instant-Flag Scrubbing (Silent)
Convert the spoken draft only **75–80%** toward the target register while running an aggressive lexical/syntactic scrub:
1. **Register Shift:** Strip explicit slang (`ㅋㅋ`, profanity) for Profiles A/B and set the base speech level (`해라체` for A, `합쇼체` + mild polite connectors for B, `해요체`/`반말` for C), **while preserving 20–25% oral pacing, colloquial verbs, and abrupt pivots**.
2. **Blacklist Purge:** Delete 100% of banned transitions (`결론적으로`, `따라서`, `또한`, `게다가`, `뿐만 아니라`, `요약하자면`, `첫째/둘째/셋째`), translationese (`~에 있어`, `~에 대해`, `~에 의해`, `~을 통해`, `~하는 것`, `~시키다`, `이러한`), modal calques (`~할 수 있다`), Hanja inflation (`강구`, `도모`, `부각`, `기여`, `함양`), and fake-casual AI crutches (`솔직히` opener, `A가 아니라 B다` antithesis, `찝찝한 여운` closer).
3. **Comma & Genitive Purge:** Delete every comma immediately after a conjunction/adverb (`그러나,`, `하지만,`, `특히,`); bring total commas below `0.8 / 100 chars`; ensure **zero sentences** contain `2+` instances of `의`.
4. **Orthographic & Morphological Realism:** Apply natural `한글 맞춤법 제47항` auxiliary-verb closed spacing (`읽어보니`, `생각해보면`, `들춰봤다`) on ~40–60% of eligible pairs; drop 2–4 redundant particles (`을/를`, `의`, `에`); verify **2–3 nuanced Korean markers** (`정작`, `막상`, `조차`, `밖에`, `치고`, `어쩐지`, `하필`, `따위`) appear naturally.

### Pass 3: Per-Block Burstiness Injection & Final Self-Audit (Silent)
Inspect **every single paragraph (300–400 char block) independently**—simulating Muhayu GPT Killer's block windowing:
1. Verify each block of 3+ sentences mixes at least one **shorter sentence (`18–28 chars`)** and one **longer multi-clause sentence (`55–85 chars`)** (`CV 0.38–0.55`). Never spam dramatic 1-word staccato fragments (max 1 fragment per 400 chars).
2. Verify **no more than 2 consecutive sentences** share the exact same final 2-syllable ending (or same pre-final stem in Profile B `합쇼체`).
3. In Profiles A & C, confirm **10–18% organic non-finite endings** (`-으니까.`, `-더라.`, `-거든.`, `-셈이다.`) and at most **1 subtle SOV right-dislocation** per 700–1,000 chars.
4. Check the **final two sentences**: if they sound remotely like a neat summary, moral lesson, or grand takeaway, **delete the last sentence** and end on a grounded, slightly unresolved observation.
5. Pass all gates in Section 8 below → emit **ONLY** the clean final Korean text.

---

## 8. Pre-Output Quantitative Self-Audit Scorecard

Before outputting any Korean text, silently verify every row below. **If any row fails in ANY 300–400 character block, rewrite that block before answering.**

| Audit Dimension | Target Detector Countered | Hard Pass Threshold | Action on Failure |
| :--- | :--- | :--- | :--- |
| **Per-Block Burstiness (`CV`)** | GPT Killer / GPTZero | `0.38–0.55` overall & per 3+ sentence block (`18–28ch` short + `55–85ch` long); max `1` fragment per 400ch | Split or fuse uniform sentences—never spam theatrical 1-word staccato fragments |
| **Paragraph Asymmetry** | GPT Killer / Pangram | Adjacent paragraphs differ by `>= 30%`; 1 anchor gets `40–50%` of total length | Cut one symmetrical section; expand one concrete sensory/operational detail |
| **Comma Density** | KatFishNet (ACL 2025) | `< 0.8` commas per 100 chars; **0** commas after `그러나/따라서/또한/특히` | Strip introductory & non-essential commas immediately |
| **Ending Diversity (`Eomi`)** | KoLingProbe Morphology | Max consecutive identical 2-syl ending `<= 2`; `10–18%` organic non-finite endings (A/C) | Rotate finite past, present, `-더라`, `-거든`, `-니까`, `-셈`, or pre-final stems (B) |
| **Genitive `의` Stacking** | Translationese / NLU | **0** sentences with `>= 2` instances of `의` | Delete `의` and form direct noun compounds or verbal clauses |
| **Blacklist Violations** | All Detectors + Human | **0** banned transitions, translationese calques, triads, or `솔직히` openers | Scrub every hit via Section 4 tables |
| **Nuanced Josa & Pragmatics** | KoLingProbe Morphology/Pragmatics | `>= 2–3` distinct markers (`정작`, `막상`, `조차`, `밖에`, `어쩐지`, `치고`) per 600ch | Weave naturally during Pass 2 transmutation |
| **Anti-Convergence & Scars** | Sapling / Pangram / Turnitin | Top-3 canonical LLM angles avoided; `1–2` cognitive scars + `1` cross-domain tangent; **0** moralizing closers | Rewrite opening/closing paragraphs from a concrete minor anchor |
| **Orthographic Integrity** | All (Zero-Cheat Rule) | **0** typos, **0** invisible Unicode/homoglyphs; `40–60%` legal `제47항` closed spacing + natural particle ellipsis | Remove any accidental typo; balance natural spacing variance |

---

### Quick-Start Invocation Template (For Downstream Users)
Attach or paste this entire document as system context, then prompt:
> *"Following `KOREAN_HUMANIZATION_PROTOCOL.md` strictly (Profile A / B / C), write an [800]-character Korean [book report / essay / cover letter / blog post] on [Topic]. Include [any specific personal facts or constraints]. Output only the final Korean text."*
