# Phase 1 Research Intelligence Notes: Korean AI Detection Reverse-Engineering

## 1. Detector Architectures & Empirical Mechanics

### A. Muhayu GPT Killer (무하유 GPT킬러 / Copykiller)
- **Windowing / Granularity:** Segments documents into **~300–400 character inspection blocks (문단/단락 단위)** and scores each block independently. A single AI-like paragraph spikes document-level suspicion.
- **Core Signal:** Reverses LLM token log-probability (Perplexity) + sentence structure variance (Burstiness) via Transformer NLU trained on Copykiller's 12+ year institutional Korean corpus (billions of student reports, theses, resumes).
- **Genre-Specific Classifiers:** Dedicated models for 대학 과제/리포트 (university assignments), 자기소개서 (cover letters), 학술 논문 (theses), and 생기부 (student records).
- **Anti-Bypass Insight:** Synonym swapping alone fails because block-level syntax, discourse progression, and token transition smoothness remain intact. Requires restructuring paragraph causality and sentence rhythm.

### B. KatFish & KatFishNet (Yonsei Univ., ACL 2025)
- First Korean LLM detection benchmark across Essays, Poetry, Paper Abstracts.
- **Three High-Signal Korean Features (+19.78% AUROC over English baselines):**
  1. **Comma Usage Patterns:** Human Korean uses **significantly fewer commas** than English; LLMs leak English comma habits (e.g., after every introductory adverbial/conjunction like `그러나,`, `또한,`, `이를 통해,`).
  2. **POS n-gram Diversity:** Humans show higher syntactic/POS transition diversity via agglutinative suffixes; LLMs collapse onto narrow POS templates.
  3. **Word Spacing (띄어쓰기) Regularity:** LLMs exhibit hyper-regularized spacing vs. natural human variation (compound nouns, auxiliary verbs `~해 주다`/`~해주다`, `~할 수 있다`).

### C. KoLing & KoLingProbe (Korea Univ., 2026)
- 50.9k bias-controlled adversarial dataset covering both **LLM-Generated Text (LGT)** and **LLM-Modified/Polished Text (HLT)**.
- **47 Linguistic Features across 5 Theoretical Linguistic Tiers:**
  1. **Phonology (12 dims):** Sub-character/Jamo composition, phonological realization & euphony patterns.
  2. **Morphology (11 dims):** Josa (조사) entropy & richness, **Rare Josa Ratio** (LLMs underuse nuanced particles like `마저`, `조차`, `커녕`, `밖에`, `대로`, `만큼`, `치고`), Eomi (어미) diversity, connective ending chains, morphemes per eojeol, function-to-content ratio.
  3. **Syntax (9 dims):** Dependency distances, clause embedding depth variance (syntactic burstiness).
  4. **Semantics (9 dims):** Lexical choice entropy, abstract Sino-Korean (한자어) saturation vs. native Korean (고유어) concrete idioms.
  5. **Pragmatics (6 dims):** Discourse markers, speech-level calibration, rhetorical stance/subjectivity.
- **Key Finding:** Non-syntactic tiers rescue 48–81% of misclassified samples—meaning surface punctuation tweaks alone cannot defeat multi-tier detectors!

### D. Global Multilingual Detectors (Pangram Labs, Turnitin, GPTZero, Originality.ai)
- **Pangram Labs:** Token-level neural classifier trained with *hard negative mining + synthetic mirrors*; classifies *Human / AI-Assisted / AI-Generated* across 20+ languages including Korean.
- **GPTZero:** Multilingual Perplexity + Burstiness + neural classifier.
- **Turnitin & Originality.ai:** High sensitivity to hybrid/mixed AI-edited text; flags flat tone, uniform information density, and formulaic transitions.

## 2. Korean LLM "Translationese" (번역투) & Stylometric Tells
1. **Endings (어미):** Monotonous `-습니다`/`-합니다` or `-이다` chains; excessive modal hedging (`~할 수 있습니다`, `~될 수 있다`, `~에 기여할 수 있다` from English *can/may*); awkward definitional endings (`~라고 할 수 있다`, `~에 다름없다`, `~것으로 사료된다`).
2. **Conjunctions & Discourse Openers:** Over-explicit English-style transitions (`그러나,`, `따라서,`, `또한,`, `게다가,`, `더욱이,`, `결론적으로,`, `요약하자면,`, `궁극적으로,`, `이와 같이,`, `뿐만 아니라`) + demonstrative bloat (`이러한`, `그것은`, `이를 통해`).
3. **Translationese Syntax:**
   - Genitive chain (`~의` repeated 2–3+ times from English *of* / *'s*).
   - Nominalization bloat (`~하는 것`, `~하는 것에 있다`, `~함에 있어`).
   - Unnecessary passive/causative (`~되다`, `~되어지다`, `~에 의해`, `~시키다`).
   - Prepositional calques (`~에 대하여`, `~에 관하여`, `~에 있어서`, `~을/를 통해`).
4. **Macro-Structural Tells:**
   - Symmetric triads (`첫째... 둘째... 셋째...`, `A, B, 그리고 C`).
   - Textbook Intro → Balanced Pros/Cons → Grand Moralizing Takeaway (`~의 중요성을 깊이 깨달았다`, `~시사하는 바가 크다`).
   - "Algorithmic flatness" (글의 온도차 부재): zero personal friction, minor doubt, concrete sensory anchor, or cognitive digression.
