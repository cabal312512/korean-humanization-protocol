#!/usr/bin/env python3
"""
Korean Stylometric & AI-Detectability Audit Engine (Pure Python)
Grounded in Muhayu GPT Killer, KatFishNet (ACL 2025), and KoLingProbe (2026).
"""
import json
import math
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

BANNED_TRANSITIONS = [
    "결론적으로", "요약하자면", "궁극적으로", "전반적으로", "이와 같이",
    "뿐만 아니라", "더욱이", "게다가", "따라서", "또한", "그러나", "한편으로는",
    "종합해보면", "종합하자면", "결과적으로", "이에 따라"
]

TRANSLATIONESE_PATTERNS = [
    r"에\s*있어(?:서)?", r"에\s*대하?여", r"에\s*관하?여", r"에\s*의해(?:서)?",
    r"[을를]\s*통해(?:서)?", r"하는\s*것(?:이다|입니다|을|이|은)", r"시키(?:다|고|며|는|었|였)",
    r"되어지", r"이러한\s", r"그것은\s", r"이를\s*통해", r"시사하는\s*바",
    r"중요성을\s*(?:깊이\s*)?깨달", r"깊은\s*인상", r"다양한\s*측면",
    r"면밀히", r"도모하", r"강구하", r"부각되", r"기여하", r"사료되",
    r"다름없", r"라고\s*할\s*수\s*있", r"할\s*수\s*있(?:다|습니다|어요)",
    r"될\s*수\s*있(?:다|습니다|어요)", r"가치(?:를|가)\s*지니", r"현대\s*사회에서",
    r"우리에게\s*(?:큰|깊은)\s*(?:울림|교훈|질문)"
]

NUANCED_KOREAN_MARKERS = [
    "조차", "마저", "밖에", "커녕", "대로", "만큼", "치고", "뿐더러",
    "거든요", "잖아요", "던데", "더라", "더라고", "더라고요", "길래",
    "다 보니", "느니", "더라도", "는데도", "을수록", "ㄹ수록", "셈이다",
    "법이다", "편이다", "모양이다", "터라", "는지라", "나름", "어쩐지",
    "유독", "막상", "정작", "도통", "기껏해야", "하필", "괜히", "슬쩍"
]

COMMA_CALQUE_RE = re.compile(
    r"(?:그러나|하지만|따라서|또한|게다가|더욱이|결론적으로|요약하자면|즉|한편|이를 통해|이로 인해|예를 들어),"
)
TRIAD_RE = re.compile(r"(?:첫째|둘째|셋째|하나,|둘,|셋,)")
GENITIVE_RE = re.compile(r"[가-힣]의\s")


def split_sentences(text: str) -> list[str]:
    raw = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [s.strip() for s in raw if len(re.sub(r"\s+", "", s)) >= 3]


def extract_ending(sent: str) -> str:
    clean = re.sub(r"[.!?\"'”’)\]]+$", "", sent.strip())
    hangul = re.findall(r"[가-힣]+", clean)
    if not hangul:
        return ""
    last = hangul[-1]
    return last[-3:] if len(last) >= 3 else last


def shannon_entropy(items: list[str]) -> tuple[float, float]:
    if not items:
        return 0.0, 0.0
    counts = Counter(items)
    n = len(items)
    ent = -sum((c / n) * math.log2(c / n) for c in counts.values())
    max_ent = math.log2(n) if n > 1 else 1.0
    return ent, (ent / max_ent if max_ent > 0 else 0.0)


def max_consecutive_run(items: list[str]) -> int:
    if not items:
        return 0
    best = cur = 1
    for i in range(1, len(items)):
        if items[i] and items[i] == items[i - 1]:
            cur += 1
            best = max(best, cur)
        else:
            cur = 1
    return best


def analyze_block(text: str) -> dict:
    chars_no_space = len(re.sub(r"\s+", "", text))
    chars_total = len(text.strip())
    sents = split_sentences(text)
    sent_lens = [len(re.sub(r"\s+", "", s)) for s in sents]
    eojeols = [w for w in re.split(r"\s+", text.strip()) if w]

    mean_len = statistics.mean(sent_lens) if sent_lens else 0.0
    std_len = statistics.stdev(sent_lens) if len(sent_lens) >= 2 else 0.0
    burstiness_cv = (std_len / mean_len) if mean_len > 0 else 0.0
    short_sents = sum(1 for L in sent_lens if L <= 25)
    long_sents = sum(1 for L in sent_lens if L >= 55)

    # Commas (KatFishNet)
    commas = text.count(",")
    comma_per_100 = (commas / max(chars_no_space, 1)) * 100
    comma_calques = len(COMMA_CALQUE_RE.findall(text))

    # Endings (KoLingProbe Morphology)
    endings_2 = [e[-2:] if len(e) >= 2 else e for e in (extract_ending(s) for s in sents)]
    endings_3 = [extract_ending(s) for s in sents]
    ent2, norm_ent2 = shannon_entropy(endings_2)
    _, norm_ent3 = shannon_entropy(endings_3)
    max_end_run = max_consecutive_run(endings_2)

    # Lexical diversity & n-gram repetition
    norm_eojeols = [re.sub(r"[^\w가-힣]", "", w) for w in eojeols if re.sub(r"[^\w가-힣]", "", w)]
    ttr = len(set(norm_eojeols)) / max(len(norm_eojeols), 1)
    guiraud_r = len(set(norm_eojeols)) / math.sqrt(max(len(norm_eojeols), 1))

    hangul_only = re.sub(r"[^가-힣]", "", text)
    trigrams = [hangul_only[i:i+3] for i in range(max(0, len(hangul_only) - 2))]
    tri_rep = 1.0 - (len(set(trigrams)) / max(len(trigrams), 1)) if trigrams else 0.0

    # AI clichés & translationese
    trans_hits = [w for w in BANNED_TRANSITIONS if re.search(rf"(?:^|\s){re.escape(w)}", text)]
    trans_count = sum(len(re.findall(rf"(?:^|\s){re.escape(w)}", text)) for w in BANNED_TRANSITIONS)
    calque_hits = []
    calque_count = 0
    for pat in TRANSLATIONESE_PATTERNS:
        m = re.findall(pat, text)
        if m:
            calque_count += len(m)
            calque_hits.extend(m)

    genitive_per_sent = [len(GENITIVE_RE.findall(s)) for s in sents]
    heavy_genitive_sents = sum(1 for g in genitive_per_sent if g >= 2)
    triad_hits = len(TRIAD_RE.findall(text))
    nuanced_hits = [m for m in NUANCED_KOREAN_MARKERS if m in text]

    # Composite Synthetic AI Risk Proxy (0-100)
    risk = 0.0
    # 1. Low burstiness penalty (max 25)
    if burstiness_cv < 0.45:
        risk += min(25.0, (0.45 - burstiness_cv) / 0.35 * 25.0)
    # 2. Comma overuse / calque penalty (max 15)
    if comma_per_100 > 0.8:
        risk += min(10.0, (comma_per_100 - 0.8) * 6.0)
    risk += min(5.0, comma_calques * 2.5)
    # 3. Ending monotony penalty (max 20)
    if norm_ent2 < 0.80:
        risk += min(12.0, (0.80 - norm_ent2) / 0.50 * 12.0)
    if max_end_run >= 3:
        risk += min(8.0, (max_end_run - 2) * 3.5)
    # 4. Banned transitions & translationese (max 35)
    risk += min(15.0, trans_count * 4.0)
    risk += min(20.0, calque_count * 3.0)
    # 5. Genitive stacking & triads (max 10)
    risk += min(6.0, heavy_genitive_sents * 3.0)
    risk += min(4.0, triad_hits * 2.0)
    # 6. Credit for authentic Korean pragmatic/josa/eomi nuance (up to -12)
    risk -= min(12.0, len(nuanced_hits) * 2.0)
    # 7. Credit for strong short/long contrast (up to -5)
    if short_sents >= 2 and long_sents >= 2:
        risk -= 5.0

    risk = max(0.0, min(100.0, round(risk, 1)))

    return {
        "chars_total": chars_total,
        "chars_no_space": chars_no_space,
        "sentences": len(sents),
        "mean_sent_chars": round(mean_len, 1),
        "std_sent_chars": round(std_len, 1),
        "burstiness_cv": round(burstiness_cv, 3),
        "short_sents_le25": short_sents,
        "long_sents_ge55": long_sents,
        "comma_per_100_chars": round(comma_per_100, 2),
        "comma_calques": comma_calques,
        "ending_entropy_norm": round(norm_ent2, 3),
        "ending_3syl_entropy_norm": round(norm_ent3, 3),
        "max_ending_run": max_end_run,
        "ttr": round(ttr, 3),
        "guiraud_r": round(guiraud_r, 2),
        "trigram_repetition": round(tri_rep, 3),
        "banned_transitions": trans_hits,
        "translationese_count": calque_count,
        "translationese_samples": calque_hits[:8],
        "heavy_genitive_sents": heavy_genitive_sents,
        "nuanced_korean_markers": nuanced_hits,
        "ai_risk_proxy_pct": risk,
    }


def analyze_document(text: str) -> dict:
    overall = analyze_block(text)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", text.strip()) if p.strip()]
    block_reports = []
    for idx, para in enumerate(paragraphs, 1):
        b = analyze_block(para)
        block_reports.append({
            "block": idx,
            "chars": b["chars_total"],
            "burstiness_cv": b["burstiness_cv"],
            "comma_per_100": b["comma_per_100_chars"],
            "end_ent": b["ending_entropy_norm"],
            "calques": b["translationese_count"],
            "risk_pct": b["ai_risk_proxy_pct"],
        })
    overall["gpt_killer_block_audit"] = block_reports
    overall["max_block_risk_pct"] = max((b["risk_pct"] for b in block_reports), default=overall["ai_risk_proxy_pct"])
    return overall


def main():
    path = Path(sys.argv[1])
    data = json.loads(path.read_text(encoding="utf-8"))
    results = {}
    for key, text in data.items():
        results[key] = analyze_document(text)
    out_path = path.with_name(path.stem + "_audit.json")
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    for key, r in results.items():
        print(f"=== {key} ===")
        print(
            f"  Chars={r['chars_total']} | Sents={r['sentences']} | CV={r['burstiness_cv']} "
            f"| Comma/100={r['comma_per_100_chars']} | EndEnt={r['ending_entropy_norm']} "
            f"| MaxRun={r['max_ending_run']} | Guiraud={r['guiraud_r']}"
        )
        print(
            f"  BannedTrans={len(r['banned_transitions'])} {r['banned_transitions']} | "
            f"Calques={r['translationese_count']} | Nuanced={len(r['nuanced_korean_markers'])}"
        )
        print(f"  Overall AI-Risk Proxy: {r['ai_risk_proxy_pct']}% | Max Block Risk: {r['max_block_risk_pct']}%")
        for b in r["gpt_killer_block_audit"]:
            print(f"    Block {b['block']} ({b['chars']}ch): Risk={b['risk_pct']}% CV={b['burstiness_cv']} Calques={b['calques']}")


if __name__ == "__main__":
    main()
