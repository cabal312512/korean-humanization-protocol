<div align="center">

# Korean Humanization Protocol

**Production-grade stylometric specification, cognitive generation pipeline, and local Korean audit suite for natural, idiomatic Korean writing.**

[![Protocol](https://img.shields.io/badge/Protocol-v2.0%20Production-0f766e?style=for-the-badge)](./KOREAN_HUMANIZATION_PROTOCOL.md)
[![Audit CLI](https://img.shields.io/badge/Audit%20Engine-Pure%20Python%203-2563eb?style=for-the-badge)](./scripts/korean_stylometry_audit.py)
[![Linguistics](https://img.shields.io/badge/Grounded%20In-KatFishNet%20%7C%20KoLingProbe%20%7C%20GPT%20Killer-7c3aed?style=for-the-badge)](./drafts/phase1_research_notes.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-d97706?style=for-the-badge)](./LICENSE)

*Built for plug-and-play system prompting across Claude, Gemini, and GPT — zero Unicode hacks, zero homoglyphs, zero deliberate typos.*

</div>

---

## Overview

Standard "write naturally in Korean" prompts fail because LLMs default to **translationese (`번역투`)**, English-style comma placement, flat per-paragraph sentence rhythm, and textbook plot/argument convergence. Worse, naive "casual" prompting triggers a **second-order fake-casual AI signature** (e.g., `솔직히...`, `~랄까`, theatrical staccato fragments) that modern neural detectors still flag at **98%+ AI probability**.

**`KOREAN_HUMANIZATION_PROTOCOL.md`** solves this with an operational, empirically red-teamed specification grounded in Korean computational linguistics and detector reverse-engineering.

---

## Architecture & Threat Model

The protocol targets four simultaneous detection layers:

| Detection Layer | Representative Systems | Core Signals Targeted | Protocol Countermeasure |
| :--- | :--- | :--- | :--- |
| **1. Block-Level NLU Windows** | Muhayu **GPT Killer** / Copykiller | Independent ~300–400 char block scoring; flat rhythm & Hanja boilerplate | Per-block burstiness (`CV 0.38–0.55`) & zero-cliché scrubbing in every paragraph |
| **2. Surface & Punctuation** | **KatFishNet** (ACL 2025) | English-calque commas (`그러나,`), hyper-regularized spacing, narrow POS templates | Comma cap (`< 0.8 / 100 chars`), `제47항` legal auxiliary-verb spacing variance |
| **3. 5-Tier Linguistics** | **KoLingProbe** (2026) | Low `Josa` entropy, missing rare particles, uniform `Eomi` chains | Nuanced particles (`정작`, `막상`, `조차`, `밖에`), `Eomi` rotation, `의` pruning |
| **4. Neural Perplexity** | **Sapling**, **GPTZero**, **Pangram**, **Turnitin** | Canonical Top-1 semantic rails & performative "humanized copywriter" fragments | **Top-3 Cliché Ban**, 75–80% oral-to-written transmutation, organic non-finite pivots |

```mermaid
flowchart LR
    A["Pass 0: Genre Lock &<br/>Top-3 Cliché Ban"] --> B["Pass 1: Raw Spoken Korean<br/>Brain-Dump (구어체 초안)"]
    B --> C["Pass 2: 75–80% Register Shift<br/>& Translationese Purge"]
    C --> D["Pass 3: Per-Block Burstiness<br/>& 300–400ch Window Audit"]
    D --> E["Clean Native Korean Output"]
```

---

## Quick Start

### 1. Plug-and-Play LLM Prompting
Attach or paste [`KOREAN_HUMANIZATION_PROTOCOL.md`](./KOREAN_HUMANIZATION_PROTOCOL.md) into any LLM session as system context, then send a short task prompt:

```text
Following KOREAN_HUMANIZATION_PROTOCOL.md strictly (Profile A),
write an 800-character Korean book report on Albert Camus's The Stranger (이방인).
Output only the final Korean text.
```

### 2. Calibration Profiles
- **Profile A — University Assignments, Book Reports & Essays (`대학 과제 / 독후감 / 에세이`)**: Anti-convergent focus (40–50% budget on one concrete minor detail), 1 cross-domain personal memory tangent, organic `해라체` + restrained non-finite endings (`-으니까.`, `-더라.`), unresolved non-moralizing closer.
- **Profile B — Business, Reports & Cover Letters (`비즈니스 / 자기소개서 / 보고서`)**: Polite `합쇼체` with pre-final stem variety (`-더군요`, `-죠`, `-았습니다`, `-봅니다`), concrete operational artifacts (`VLOOKUP`, timestamps, unit mismatches), and realistic process friction instead of empty buzzwords.
- **Profile C — Casual, Blog & Community (`일상글 / 블로그 / 커뮤니티`)**: Natural `해요체` / conversational pacing, sensory asymmetry, zero listicle stiffness, and zero fake-slang wallpaper.

### 3. Local Stylometric Audit (Zero Dependencies)
Run the pure-Python audit engine to score any JSON corpus of Korean drafts across per-block burstiness, comma density, `Eomi` entropy, banned transitions, and translationese hits:

```bash
python scripts/korean_stylometry_audit.py benchmarks/test_corpus_r3.json
```

---

## Empirical Red-Team Highlights

Iterative benchmarking across local stylometry and live detectors (`Sapling`, `GPTZero`, `Decopy`, `Grammarly`) uncovered a critical non-linear insight: **over-stylizing text with dramatic 1-word staccato fragments causes neural AI scores to rebound**.

| Sample (Korean) | Chars | Burstiness (`CV`) | Comma / 100ch | End Entropy | Local Risk Proxy | Sapling AI Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline_book_report_camus` (Default LLM) | 749 | `0.206` | `1.06` | `0.737` | `63.5%` | `89.1%` *(GPTZero: 100%)* |
| `baseline_essay_ai_edu` (Default LLM) | 629 | `0.204` | `1.68` | `0.523` | `78.0%` | `99.8%` |
| `humanized_book_report_camus_v1` (Naive casual) | 826 | `0.438` | `0.32` | `0.911` | `0.0%` | `98.6%` *(Fake-casual flag)* |
| `DIAG 2` (Human Classic: Yi Sang 1936 control) | 272 | — | — | — | — | **`1.1%`** *(0–3% / sentence)* |
| `r3_test_a_camus_noncanonical` (Organic protocol) | 866 | `0.385` | `0.78` | `0.735` | **`0.0%`** | **`60.2%`** *(S11=34%, S12=**1%**)* |
| `r4_a_camus_surgical` (Over-staccato ablation) | 790 | `0.636` | `0.52` | `0.957` | `0.0%` | `98.9%` *(Over-styling rebound)* |

---

## Repository Structure

```text
korean-humanization-protocol/
├── KOREAN_HUMANIZATION_PROTOCOL.md      # Master plug-and-play LLM specification (v2.0)
├── README.md                            # Project overview, architecture & benchmarks
├── LICENSE                              # MIT License
├── drafts/
│   └── phase1_research_notes.md         # Detector reverse-engineering & linguistic notes
├── scripts/
│   └── korean_stylometry_audit.py       # Pure-Python per-block Korean stylometry auditor
└── benchmarks/
    ├── test_corpus_v1.json              # Round 1 baseline vs. naive humanized corpus
    ├── test_corpus_v1_audit.json        # Round 1 stylometry metrics
    ├── test_corpus_r3.json              # Round 3 anti-convergent organic corpus
    ├── test_corpus_r3_audit.json        # Round 3 stylometry metrics
    ├── test_corpus_r4.json              # Round 4 over-staccato ablation corpus
    └── test_corpus_r4_audit.json        # Round 4 stylometry metrics
```

---

## Integrity Policy

This project strictly forbids adversarial encoding exploits (zero-width joiners, invisible Unicode spaces, homoglyphs, or intentional typos). Every rule in [`KOREAN_HUMANIZATION_PROTOCOL.md`](./KOREAN_HUMANIZATION_PROTOCOL.md) focuses on **authentic Korean discourse structure, concrete specificity, and natural morphosyntactic variation**.
