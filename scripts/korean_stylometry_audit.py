#!/usr/bin/env python3
"""
Korean Stylometric, Orthographic & AI-Detectability Audit Engine v2.2 (Pure Python)
Grounded in Muhayu GPT Killer, KatFishNet (ACL 2025), KoLingProbe (2026),
and National Institute of Korean Language (국립국어원) 한글 맞춤법 제47항.
v2.2 Calibration:
  - B1/B2 합쇼체 ending entropy scored on 3-syllable endings across all lengths
    (removing the len(sents)<=7 cliff) while flagging >=4 consecutive 2-syl -니다 runs.
  - B2 standard opening email salutations exempted from staccato/burstiness penalties.
  - Passive reportese penalty (되었/됐습/됐으며/되어 있 >=3 & >=0.30/sent in A2/B1/B2).
  - Community 음슴체 choppiness check (zero spoken connectors or >=3 identical -었음/-았음/-였음 runs).
"""
import argparse
import json
import math
import re
import statistics
from collections import Counter
from pathlib import Path

BANNED_TRANSITIONS = [
    "결론적으로", "요약하자면", "궁극적으로", "전반적으로", "이와 같이",
    "뿐만 아니라", "더욱이", "게다가", "따라서", "또한", "그러나", "한편으로는",
    "종합해보면", "종합하자면", "결과적으로", "이에 따라"
]

# Redundant Sino-Korean -시키다 causative inflation ONLY (never flags genuine 커피 시키다 / 설명시키다)
REDUNDANT_SIKIDA_RE = re.compile(
    r"(?:개선|향상|증가|감소|발생|도입|활성화|극대화|최소화|강화|약화|변화|발전|성장|"
    r"확대|축소|통합|완화|악화|가속화|안정화|효율화|극복|해결|완성|달성|촉진|유발|배가|고착)시(?:키|켰|켜|킨|킬)"
)

TRANSLATIONESE_PATTERNS = [
    (r"에\s*있어(?:서)?", "translationese:에 있어"),
    (r"에\s*대(?:하여|해)", "translationese:에 대해"),
    (r"에\s*관(?:하여|해)", "translationese:에 관해"),
    (r"에\s*의해(?:서)?", "translationese:에 의해"),
    (r"[을를]\s*통해(?:서)?", "translationese:을 통해"),
    (r"하는\s*것(?:이다|입니다|을|이|은)", "translationese:하는 것"),
    (REDUNDANT_SIKIDA_RE.pattern, "redundant_sikida"),
    (r"되어지", "double_passive:되어지"),
    (r"이러한\s", "demonstrative:이러한"),
    (r"그것은\s", "pronoun_calque:그것은"),
    (r"이를\s*통해", "calque:이를 통해"),
    (r"시사하는\s*바", "hanja_cliche:시사하는 바"),
    (r"중요성을\s*(?:깊이\s*)?깨달", "cliche:중요성을 깨달"),
    (r"깊은\s*인상", "cliche:깊은 인상"),
    (r"다양한\s*측면", "cliche:다양한 측면"),
    (r"면밀히", "hanja_inflation:면밀히"),
    (r"도모하", "hanja_inflation:도모하"),
    (r"강구하", "hanja_inflation:강구하"),
    (r"부각되", "hanja_inflation:부각되"),
    (r"제고하", "hanja_inflation:제고하"),
    (r"함양하", "hanja_inflation:함양하"),
    (r"기여하", "hanja_inflation:기여하"),
    (r"사료되", "hanja_inflation:사료되"),
    (r"다름없", "cliche:다름없"),
    (r"라고\s*할\s*수\s*있", "modal_calque:라고 할 수 있"),
    (r"할\s*수\s*있(?:다|습니다|어요)", "modal_calque:할 수 있"),
    (r"될\s*수\s*있(?:다|습니다|어요)", "modal_calque:될 수 있"),
    (r"가치(?:를|가)\s*지니", "cliche:가치를 지니"),
    (r"현대\s*사회에서", "cliche:현대 사회에서"),
    (r"우리에게\s*(?:큰|깊은)\s*(?:울림|교훈|질문)", "cliche:우리에게 울림/교훈"),
]

# Second-order fake-casual, rhetorical antithesis, SparkNotes boilerplate & poetic bows
FAKE_CASUAL_AND_BOW_PATTERNS = [
    (r"(?:^|(?<=[.!?])\s+|\n\s*)솔직히(?:\s|,)", "fake_casual:initial_솔직히"),
    (r"솔직한\s*심정으로", "fake_casual:솔직한 심정으로"),
    (r"[가-힣]+(?:이)?랄까", "fake_casual:~랄까"),
    (r"단순히\s+[^.!?\n]{1,25}아니라", "antithesis:단순히~아니라"),
    (r"자체가\s+아니라", "antithesis:자체가 아니라"),
    (r"금지령?이\s+아니라", "antithesis:금지령이 아니라"),
    (r"원하는\s*건\s+[^.!?\n]{1,20}아니라", "antithesis:원하는 건~아니라"),
    (r"(?:소설|작품|작가의)\s*『[^』]+』[은는]", "boilerplate:소설/작품/작가의 『...』은/는"),
    (r"최근\s+[가-힣\s]{2,20}(?:급속한|발전|대두|심각한)", "boilerplate:최근 ~ 급속한/대두"),
]

PARAGRAPH_FINAL_BOW_PATTERNS = [
    (r"여운이\s*[^.!?\n]{0,20}(?:남|가시지)", "literary_bow:여운이 남/가시지"),
    (r"기분만\s*남았", "literary_bow:기분만 남았"),
    (r"울림을\s*준", "literary_bow:울림을 준"),
    (r"생각하게\s*만든다", "literary_bow:생각하게 만든다"),
    (r"선명하게\s*남는다", "literary_bow:선명하게 남는다"),
    (r"오래\s*남는다", "literary_bow:오래 남는다"),
]

# Formal-safe nuanced Korean markers vs colloquial markers
FORMAL_NUANCED_MARKERS = [
    "조차", "마저", "밖에", "커녕", "대로", "만큼", "치고", "뿐더러",
    "더라도", "는데도", "을수록", "ㄹ수록", "셈이다", "법이다", "편이다",
    "터라", "는지라", "나름", "유독", "막상", "정작", "도통", "기껏해야",
    "하필", "괜히"
]

COLLOQUIAL_NUANCED_MARKERS = [
    "거든요", "잖아요", "던데", "더라", "더라고", "더라고요", "길래",
    "다 보니", "느니", "모양이다", "어쩐지", "슬쩍"
]

# KatFishNet bound-noun & 국립국어원 제47항 orthography error patterns
HADA_AUX_ERROR_RE = re.compile(
    r"(?:생각|확인|설명|대필|검토|분석|정리|비교|연구|고민|노력|시도|활용|적용|"
    r"인정|파악|해결|기억|상상|판단|체크|문의|요청)해(?:보|주|두|놓|버리|나가|오)[가-힣]*"
)

BOUND_NOUN_ERROR_PATTERNS = [
    re.compile(r"할수\s*있[가-힣]*"),
    re.compile(r"할수없[가-힣]*"),
    re.compile(r"될수\s*있[가-힣]*"),
    re.compile(r"될수없[가-힣]*"),
    re.compile(
        r"(?<![가-힣])(?:두|세|네|몇|여러)(?:번|개|명|가지|시간|달|해)"
        r"(?=(?:이나|씩|쯤|만|도|은|는|이|가|을|를|\s|[.,!?)\]]|$))"
    ),
    # Single dictionary headwords erroneously split (old v2.0 bug guard)
    re.compile(r"알아\s+차(?:리|렸|린|릴)[가-힣]*"),
    re.compile(r"뜯어\s+고(?:치|쳤|친|칠)[가-힣]*"),
]

# Register contamination patterns by genre
REGISTER_CONTAM_STRICT_RE = re.compile(
    r"(?:거든(?:요)?(?=[.,!?\s]|$)|더라(?:고(?:요)?)?(?=[.,!?\s]|$)|ㅋㅋ+|ㅎㅎ+|ㅠㅠ+|ㅜㅜ+)"
)
REGISTER_CONTAM_SLANG_RE = re.compile(r"(?:ㅋㅋ+|ㅎㅎ+|ㅠㅠ+|ㅜㅜ+)")
# Humble polite 1st-person pronouns incompatible with A1/A2 plain 해라체 prose
PRONOUN_CONCORD_PLAIN_RE = re.compile(
    r"(?<![가-힣])(?:제가|저는|저희가|저희는)(?=(?:\s|[.,!?)\]]|$))"
)
# Raw Markdown inline code backticks leaked into continuous Korean prose
MARKDOWN_BACKTICK_RE = re.compile(r"`[^`\n]+`|`")
# Unrequested Chinese/Japanese (Hanzi/Kanji/Kana) script bleed in Korean prose
CJK_SCRIPT_BLEED_RE = re.compile(r"[\u4e00-\u9fff\u3040-\u30ff]+")

# Example-prop leakage blacklist (v3.0 Section 5 micro-anchor props that must never leak into blind outputs)
PROPS_BLACKLIST = [
    "변신",
    "그레고르",
    "공공자전거",
    "오디오가이드",
    "특별전 대여소",
    "박지훈 과장",
    "이서연",
    "윤곽선 변환본",
    "스크루 보온 텀블러",
    "고무 패킹",
]

COMMA_CALQUE_RE = re.compile(
    r"(?:그러나|하지만|따라서|또한|게다가|더욱이|결론적으로|요약하자면|즉|한편|특히|이를 통해|이로 인해|예를 들어),"
)
TRIAD_RE = re.compile(r"(?:(?:첫째|둘째|셋째)\s*,|(?:^|\n)\s*(?:첫째|둘째|셋째)\s+(?!주\b|날\b|달\b|해\b|번\b|아이|딸|아들)|(?:하나|둘|셋)\s*,)")
GENITIVE_RE = re.compile(r"[가-힣]의\s")

# v2.2: Passive reportese (A2/B1/B2), B2 opening salutations, and community 음슴체 choppiness
PASSIVE_REPORTESE_RE = re.compile(r"[가-힣]*(?:되었|됐습|됐으며|되어\s*있)[가-힣]*")
B2_GREETING_S1_RE = re.compile(
    r"^(?:[가-힣A-Za-z0-9\s]{0,18}님[,\s]*(?:안녕하세요|안녕하십니까)|"
    r"[가-힣A-Za-z0-9\s]{1,16}(?:팀|파트|부서|실|본부|센터|그룹)\s*[가-힣]{0,8}입니다)[.!?\s]*$"
)
B2_SELF_INTRO_S2_RE = re.compile(
    r"^[가-힣A-Za-z0-9\s]{1,18}(?:팀|파트|부서|실|본부|센터|그룹|담당)[가-힣\s]{0,10}입니다[.!?\s]*$"
)
EUMSEUM_CONNECTOR_RE = re.compile(r"길래|더니|는데|다가|더라")
EUMSEUM_NON_VERB_NOUNS = {
    "사람", "마음", "처음", "다음", "요즘", "보증금", "관리금", "월세금",
    "원룸", "투룸", "부담", "느낌", "경험", "고민", "이름", "여름",
    "가을", "겨울", "아침", "점심", "저녁", "바람", "구름", "그림",
    "걸음", "울음", "웃음", "싸움", "도움", "믿음", "삶", "꿈", "힘", "밤",
    "몸", "집", "방", "달", "돈", "값", "셈", "편", "팀", "겜", "텀",
}

FORMAL_GENRES = {"A1", "A2", "B1", "B2"}
STRICT_REGISTER_GENRES = {"A2", "B1", "B2"}
REPORTESE_GENRES = {"A2", "B1", "B2"}
HAPSYOCHE_GENRES = {"B1", "B2"}


def infer_genre(sample_key: str, override: str = "auto") -> str:
    if override and override.lower() != "auto":
        return override.upper()
    k = sample_key.strip()
    upper = k.upper()
    for prefix in ("A1_", "A2_", "B1_", "B2_", "C_"):
        if upper.startswith(prefix):
            return prefix.rstrip("_")
    edge_prefix_map = {
        "E1_": "B1",
        "E2_": "A2",
        "E3_": "B1",
        "E4_": "B2",
        "E5_": "C",
    }
    for prefix, mapped in edge_prefix_map.items():
        if upper.startswith(prefix):
            return mapped
    low = k.lower()
    if any(tok in low for tok in ("academic", "local_extinction", "paper", "thesis")):
        return "A2"
    if any(tok in low for tok in ("email", "mail", "delay", "biz")):
        return "B2"
    if any(tok in low for tok in ("coverletter", "cover_letter", "resume", "ops")):
        return "B1"
    if any(tok in low for tok in ("community", "blog", "review", "earbuds", "raw_human", "casual")):
        return "C"
    if any(tok in low for tok in ("book_report", "camus", "sonyeon", "essay")):
        return "A1"
    return "A1"


def split_sentences(text: str) -> list[str]:
    raw = re.split(r"(?<=[.!?])\s+|\n+", text.strip())
    return [s.strip() for s in raw if len(re.sub(r"\s+", "", s)) >= 3]


def split_paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n+", text.strip()) if p.strip()]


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
    if abs(ent) < 1e-12:
        ent = 0.0
    max_ent = math.log2(n) if n > 1 else 1.0
    norm = (ent / max_ent) if max_ent > 0 else 0.0
    return ent, (0.0 if abs(norm) < 1e-12 else norm)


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


def get_b2_greeting_indices(sents: list[str], genre: str, allow_salutation: bool = True) -> set[int]:
    """Identify standard B2 opening email salutation / self-intro sentences (S1, optional S2)."""
    if genre != "B2" or not allow_salutation or not sents:
        return set()
    indices = set()
    s0 = sents[0].strip()
    if B2_GREETING_S1_RE.match(s0):
        indices.add(0)
        if len(sents) >= 2 and B2_SELF_INTRO_S2_RE.match(sents[1].strip()):
            indices.add(1)
    return indices


def is_eumseum_sentence(sent: str) -> bool:
    clean = re.sub(r"[.!?\"'”’)\]~ㅋㅎㅠㅜ;,\s]+$", "", sent.strip())
    hangul = re.findall(r"[가-힣]+", clean)
    if not hangul:
        return False
    last_word = hangul[-1]
    if last_word in EUMSEUM_NON_VERB_NOUNS:
        return False
    last_char = last_word[-1]
    if "가" <= last_char <= "힣":
        return (ord(last_char) - 0xAC00) % 28 == 16  # ㅁ 받침 (음/함/됨/임/봄/남/옴/김/짐 등)
    return False


def max_identical_past_eum_run(endings_2: list[str]) -> int:
    """Longest consecutive run of identical -었음 / -았음 / -였음 endings."""
    targets = {"었음", "았음", "였음"}
    best = cur = 0
    prev = ""
    for e in endings_2:
        if e in targets:
            if e == prev:
                cur += 1
            else:
                cur = 1
                prev = e
            best = max(best, cur)
        else:
            cur = 0
            prev = ""
    return best


def find_orthography_errors(text: str) -> list[str]:
    hits = []
    hits.extend(HADA_AUX_ERROR_RE.findall(text))
    for pat in BOUND_NOUN_ERROR_PATTERNS:
        hits.extend(pat.findall(text))
    return hits


def find_register_violations(text: str, genre: str) -> list[str]:
    hits = []
    if genre in STRICT_REGISTER_GENRES:
        hits.extend(h.strip() for h in REGISTER_CONTAM_STRICT_RE.findall(text) if h.strip())
        # In A2 academic prose, sentence-initial 솔직히 is also a register violation
        if genre == "A2":
            hits.extend(
                h.strip()
                for h in re.findall(r"(?:^|(?<=[.!?])\s+|\n\s*)솔직히(?:\s|,)", text)
                if h.strip()
            )
    elif genre == "A1":
        hits.extend(REGISTER_CONTAM_SLANG_RE.findall(text))

    # Pronoun-register concord check: humble 제가/저는/저희가 inside A1/A2 plain 해라체
    if genre in {"A1", "A2"}:
        for m in PRONOUN_CONCORD_PLAIN_RE.findall(text):
            hits.append(f"pronoun_concord:{m}")

    # Raw Markdown backticks inside continuous Korean prose
    for m in MARKDOWN_BACKTICK_RE.findall(text):
        hits.append(f"markdown_backtick:{m}")

    # Unrequested Chinese/Japanese (Hanzi/Kanji/Kana) script bleed
    for m in CJK_SCRIPT_BLEED_RE.findall(text):
        hits.append(f"cjk_script_bleed:{m}")

    return hits


def find_leaked_props(text: str) -> list[str]:
    return [prop for prop in PROPS_BLACKLIST if prop in text]


def find_fake_casual_and_bows(text: str) -> list[str]:
    hits = []
    for pat, label in FAKE_CASUAL_AND_BOW_PATTERNS:
        for m in re.findall(pat, text):
            hits.append(f"{label}:{m.strip()}")
    # Check paragraph-final sentences for poetic literary bows
    for para in split_paragraphs(text):
        p_sents = split_sentences(para)
        if not p_sents:
            continue
        last_sent = p_sents[-1]
        for pat, label in PARAGRAPH_FINAL_BOW_PATTERNS:
            for m in re.findall(pat, last_sent):
                hits.append(f"{label}:{m.strip()}")
    return hits


def flag_hot_sentences(
    text: str,
    genre: str,
    staccato_excess: bool,
    passive_reportese_excess: bool = False,
    top_k: int = 3,
) -> list[dict]:
    paragraphs = split_paragraphs(text)
    para_final_sents = set()
    for para in paragraphs:
        ps = split_sentences(para)
        if ps:
            para_final_sents.add(ps[-1])

    sents = split_sentences(text)
    greeting_indices = get_b2_greeting_indices(sents, genre, allow_salutation=True)
    endings_2 = [e[-2:] if len(e) >= 2 else e for e in (extract_ending(s) for s in sents)]
    run_thresh = 4 if genre in HAPSYOCHE_GENRES else 3
    # Mark indices belonging to ending runs >= run_thresh
    run_indices = set()
    if len(endings_2) >= run_thresh:
        start = 0
        for i in range(1, len(endings_2) + 1):
            if i == len(endings_2) or endings_2[i] != endings_2[start] or not endings_2[start]:
                if i - start >= run_thresh and endings_2[start]:
                    run_indices.update(range(start, i))
                start = i

    scored = []
    for idx, sent in enumerate(sents, 1):
        score = 0.0
        reasons = []
        s_len = len(re.sub(r"\s+", "", sent))

        # Banned transitions
        for w in BANNED_TRANSITIONS:
            if re.search(rf"(?:^|\s){re.escape(w)}", sent):
                score += 20.0
                reasons.append(f"banned_transition:{w}")

        # Translationese & redundant -시키다
        for pat, label in TRANSLATIONESE_PATTERNS:
            matches = re.findall(pat, sent)
            if matches:
                score += 14.0 * len(matches)
                reasons.append(f"{label}({matches[0].strip()})")

        # Passive reportese contributor (v2.2)
        if passive_reportese_excess and genre in REPORTESE_GENRES:
            p_hits = PASSIVE_REPORTESE_RE.findall(sent)
            if p_hits:
                score += 12.0 * len(p_hits)
                reasons.append(f"passive_reportese:{','.join(p_hits)}")

        # Comma calque & comma density
        c_calques = COMMA_CALQUE_RE.findall(sent)
        if c_calques:
            score += 15.0 * len(c_calques)
            reasons.append(f"comma_calque:{c_calques[0]}")
        if sent.count(",") >= 2 and s_len < 65:
            score += 10.0
            reasons.append(f"comma_dense:{sent.count(',')}")

        # Heavy genitive 의
        gen_cnt = len(GENITIVE_RE.findall(sent))
        if gen_cnt >= 2:
            score += 12.0
            reasons.append(f"heavy_genitive:{gen_cnt}")

        # Triads
        if TRIAD_RE.search(sent):
            score += 12.0
            reasons.append("triad_enumeration")

        # Fake-casual, antithesis, boilerplate
        for pat, label in FAKE_CASUAL_AND_BOW_PATTERNS:
            if re.search(pat, sent):
                score += 18.0
                reasons.append(label)

        # Paragraph-final literary bows
        if sent in para_final_sents:
            for pat, label in PARAGRAPH_FINAL_BOW_PATTERNS:
                if re.search(pat, sent):
                    score += 18.0
                    reasons.append(label)

        # Register contamination
        reg_hits = find_register_violations(sent, genre)
        if reg_hits:
            score += 20.0 * len(reg_hits)
            reasons.append(f"register_contamination:{','.join(reg_hits)}")

        # Orthography warnings in formal genres
        if genre in FORMAL_GENRES:
            ortho = find_orthography_errors(sent)
            if ortho:
                score += 12.0 * len(ortho)
                reasons.append(f"orthography:{','.join(ortho)}")

        # Staccato fragment contributor (exempt B2 opening salutations)
        if staccato_excess and s_len <= 12 and (idx - 1) not in greeting_indices:
            score += 14.0
            reasons.append(f"staccato_fragment:{s_len}ch")

        # Ending run monotony
        if (idx - 1) in run_indices:
            score += 8.0
            reasons.append(f"ending_run:{endings_2[idx - 1]}")

        if score > 0:
            scored.append({
                "sentence_index": idx,
                "score": round(score, 1),
                "reasons": reasons,
                "text": sent,
            })

    scored.sort(key=lambda x: (-x["score"], x["sentence_index"]))
    return scored[:top_k]


def analyze_block(
    text: str,
    genre: str = "A1",
    is_document: bool = False,
    allow_b2_salutation: bool = True,
) -> dict:
    chars_no_space = len(re.sub(r"\s+", "", text))
    chars_total = len(text.strip())
    sents = split_sentences(text)
    greeting_indices = get_b2_greeting_indices(sents, genre, allow_salutation=allow_b2_salutation)

    # For B2, exclude standard opening salutations from burstiness/staccato stats
    rhythm_sents = [s for i, s in enumerate(sents) if i not in greeting_indices]
    if not rhythm_sents:
        rhythm_sents = sents
    sent_lens = [len(re.sub(r"\s+", "", s)) for s in rhythm_sents]
    eojeols = [w for w in re.split(r"\s+", text.strip()) if w]

    mean_len = statistics.mean(sent_lens) if sent_lens else 0.0
    std_len = statistics.stdev(sent_lens) if len(sent_lens) >= 2 else 0.0
    burstiness_cv = (std_len / mean_len) if mean_len > 0 else 0.0

    ultra_short_sents = sum(1 for L in sent_lens if L <= 12)
    ultra_short_ratio = ultra_short_sents / max(len(rhythm_sents), 1)
    short_sents = sum(1 for L in sent_lens if 13 <= L <= 28)
    long_sents = sum(1 for L in sent_lens if L >= 55)

    # Commas (KatFishNet)
    commas = text.count(",")
    comma_per_100 = (commas / max(chars_no_space, 1)) * 100
    comma_calques = len(COMMA_CALQUE_RE.findall(text))

    # Endings (KoLingProbe Morphology)
    endings_2 = [e[-2:] if len(e) >= 2 else e for e in (extract_ending(s) for s in sents)]
    endings_3 = [extract_ending(s) for s in sents]
    _, norm_ent2 = shannon_entropy(endings_2)
    _, norm_ent3 = shannon_entropy(endings_3)
    max_end_run = max_consecutive_run(endings_2)

    # Lexical diversity & n-gram repetition
    norm_eojeols = [re.sub(r"[^\w가-힣]", "", w) for w in eojeols if re.sub(r"[^\w가-힣]", "", w)]
    ttr = len(set(norm_eojeols)) / max(len(norm_eojeols), 1)
    guiraud_r = len(set(norm_eojeols)) / math.sqrt(max(len(norm_eojeols), 1))

    hangul_only = re.sub(r"[^가-힣]", "", text)
    trigrams = [hangul_only[i:i + 3] for i in range(max(0, len(hangul_only) - 2))]
    tri_rep = 1.0 - (len(set(trigrams)) / max(len(trigrams), 1)) if trigrams else 0.0

    # AI clichés & translationese
    trans_hits = [w for w in BANNED_TRANSITIONS if re.search(rf"(?:^|\s){re.escape(w)}", text)]
    trans_count = sum(len(re.findall(rf"(?:^|\s){re.escape(w)}", text)) for w in BANNED_TRANSITIONS)

    calque_hits = []
    calque_count = 0
    for pat, _ in TRANSLATIONESE_PATTERNS:
        m = re.findall(pat, text)
        if m:
            calque_count += len(m)
            calque_hits.extend(x.strip() for x in m)

    genitive_per_sent = [len(GENITIVE_RE.findall(s)) for s in sents]
    heavy_genitive_sents = sum(1 for g in genitive_per_sent if g >= 2)
    triad_hits = len(TRIAD_RE.findall(text))

    # Second-order fake-casual, antithesis, boilerplate & paragraph-final bows
    fake_casual_bows = find_fake_casual_and_bows(text)

    # Orthography & register & prop leakage
    ortho_matches = find_orthography_errors(text)
    register_violations = find_register_violations(text, genre)
    leaked_props = find_leaked_props(text)

    # v2.2: Passive reportese (A2/B1/B2)
    passive_matches = PASSIVE_REPORTESE_RE.findall(text) if genre in REPORTESE_GENRES else []
    passive_rate = len(passive_matches) / max(len(sents), 1)

    # v2.2: Community 음슴체 choppiness check
    eumseum_count = sum(1 for s in sents if is_eumseum_sentence(s))
    eumseum_ratio = eumseum_count / max(len(sents), 1)
    eumseum_connectors = EUMSEUM_CONNECTOR_RE.findall(text)
    past_eum_run = max_identical_past_eum_run(endings_2)
    eumseum_flags = []
    if len(sents) >= 4 and eumseum_ratio >= 0.60:
        if len(eumseum_connectors) == 0:
            eumseum_flags.append("eumseum_zero_connectors")
        if past_eum_run >= 3:
            eumseum_flags.append(f"eumseum_past_run:{past_eum_run}")

    # Nuanced Korean markers (genre-aware)
    if genre in {"A2", "B2"}:
        allowed_nuanced_pool = FORMAL_NUANCED_MARKERS
    else:
        allowed_nuanced_pool = FORMAL_NUANCED_MARKERS + COLLOQUIAL_NUANCED_MARKERS
    nuanced_hits = [m for m in allowed_nuanced_pool if m in text]

    # Paragraph symmetry (document level)
    paragraphs = split_paragraphs(text)
    para_cv = None
    para_sym_penalty = 0.0
    if is_document and len(paragraphs) >= 3:
        para_lens = [len(re.sub(r"\s+", "", p)) for p in paragraphs]
        p_mean = statistics.mean(para_lens)
        p_std = statistics.stdev(para_lens) if len(para_lens) >= 2 else 0.0
        para_cv = round(p_std / p_mean, 3) if p_mean > 0 else 0.0
        if para_cv < 0.16:
            para_sym_penalty = min(8.0, (0.16 - para_cv) / 0.16 * 8.0)

    # --- Composite Synthetic AI Risk Proxy (0-100) ---
    risk = 0.0
    breakdown = {}

    # 1. U-shaped burstiness scoring (optimal 0.35 <= CV <= 0.58; B2 greetings exempted)
    low_cv_pen = 0.0
    high_cv_pen = 0.0
    staccato_frag_pen = 0.0
    if len(rhythm_sents) >= 3:
        if burstiness_cv < 0.35:
            low_cv_pen = min(22.0, (0.35 - burstiness_cv) / 0.25 * 22.0)
        elif burstiness_cv > 0.60:
            high_cv_pen = min(18.0, (burstiness_cv - 0.60) / 0.25 * 18.0)

        allowed_frags = max(1.0, chars_no_space / 380.0)
        if ultra_short_sents > allowed_frags or (len(rhythm_sents) >= 4 and ultra_short_ratio > 0.15):
            excess_count = max(0.0, ultra_short_sents - (chars_no_space / 380.0))
            excess_ratio = max(0.0, ultra_short_ratio - 0.15)
            staccato_frag_pen = min(15.0, excess_count * 4.5 + excess_ratio * 40.0)

    staccato_triggered = (high_cv_pen > 0.0) or (staccato_frag_pen > 0.0)
    risk += low_cv_pen + high_cv_pen + staccato_frag_pen
    breakdown["low_cv_penalty"] = round(low_cv_pen, 1)
    breakdown["high_cv_penalty"] = round(high_cv_pen, 1)
    breakdown["staccato_fragment_penalty"] = round(staccato_frag_pen, 1)

    # 2. Comma overuse / calque penalty (max 15)
    comma_pen = 0.0
    if comma_per_100 > 0.8:
        comma_pen += min(10.0, (comma_per_100 - 0.8) * 6.0)
    comma_pen += min(5.0, comma_calques * 2.5)
    risk += comma_pen
    breakdown["comma_penalty"] = round(comma_pen, 1)

    # 3. Ending monotony penalty (v2.2: B1/B2 합쇼체 scored on 3-syl endings across all lengths)
    ending_pen = 0.0
    if len(sents) >= 4:
        if genre in HAPSYOCHE_GENRES:
            ent_val = norm_ent3
            ent_thresh = 0.45 if genre == "B1" else 0.62
            run_thresh = 4
        else:
            ent_val = norm_ent2
            ent_thresh = 0.78
            run_thresh = 3

        if ent_val < ent_thresh:
            ending_pen += min(12.0, (ent_thresh - ent_val) / 0.45 * 12.0)
        if max_end_run >= run_thresh:
            ending_pen += min(8.0, (max_end_run - (run_thresh - 1)) * 3.5)
    risk += ending_pen
    breakdown["ending_monotony_penalty"] = round(ending_pen, 1)

    # 4. Banned transitions & translationese (max 35)
    trans_pen = min(15.0, trans_count * 4.0)
    calque_pen = min(20.0, calque_count * 3.0)
    risk += trans_pen + calque_pen
    breakdown["banned_transitions_penalty"] = round(trans_pen, 1)
    breakdown["translationese_penalty"] = round(calque_pen, 1)

    # 5. Genitive stacking & triads (max 10)
    gen_triad_pen = min(6.0, heavy_genitive_sents * 3.0) + min(4.0, triad_hits * 2.0)
    risk += gen_triad_pen
    breakdown["genitive_triad_penalty"] = round(gen_triad_pen, 1)

    # 6. Second-order fake-casual, antithesis, boilerplate & literary bows (max 24)
    fake_bow_pen = min(24.0, len(fake_casual_bows) * 6.0)
    risk += fake_bow_pen
    breakdown["fake_casual_bow_penalty"] = round(fake_bow_pen, 1)

    # 7. Paragraph symmetry penalty (max 8)
    risk += para_sym_penalty
    breakdown["paragraph_symmetry_penalty"] = round(para_sym_penalty, 1)

    # 8. Orthography penalty (+4 per error in formal genres A1/A2/B1/B2)
    ortho_pen = min(20.0, len(ortho_matches) * 4.0) if genre in FORMAL_GENRES else 0.0
    risk += ortho_pen
    breakdown["orthography_penalty"] = round(ortho_pen, 1)

    # 9. Register contamination penalty (+10 per violation)
    reg_pen = min(20.0, len(register_violations) * 10.0)
    risk += reg_pen
    breakdown["register_contamination_penalty"] = round(reg_pen, 1)

    # 10. Passive reportese penalty (v2.2: A2/B1/B2 when >=3 hits AND >=0.30/sent)
    passive_reportese_pen = 0.0
    if genre in REPORTESE_GENRES and len(passive_matches) >= 3 and passive_rate >= 0.30:
        passive_reportese_pen = min(12.0, (len(passive_matches) - 2) * 3.0 + max(0.0, (passive_rate - 0.30) * 15.0))
    risk += passive_reportese_pen
    breakdown["passive_reportese_penalty"] = round(passive_reportese_pen, 1)

    # 11. Community 음슴체 choppiness penalty (v2.2)
    eumseum_chop_pen = 0.0
    if eumseum_flags:
        if "eumseum_zero_connectors" in eumseum_flags:
            eumseum_chop_pen += 8.0
        if any(f.startswith("eumseum_past_run:") for f in eumseum_flags):
            eumseum_chop_pen += 6.0
    risk += eumseum_chop_pen
    breakdown["eumseum_choppiness_penalty"] = round(eumseum_chop_pen, 1)

    # 12. Capped authentic Korean nuance credit (max -4.0; disabled if fake-casual/staccato/choppiness triggers)
    nuance_credit = 0.0
    if not staccato_triggered and fake_bow_pen == 0.0 and reg_pen == 0.0 and eumseum_chop_pen == 0.0:
        nuance_credit = min(4.0, len(nuanced_hits) * 1.5)
    risk -= nuance_credit
    breakdown["nuance_credit"] = round(-nuance_credit, 1)

    # 13. Organic short/long contrast credit (-3.0; disabled if staccato or fake-casual triggers)
    contrast_credit = 0.0
    if not staccato_triggered and fake_bow_pen == 0.0 and short_sents >= 2 and long_sents >= 2:
        contrast_credit = 3.0
    risk -= contrast_credit
    breakdown["contrast_credit"] = round(-contrast_credit, 1)

    risk = max(0.0, min(100.0, round(risk, 1)))

    result = {
        "genre": genre,
        "chars_total": chars_total,
        "chars_no_space": chars_no_space,
        "sentences": len(sents),
        "b2_salutations_exempted": len(greeting_indices),
        "mean_sent_chars": round(mean_len, 1),
        "std_sent_chars": round(std_len, 1),
        "burstiness_cv": round(burstiness_cv, 3),
        "ultra_short_sents_le12": ultra_short_sents,
        "ultra_short_ratio": round(ultra_short_ratio, 3),
        "short_sents_13_28": short_sents,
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
        "passive_reportese_count": len(passive_matches),
        "passive_reportese_rate": round(passive_rate, 3),
        "passive_reportese_samples": passive_matches[:8],
        "eumseum_ratio": round(eumseum_ratio, 3),
        "eumseum_connectors_count": len(eumseum_connectors),
        "eumseum_past_run": past_eum_run,
        "eumseum_choppiness_flags": eumseum_flags,
        "heavy_genitive_sents": heavy_genitive_sents,
        "fake_casual_and_bows": fake_casual_bows,
        "orthography_warnings": len(ortho_matches),
        "orthography_matches": ortho_matches,
        "register_violations": register_violations,
        "leaked_props_count": len(leaked_props),
        "leaked_props": leaked_props,
        "nuanced_korean_markers": nuanced_hits,
        "risk_breakdown": breakdown,
        "ai_risk_proxy_pct": risk,
    }
    if is_document:
        result["paragraph_count"] = len(paragraphs)
        result["paragraph_cv"] = para_cv
        result["hot_sentences"] = flag_hot_sentences(
            text,
            genre=genre,
            staccato_excess=(staccato_frag_pen > 0.0),
            passive_reportese_excess=(passive_reportese_pen > 0.0),
            top_k=3,
        )
    return result


def analyze_document(text: str, genre: str = "A1") -> dict:
    overall = analyze_block(text, genre=genre, is_document=True, allow_b2_salutation=True)
    paragraphs = split_paragraphs(text)
    block_reports = []
    for idx, para in enumerate(paragraphs, 1):
        b = analyze_block(
            para,
            genre=genre,
            is_document=False,
            allow_b2_salutation=(idx == 1),
        )
        block_reports.append({
            "block": idx,
            "chars": b["chars_total"],
            "burstiness_cv": b["burstiness_cv"],
            "ultra_short_le12": b["ultra_short_sents_le12"],
            "comma_per_100": b["comma_per_100_chars"],
            "end_ent": b["ending_3syl_entropy_norm"] if genre in HAPSYOCHE_GENRES else b["ending_entropy_norm"],
            "calques": b["translationese_count"],
            "passive": b["passive_reportese_count"],
            "fake_bows": len(b["fake_casual_and_bows"]),
            "ortho": b["orthography_warnings"],
            "risk_pct": b["ai_risk_proxy_pct"],
        })
    overall["gpt_killer_block_audit"] = block_reports
    overall["max_block_risk_pct"] = max(
        (b["risk_pct"] for b in block_reports),
        default=overall["ai_risk_proxy_pct"],
    )
    return overall


def audit_file(path: Path, genre_override: str = "auto") -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    results = {}
    for key, text in data.items():
        genre = infer_genre(key, genre_override)
        results[key] = analyze_document(text, genre=genre)
    out_path = path.with_name(path.stem + "_audit.json")
    out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Korean Stylometric, Orthographic & AI-Detectability Audit Engine v2.2"
    )
    parser.add_argument("inputs", nargs="+", help="One or more JSON corpus files to audit")
    parser.add_argument(
        "--genre",
        default="auto",
        choices=["auto", "A1", "A2", "B1", "B2", "C"],
        help="Override genre for all samples (default: auto-infer from sample key)",
    )
    args = parser.parse_args()

    for raw_path in args.inputs:
        path = Path(raw_path)
        results = audit_file(path, genre_override=args.genre)
        print(f"########## {path.name} ##########")
        for key, r in results.items():
            print(f"=== {key} [Genre={r['genre']}] ===")
            print(
                f"  Chars={r['chars_total']} | Sents={r['sentences']} | CV={r['burstiness_cv']} "
                f"| UltraShort(<=12)={r['ultra_short_sents_le12']} ({r['ultra_short_ratio']:.1%}) "
                f"| ParaCV={r['paragraph_cv']} | Comma/100={r['comma_per_100_chars']} "
                f"| EndEnt2={r['ending_entropy_norm']} EndEnt3={r['ending_3syl_entropy_norm']} | MaxRun={r['max_ending_run']}"
            )
            print(
                f"  BannedTrans={len(r['banned_transitions'])} | Calques={r['translationese_count']} "
                f"| PassiveRep={r['passive_reportese_count']} ({r['passive_reportese_rate']:.2f}/s) "
                f"| EumChop={r['eumseum_choppiness_flags']} "
                f"| FakeBows={len(r['fake_casual_and_bows'])} | Ortho={r['orthography_warnings']} {r['orthography_matches']} "
                f"| RegViol={len(r['register_violations'])} | LeakedProps={r['leaked_props_count']} {r['leaked_props']}"
            )
            print(
                f"  Overall AI-Risk Proxy: {r['ai_risk_proxy_pct']}% | "
                f"Max Block Risk: {r['max_block_risk_pct']}%"
            )
            if r["hot_sentences"]:
                print("  Top Hot Sentences:")
                for hs in r["hot_sentences"]:
                    snippet = hs["text"][:60] + ("..." if len(hs["text"]) > 60 else "")
                    print(f"    [S{hs['sentence_index']} score={hs['score']}] {', '.join(hs['reasons'])} :: {snippet}")


if __name__ == "__main__":
    main()
