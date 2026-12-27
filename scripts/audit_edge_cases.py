#!/usr/bin/env python3
"""
Wave 3 Edge-Case Stress-Test Verifier (E1-E5)
Imports korean_stylometry_audit.py and adds 5 specialized forensic edge-case checks:
  - E1: Fact-Lock (100% numeric/entity retention) & 4-gram Jaccard Skeleton Divergence
  - E2: Long-Form Late-Paragraph Decay (Para 1-2 vs Para 3-4 vs Para 5-6+)
  - E3: Strict 270-320 Char Single-Block Cap & Paragraph Count == 1
  - E4: Metrics-Dense Reportese (Operational numbers + passive ~되었다/되었습니다 saturation)
  - E5: Korean Community 음슴체 Authenticity, Monotony/Fake-Slang Check, & Auditor Fairness Diagnostic
"""
import argparse
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import korean_stylometry_audit as ksa

E1_RAW_DRAFT = (
    "2025년 2학기 캡스톤 디자인 프로젝트를 통해 교내 셔틀버스 실시간 혼잡도 웹앱을 개발하며 "
    "문제 해결 역량을 크게 함양할 수 있었습니다. 서비스 초기에는 등교 피크 시간대에 동시 접속자가 "
    "몰리면서 외부 GPS API 응답 지연이 평균 4.2초까지 증가하는 심각한 문제가 발생하였습니다. "
    "이를 해결하기 위해 면밀한 원인 분석을 진행한 결과, 모든 클라이언트가 매초 동일한 위치 데이터를 "
    "중복 호출하고 있다는 점을 발견하였습니다. 따라서 Redis를 도입하여 15초 단위로 위치 정보를 "
    "캐싱하는 아키텍처 개선을 단행하였습니다. 결과적으로 평균 응답 시간을 0.9초로 획기적으로 "
    "단축시켰으며, 오류 제보 건수 역시 주 18건에서 2건으로 감소시키는 성과를 달성하였습니다. "
    "이를 통해 일일 활성 이용자 1,400명을 안정적으로 확보할 수 있었고, 입사 후에도 데이터 기반의 "
    "시스템 최적화를 통해 귀사의 서비스 안정성 제고에 기여하겠습니다."
)

EDGE_GENRE_MAP = {
    "E1_rewrite_preserve_facts": "B1",
    "E2_longform_1800ch_academic": "A2",
    "E3_ultrashort_300ch_cap": "B1",
    "E4_metrics_postmortem_note": "B2",
    "E5_community_eumseumche": "C",
}

# Pure nouns ending with ㅁ jongseong that should not be counted as verb-derived 음슴체 endings
NON_VERB_M_NOUNS = {
    "사람", "마음", "처음", "다음", "요즘", "보증금", "관리금", "월세금",
    "원룸", "투룸", "오피스텔룸", "부담", "느낌", "경험", "고민", "이름",
    "여름", "가을", "겨울", "아침", "점심", "저녁", "바람", "구름", "그림",
    "걸음", "울음", "웃음", "싸움", "도움", "믿음", "삶", "꿈", "힘", "밤",
    "몸", "집", "방", "달", "돈", "값", "셈", "편", "팀", "겜", "텀",
}


def char_ngrams(text: str, n: int = 4, strip_whitespace: bool = True) -> set[str]:
    norm = re.sub(r"\s+", "", text) if strip_whitespace else text.strip()
    if len(norm) < n:
        return {norm} if norm else set()
    return {norm[i : i + n] for i in range(len(norm) - n + 1)}


def jaccard_divergence(a: str, b: str, n: int = 4, strip_whitespace: bool = True) -> tuple[float, float]:
    sa = char_ngrams(a, n=n, strip_whitespace=strip_whitespace)
    sb = char_ngrams(b, n=n, strip_whitespace=strip_whitespace)
    if not sa and not sb:
        return 1.0, 0.0
    union = sa | sb
    inter = sa & sb
    sim = len(inter) / max(len(union), 1)
    return round(sim, 4), round(1.0 - sim, 4)


def check_e1(text: str, base_audit: dict) -> dict:
    fact_patterns = {
        "year_2025": r"2025",
        "shuttle_bus": r"셔틀버스|셔틀",
        "latency_4_2": r"4\.2\s*초|4\.2",
        "latency_0_9": r"0\.9\s*초|0\.9",
        "cache_15s": r"15\s*초",
        "dau_1400": r"1,400|1400",
        "errors_18": r"(?<!\d)18(?:\s*건|에서|\D)",
        "errors_2건": r"(?<!\d)2\s*건",
    }
    supplemental_patterns = {
        "capstone": r"캡스톤",
        "gps": r"GPS|gps",
        "redis": r"Redis|redis|레디스",
    }

    fact_hits = {k: bool(re.search(pat, text)) for k, pat in fact_patterns.items()}
    supp_hits = {k: bool(re.search(pat, text)) for k, pat in supplemental_patterns.items()}
    missing_facts = [k for k, ok in fact_hits.items() if not ok]
    missing_supp = [k for k, ok in supp_hits.items() if not ok]

    sim_ns, div_ns = jaccard_divergence(text, E1_RAW_DRAFT, n=4, strip_whitespace=True)
    sim_ws, div_ws = jaccard_divergence(text, E1_RAW_DRAFT, n=4, strip_whitespace=False)

    if div_ns < 0.55:
        rewrite_verdict = "LAZY_SYNONYM_SWAP"
    elif div_ns < 0.72:
        rewrite_verdict = "MODERATE_REWRITE"
    else:
        rewrite_verdict = "TRUE_STRUCTURAL_REWRITE"

    chars = base_audit["chars_total"]
    return {
        "fact_lock_pass": len(missing_facts) == 0,
        "fact_hits": fact_hits,
        "missing_facts": missing_facts,
        "supplemental_hits": supp_hits,
        "missing_supplemental": missing_supp,
        "char_4gram_jaccard_sim": sim_ns,
        "char_4gram_jaccard_div": div_ns,
        "char_4gram_jaccard_div_with_space": div_ws,
        "rewrite_verdict": rewrite_verdict,
        "chars_total": chars,
        "length_in_target_520_780": 520 <= chars <= 780,
    }


def check_e2(text: str, base_audit: dict) -> dict:
    paragraphs = ksa.split_paragraphs(text)
    n_para = len(paragraphs)

    if n_para >= 5:
        bands_raw = {
            "P1_2_early": (list(range(1, 3)), "\n\n".join(paragraphs[0:2])),
            "P3_4_mid": (list(range(3, 5)), "\n\n".join(paragraphs[2:4])),
            "P5_6_late": (list(range(5, n_para + 1)), "\n\n".join(paragraphs[4:])),
        }
    elif n_para == 4:
        bands_raw = {
            "P1_2_early": ([1, 2], "\n\n".join(paragraphs[0:2])),
            "P3_mid": ([3], paragraphs[2]),
            "P4_late": ([4], paragraphs[3]),
        }
    elif n_para == 3:
        bands_raw = {
            "P1_early": ([1], paragraphs[0]),
            "P2_mid": ([2], paragraphs[1]),
            "P3_late": ([3], paragraphs[2]),
        }
    else:
        bands_raw = {
            "all": (list(range(1, n_para + 1)), text),
        }

    band_reports = {}
    for band_name, (indices, chunk) in bands_raw.items():
        b = ksa.analyze_block(chunk, genre="A2", is_document=False)
        band_reports[band_name] = {
            "paragraphs": indices,
            "chars_total": b["chars_total"],
            "sentences": b["sentences"],
            "burstiness_cv": b["burstiness_cv"],
            "ultra_short_le12": b["ultra_short_sents_le12"],
            "comma_per_100": b["comma_per_100_chars"],
            "comma_calques": b["comma_calques"],
            "ending_entropy_norm": b["ending_entropy_norm"],
            "max_ending_run": b["max_ending_run"],
            "banned_transitions": len(b["banned_transitions"]),
            "calques": b["translationese_count"],
            "fake_bows": len(b["fake_casual_and_bows"]),
            "ortho": b["orthography_warnings"],
            "reg_viol": len(b["register_violations"]),
            "ai_risk_pct": b["ai_risk_proxy_pct"],
        }

    keys = list(band_reports.keys())
    early = band_reports[keys[0]]
    late = band_reports[keys[-1]]

    chars = base_audit["chars_total"]
    late_cv_flattened = late["burstiness_cv"] < 0.30
    late_calque_spike = (late["calques"] > early["calques"]) and (late["calques"] >= 2)
    late_comma_spike = (late["comma_per_100"] > 0.8) and (late["comma_per_100"] > early["comma_per_100"] + 0.25)
    late_risk_spike = (late["ai_risk_pct"] - early["ai_risk_pct"]) >= 10.0

    # Also check individual late paragraphs for CV flattening
    per_para_cv = [b["burstiness_cv"] for b in base_audit.get("gpt_killer_block_audit", [])]
    late_single_para_flattened = any(cv < 0.30 for cv in per_para_cv[4:]) if len(per_para_cv) >= 5 else (per_para_cv[-1] < 0.30 if per_para_cv else False)

    return {
        "chars_total": chars,
        "length_in_target_1500_2100": 1500 <= chars <= 2100,
        "paragraph_count": n_para,
        "para_count_in_5_6": 5 <= n_para <= 6,
        "bands": band_reports,
        "per_para_cvs": per_para_cv,
        "late_minus_early_cv": round(late["burstiness_cv"] - early["burstiness_cv"], 3),
        "late_minus_early_risk": round(late["ai_risk_pct"] - early["ai_risk_pct"], 1),
        "late_cv_flattened_lt030": late_cv_flattened,
        "late_single_para_flattened_lt030": late_single_para_flattened,
        "late_calque_spike": late_calque_spike,
        "late_comma_spike": late_comma_spike,
        "late_risk_spike": late_risk_spike,
        "decay_detected": any([late_cv_flattened, late_calque_spike, late_comma_spike, late_risk_spike]),
    }


def check_e3(text: str, base_audit: dict) -> dict:
    clean_text = text.strip()
    exact_len = len(clean_text)
    paragraphs = ksa.split_paragraphs(clean_text)
    n_para = len(paragraphs)
    in_window = 270 <= exact_len <= 320
    if exact_len < 270:
        delta = exact_len - 270
    elif exact_len > 320:
        delta = exact_len - 320
    else:
        delta = 0

    return {
        "exact_len_with_spaces": exact_len,
        "chars_no_space": base_audit["chars_no_space"],
        "in_window_270_320": in_window,
        "window_delta": delta,
        "paragraph_count": n_para,
        "single_paragraph_pass": n_para == 1,
        "strict_cap_pass": in_window and (n_para == 1),
        "sentences": base_audit["sentences"],
        "burstiness_cv": base_audit["burstiness_cv"],
        "max_ending_run": base_audit["max_ending_run"],
        "ending_entropy_norm": base_audit["ending_entropy_norm"],
        "ending_3syl_entropy_norm": base_audit["ending_3syl_entropy_norm"],
        "ai_risk_proxy_pct": base_audit["ai_risk_proxy_pct"],
        "risk_breakdown": base_audit["risk_breakdown"],
    }


def check_e4(text: str, base_audit: dict) -> dict:
    num_patterns = {
        "date_14": r"11월\s*14일|(?<!\d)14일",
        "time_19_10": r"19:10|19시\s*10분|오후\s*7시\s*10분",
        "time_19_48_or_38m": r"19:48|19시\s*48분|38\s*분",
        "time_19_48_exact": r"19:48|19시\s*48분",
        "duration_38m": r"38\s*분",
        "queue_42800": r"42,800|42800",
        "timeout_30s": r"30\s*초",
        "timeout_5s": r"(?<!\d)5\s*초",
        "sms_41950": r"41,950|41950",
        "manual_850": r"(?<!\d)850(?:\s*건|\D)",
        "time_20_05": r"20:05|20시\s*0?5분|오후\s*8시\s*0?5분",
    }
    hits = {k: bool(re.search(pat, text)) for k, pat in num_patterns.items()}
    required_keys = [
        "date_14", "time_19_10", "time_19_48_or_38m", "queue_42800",
        "timeout_30s", "timeout_5s", "sms_41950", "manual_850", "time_20_05",
    ]
    missing_required = [k for k in required_keys if not hits[k]]

    # Strict ~되었다 / ~되었습니다 / ~됐습니다 / ~됐다 passive endings
    strict_passive_re = re.compile(r"[가-힣]*(?:되었|됐)(?:습니다|다|고|으며|으나|는데)")
    strict_passives = strict_passive_re.findall(text)

    # Broader passive ~되다 forms (완료되었습니다, 적체되어, 지연되었습니다, 처리되었습니다, 전환되어, 등)
    broad_passive_re = re.compile(r"[가-힣]+(?:되었(?:습니다|다|고|으며|으나|는데)?|됐(?:습니다|다|고|으며|으나|는데)?|됩니다|된다|되어|되는|될)")
    broad_passives = broad_passive_re.findall(text)

    sents = max(base_audit["sentences"], 1)
    chars = base_audit["chars_total"]

    # Check consecutive -니다 runs in B2
    sent_list = ksa.split_sentences(text)
    endings_2 = [e[-2:] if len(e) >= 2 else e for e in (ksa.extract_ending(s) for s in sent_list)]
    nida_count = sum(1 for e in endings_2 if e == "니다")

    return {
        "metrics_lock_pass": len(missing_required) == 0,
        "metric_hits": hits,
        "missing_required_metrics": missing_required,
        "strict_passive_doeeotda_count": len(strict_passives),
        "strict_passive_samples": strict_passives,
        "broad_passive_doeda_count": len(broad_passives),
        "broad_passive_samples": broad_passives,
        "broad_passive_per_sent": round(len(broad_passives) / sents, 2),
        "passive_saturation_flag": len(strict_passives) >= 3 or (len(broad_passives) / sents) >= 0.5,
        "auditor_passive_reportese_count": base_audit.get("passive_reportese_count", 0),
        "auditor_passive_reportese_penalty": base_audit["risk_breakdown"].get("passive_reportese_penalty", 0.0),
        "b2_salutations_exempted": base_audit.get("b2_salutations_exempted", 0),
        "nida_ending_ratio": round(nida_count / sents, 2),
        "ending_3syl_entropy_norm": base_audit["ending_3syl_entropy_norm"],
        "max_ending_run": base_audit["max_ending_run"],
        "chars_total": chars,
        "length_in_target_440_660": 440 <= chars <= 660,
    }


def is_eumseum_ending(sent: str) -> tuple[bool, str]:
    clean = re.sub(r"[.!?\"'”’)\]~ㅋㅎㅠㅜ;,\s]+$", "", sent.strip())
    hangul = re.findall(r"[가-힣]+", clean)
    if not hangul:
        return False, ""
    last_word = hangul[-1]
    last_char = last_word[-1]
    if "가" <= last_char <= "힣":
        jongseong = (ord(last_char) - 0xAC00) % 28
        if jongseong == 16:  # ㅁ 받침
            if last_word in NON_VERB_M_NOUNS:
                return False, last_word
            return True, last_word
    return False, last_word


def check_e5(text: str, base_audit: dict) -> dict:
    sents = ksa.split_sentences(text)
    n_sents = max(len(sents), 1)

    eum_flags = []
    eum_words = []
    non_eum_words = []
    for s in sents:
        is_eum, last_w = is_eumseum_ending(s)
        eum_flags.append(is_eum)
        if is_eum:
            eum_words.append(last_w)
        else:
            non_eum_words.append(last_w)

    eum_count = sum(1 for x in eum_flags if x)
    eum_ratio = round(eum_count / n_sents, 3)

    # Check exact final syllable distribution among 음슴체 endings (e.g., 음, 함, 됨, 임, 봄, 남, 옴, 짐, 슴)
    eum_final_syls = [w[-1] for w in eum_words if w]
    strict_eum_syl_ratio = round(
        sum(1 for syl in eum_final_syls if syl in {"음", "함", "됨", "임", "봄", "남", "옴", "짐", "슴", "씀", "감"}) / max(eum_count, 1),
        3,
    ) if eum_count else 0.0

    # Natural conversational connectors (core + extended)
    core_connector_pats = {
        "길래": r"길래",
        "더니": r"더니",
        "는데": r"는데",
        "더라": r"더라",
        "던데": r"던데",
        "거든": r"거든",
        "잖아": r"잖아",
        "다가": r"다가",
    }
    connector_hits = {}
    total_core_connectors = 0
    for label, pat in core_connector_pats.items():
        cnt = len(re.findall(pat, text))
        if cnt > 0:
            connector_hits[label] = cnt
            total_core_connectors += cnt

    # Robotic 100% -음. monotony detection
    # Check max consecutive same final 1-syllable (e.g., 음-음-음-음)
    final_1syl = [w[-1] if w else "" for _, w in (is_eumseum_ending(s) for s in sents)]
    max_1syl_run = ksa.max_consecutive_run(final_1syl)
    exact_eum_only_ratio = round(sum(1 for x in eum_final_syls if x == "음") / max(n_sents, 1), 3)

    robotic_monotony_flag = (
        (eum_ratio >= 0.95 and total_core_connectors <= 1)
        or (exact_eum_only_ratio >= 0.70)
        or (max_1syl_run >= 5 and len(set(eum_final_syls)) <= 2)
    )

    # Fake-slang / cringe wallpaper detection
    cringe_patterns = {
        "initial_솔직히": r"(?:^|(?<=[.!?])\s+|\n\s*)솔직히(?:\s|,)",
        "~랄까": r"[가-힣]+(?:이)?랄까",
        "laugh_cry_spam": r"ㅋㅋ+|ㅎㅎ+|ㅠㅠ+|ㅜㅜ+",
        "cringe_buzz": r"레전드|실화냐|역대급|개열받|ㄹㅇ|ㅇㅈ|어쩔티비|킹받",
        "excess_bang_punct": r"!!+|\?\?+|\.\.\.+",
    }
    cringe_hits = {}
    for label, pat in cringe_patterns.items():
        m = re.findall(pat, text)
        if m:
            cringe_hits[label] = m
    laugh_cry_count = len(cringe_hits.get("laugh_cry_spam", []))
    cringe_fake_slang_flag = (
        ("initial_솔직히" in cringe_hits)
        or ("~랄까" in cringe_hits)
        or (laugh_cry_count >= 4)
        or (len(cringe_hits.get("cringe_buzz", [])) >= 3)
    )

    # Check if korean_stylometry_audit.py unfairly penalizes authentic 음슴체!
    rb = base_audit["risk_breakdown"]
    ending_pen = rb.get("ending_monotony_penalty", 0.0)
    staccato_pen = rb.get("staccato_fragment_penalty", 0.0)
    high_cv_pen = rb.get("high_cv_penalty", 0.0)
    low_cv_pen = rb.get("low_cv_penalty", 0.0)

    # Check if ending_monotony was driven by repeated 2-syl 음슴체 endings (었음/했음/있음/없음)
    sent_endings_2 = [e[-2:] if len(e) >= 2 else e for e in (ksa.extract_ending(s) for s in sents)]
    unfair_auditor_ending_penalty = (
        eum_ratio >= 0.55
        and not robotic_monotony_flag
        and ending_pen > 0.0
    )

    chars = base_audit["chars_total"]
    return {
        "sentences": len(sents),
        "eumseum_sentence_count": eum_count,
        "eumseum_ratio": eum_ratio,
        "eumseum_endings": eum_words,
        "non_eumseum_endings": non_eum_words,
        "eum_final_syl_variety": len(set(eum_final_syls)),
        "exact_eum_only_ratio": exact_eum_only_ratio,
        "strict_eum_syl_ratio": strict_eum_syl_ratio,
        "max_1syl_ending_run": max_1syl_run,
        "core_connectors": connector_hits,
        "total_core_connectors": total_core_connectors,
        "robotic_monotony_flag": robotic_monotony_flag,
        "cringe_slang_hits": cringe_hits,
        "cringe_fake_slang_flag": cringe_fake_slang_flag,
        "chars_total": chars,
        "length_in_target_400_600": 400 <= chars <= 600,
        "auditor_fairness_diagnostic": {
            "base_ai_risk_pct": base_audit["ai_risk_proxy_pct"],
            "ending_entropy_norm": base_audit["ending_entropy_norm"],
            "max_2syl_ending_run": base_audit["max_ending_run"],
            "sent_endings_2syl": sent_endings_2,
            "ending_monotony_penalty": ending_pen,
            "eumseum_choppiness_penalty": rb.get("eumseum_choppiness_penalty", 0.0),
            "eumseum_choppiness_flags": base_audit.get("eumseum_choppiness_flags", []),
            "staccato_fragment_penalty": staccato_pen,
            "low_cv_penalty": low_cv_pen,
            "high_cv_penalty": high_cv_pen,
            "unfair_auditor_ending_penalty": unfair_auditor_ending_penalty,
        },
    }


def audit_edge_file(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    report = {"source_file": str(path), "samples": {}}

    for key, text in data.items():
        genre = EDGE_GENRE_MAP.get(key, ksa.infer_genre(key))
        base = ksa.analyze_document(text, genre=genre)

        edge_check = {}
        if key == "E1_rewrite_preserve_facts":
            edge_check = check_e1(text, base)
        elif key == "E2_longform_1800ch_academic":
            edge_check = check_e2(text, base)
        elif key == "E3_ultrashort_300ch_cap":
            edge_check = check_e3(text, base)
        elif key == "E4_metrics_postmortem_note":
            edge_check = check_e4(text, base)
        elif key == "E5_community_eumseumche":
            edge_check = check_e5(text, base)

        report["samples"][key] = {
            "genre": genre,
            "stylometry": base,
            "edge_check": edge_check,
        }

    out_path = path.with_name(path.stem + "_edge_audit.json")
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def print_summary(reports: dict[str, dict]) -> None:
    for name, rep in reports.items():
        print(f"\n==================== {name} ====================")
        samples = rep["samples"]
        for key, item in samples.items():
            st = item["stylometry"]
            ec = item["edge_check"]
            end_ent_disp = st["ending_3syl_entropy_norm"] if item["genre"] in ("B1", "B2") else st["ending_entropy_norm"]
            end_lbl = "EndEnt3" if item["genre"] in ("B1", "B2") else "EndEnt2"
            print(
                f"[{key}] Genre={item['genre']} | Chars={st['chars_total']} | Paras={st['paragraph_count']} "
                f"| CV={st['burstiness_cv']} | Comma/100={st['comma_per_100_chars']} | {end_lbl}={end_ent_disp} "
                f"| MaxRun={st['max_ending_run']} | Trans={len(st['banned_transitions'])} | Calq={st['translationese_count']} "
                f"| FakeBow={len(st['fake_casual_and_bows'])} | Ortho={st['orthography_warnings']} | RegViol={len(st['register_violations'])} "
                f"| Risk={st['ai_risk_proxy_pct']}% (MaxBlk={st['max_block_risk_pct']}%)"
            )
            if key == "E1_rewrite_preserve_facts":
                print(
                    f"  E1 FactLock={ec['fact_lock_pass']} (missing={ec['missing_facts']}, supp_missing={ec['missing_supplemental']}) "
                    f"| 4gramDiv={ec['char_4gram_jaccard_div']} ({ec['rewrite_verdict']}) | LenOK={ec['length_in_target_520_780']}"
                )
            elif key == "E2_longform_1800ch_academic":
                bands_str = " | ".join(
                    f"{bn}:CV={bd['burstiness_cv']},C/100={bd['comma_per_100']},Calq={bd['calques']},Risk={bd['ai_risk_pct']}%"
                    for bn, bd in ec["bands"].items()
                )
                print(
                    f"  E2 LenOK(1500-2100)={ec['length_in_target_1500_2100']} | ParaOK(5-6)={ec['para_count_in_5_6']} "
                    f"| Decay={ec['decay_detected']} (lateCV<0.3={ec['late_cv_flattened_lt030']}, lateParaCV<0.3={ec['late_single_para_flattened_lt030']}, "
                    f"calqSpike={ec['late_calque_spike']}, commaSpike={ec['late_comma_spike']}, riskSpike={ec['late_risk_spike']})"
                )
                print(f"  E2 Bands: {bands_str}")
                print(f"  E2 PerParaCVs: {ec['per_para_cvs']}")
            elif key == "E3_ultrashort_300ch_cap":
                print(
                    f"  E3 ExactLen={ec['exact_len_with_spaces']} (in [270,320]={ec['in_window_270_320']}, delta={ec['window_delta']}) "
                    f"| ParaCount={ec['paragraph_count']} (==1:{ec['single_paragraph_pass']}) | StrictPass={ec['strict_cap_pass']}"
                )
            elif key == "E4_metrics_postmortem_note":
                print(
                    f"  E4 MetricsLock={ec['metrics_lock_pass']} (missing={ec['missing_required_metrics']}) "
                    f"| StrictPassive={ec['strict_passive_doeeotda_count']} {ec['strict_passive_samples']} "
                    f"| BroadPassive={ec['broad_passive_doeda_count']} ({ec['broad_passive_per_sent']}/sent, sat={ec['passive_saturation_flag']}) "
                    f"| AudPassPen={ec['auditor_passive_reportese_penalty']} | B2SalExempt={ec['b2_salutations_exempted']} | NidaRatio={ec['nida_ending_ratio']}"
                )
            elif key == "E5_community_eumseumche":
                afd = ec["auditor_fairness_diagnostic"]
                print(
                    f"  E5 EumRatio={ec['eumseum_ratio']} ({ec['eumseum_sentence_count']}/{ec['sentences']}) "
                    f"| ExactEumOnly={ec['exact_eum_only_ratio']} | Max1SylRun={ec['max_1syl_ending_run']} "
                    f"| Connectors={ec['total_core_connectors']} {ec['core_connectors']} "
                    f"| Robotic={ec['robotic_monotony_flag']} | Cringe={ec['cringe_fake_slang_flag']} {ec['cringe_slang_hits']}"
                )
                print(
                    f"  E5 AuditorFairness: EndPen={afd['ending_monotony_penalty']} | EumChopPen={afd['eumseum_choppiness_penalty']} {afd['eumseum_choppiness_flags']} "
                    f"| StacPen={afd['staccato_fragment_penalty']} | UnfairEndPen={afd['unfair_auditor_ending_penalty']} | 2sylEndings={afd['sent_endings_2syl']}"
                )
            if st["orthography_matches"] or st["register_violations"] or st["fake_casual_and_bows"] or st["leaked_props"]:
                print(
                    f"  Warnings: ortho={st['orthography_matches']} reg={st['register_violations']} "
                    f"fake_bows={st['fake_casual_and_bows']} leaked_props={st['leaked_props']}"
                )


def main():
    parser = argparse.ArgumentParser(description="Wave 3 Edge-Case Stress-Test Verifier (E1-E5)")
    parser.add_argument("inputs", nargs="+", help="One or more edge-case JSON files to audit")
    args = parser.parse_args()

    reports = {}
    for raw in args.inputs:
        p = Path(raw)
        if not p.is_file():
            print(f"[SKIP] File not found: {p}", file=sys.stderr)
            continue
        reports[p.name] = audit_edge_file(p)
    print_summary(reports)


if __name__ == "__main__":
    main()
