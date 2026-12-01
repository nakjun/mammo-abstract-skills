import csv
import json
import re
import statistics
from collections import Counter, defaultdict

CSV_PATH = "mammography_papers_2024_present.csv"


def split_sentences(text: str) -> list:
    # Protect common abbreviations and decimals before splitting
    protected = text
    abbrevs = [
        "e.g.", "i.e.", "et al.", "vs.", "Fig.", "Figs.", "Dr.", "Prof.",
        "No.", "Vol.", "Eq.", "Ref.", "al.", "etc.", "ca.", "approx."
    ]
    for i, ab in enumerate(abbrevs):
        protected = protected.replace(ab, f"__ABBR{i}__")
    # Protect decimals like 0.95 or 95.3
    protected = re.sub(r"(\d)\.(\d)", r"\1__DOT__\2", protected)
    # Split on sentence-ending punctuation followed by whitespace and capital letter or end
    raw_sents = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(\"'])", protected.strip())
    sents = []
    for s in raw_sents:
        s = s.replace("__DOT__", ".")
        for i, ab in enumerate(abbrevs):
            s = s.replace(f"__ABBR{i}__", ab)
        s = s.strip()
        if s:
            sents.append(s)
    return sents


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def main():
    with open(CSV_PATH, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    print(f"Total rows loaded: {len(rows)}\n")

    by_journal = defaultdict(list)
    for r in rows:
        words = count_words(r["Abstract"])
        sents = split_sentences(r["Abstract"])
        r["_words"] = words
        r["_sents"] = len(sents)
        r["_sent_list"] = sents
        by_journal[r["Journal"]].append(r)

    print("=== WORD & SENTENCE STATS BY JOURNAL ===")
    for j, items in by_journal.items():
        w_list = [x["_words"] for x in items]
        s_list = [x["_sents"] for x in items]
        wps = [x["_words"] / x["_sents"] for x in items if x["_sents"] > 0]
        print(f"\n[{j}] (n={len(items)})")
        print(f"  Words:     mean={statistics.mean(w_list):.1f}, median={statistics.median(w_list):.1f}, "
              f"std={(statistics.stdev(w_list) if len(w_list)>1 else 0):.1f}, min={min(w_list)}, max={max(w_list)}")
        print(f"  Sentences: mean={statistics.mean(s_list):.1f}, median={statistics.median(s_list):.1f}, "
              f"std={(statistics.stdev(s_list) if len(s_list)>1 else 0):.1f}, min={min(s_list)}, max={max(s_list)}")
        print(f"  Words/Sent: mean={statistics.mean(wps):.1f}")

    all_w = [r["_words"] for r in rows]
    all_s = [r["_sents"] for r in rows]
    print(f"\n[OVERALL] (n={len(rows)})")
    print(f"  Words:     mean={statistics.mean(all_w):.1f}, median={statistics.median(all_w):.1f}, "
          f"std={statistics.stdev(all_w):.1f}, min={min(all_w)}, max={max(all_w)}")
    print(f"  Sentences: mean={statistics.mean(all_s):.1f}, median={statistics.median(all_s):.1f}, "
          f"std={statistics.stdev(all_s):.1f}, min={min(all_s)}, max={max(all_s)}")

    # Quantitative metric patterns
    print("\n=== QUANTITATIVE METRIC MENTIONS ===")
    metric_patterns = {
        "AUC/AUROC": r"\b(?:AUC|AUROC|area under the (?:ROC )?curve)\b",
        "Accuracy": r"\b(?:accuracy|ACC)\b",
        "Sensitivity/Recall": r"\b(?:sensitivity|recall|true positive rate)\b",
        "Specificity": r"\b(?:specificity|false positive)\b",
        "F1/Dice/DSC": r"\b(?:F1|Dice|DSC|IoU)\b",
        "p-value / CI / Statistical test": r"(?:p\s*[<>=]\s*0\.\d+|95%\s*CI|confidence interval|statistically significant)",
        "Percentage improvement / %": r"\d+(?:\.\d+)?%",
        "Decimal metric (0.xx)": r"\b0\.\d{2,4}\b",
        "Dataset/Patient/Image counts": r"\b\d{1,3}(?:,\d{3})+\b|\b\d{3,5}\s+(?:patients?|images?|mammograms?|exams?|cases?|scans?|subjects?)",
        "Code/GitHub availability": r"(?:github\.com|code is available|open[- ]source|publicly available)",
        "Structured headings (Background/Methods/etc.)": r"\b(?:BACKGROUND|OBJECTIVE|METHODS|RESULTS|CONCLUSIONS|PURPOSE):",
    }
    for name, pat in metric_patterns.items():
        j_counts = {}
        total_c = 0
        for j, items in by_journal.items():
            c = sum(1 for x in items if re.search(pat, x["Abstract"], re.IGNORECASE))
            j_counts[j] = f"{c}/{len(items)}"
            total_c += c
        print(f"  {name:45s}: total={total_c}/{len(rows)} | {j_counts}")

    # Common academic expressions & transition phrases
    print("\n=== ACADEMIC PHRASES & TRANSITIONS ===")
    phrase_list = [
        "however", "moreover", "furthermore", "in addition", "nevertheless", "consequently",
        "to address", "in this paper", "in this study", "in this work", "we propose", "we present",
        "we introduce", "we develop", "our method", "our model", "our framework", "our approach",
        "state-of-the-art", "outperforms", "demonstrate", "demonstrates", "validate", "validated",
        "extensive experiments", "experimental results", "clinical", "radiologist", "screening",
        "generalization", "interpretab", "explainab", "uncertainty", "multi-view", "multi-modal",
        "self-supervised", "transformer", "attention", "foundation model", "federated",
        "end-to-end", "publicly available", "ablation", "cross-domain", "domain shift",
    ]
    for ph in phrase_list:
        c = sum(1 for r in rows if ph in r["Abstract"].lower())
        if c >= 2:
            jc = {j[:6]: sum(1 for x in items if ph in x["Abstract"].lower()) for j, items in by_journal.items()}
            print(f"  {ph:25s}: {c:2d}/{len(rows)}  {jc}")

    # Dump all 23 papers cleanly for qualitative deep reading
    with open("papers_dump_for_analysis.txt", "w", encoding="utf-8") as out:
        for idx, r in enumerate(rows, 1):
            out.write(f"=== PAPER {idx} ===\n")
            out.write(f"Journal: {r['Journal']}\n")
            out.write(f"PubDate: {r['PubDate']} | PMID: {r['PMID']} | DOI: {r['DOI']}\n")
            out.write(f"Words: {r['_words']} | Sentences: {r['_sents']}\n")
            out.write(f"Title: {r['Title']}\n")
            out.write(f"Authors: {r['Authors']}\n")
            out.write(f"Abstract:\n{r['Abstract']}\n\n")
    print("\nWrote full readable dump to papers_dump_for_analysis.txt")


if __name__ == "__main__":
    main()
