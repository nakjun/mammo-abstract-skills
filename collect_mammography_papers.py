import csv
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

PUBMED_ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
OPENALEX_WORKS = "https://api.openalex.org/works"

KEYWORDS = [
    "mammography",
    "mammogram",
    "mammograms",
    "digital breast tomosynthesis",
    "breast density",
    "BI-RADS",
]

JOURNALS = [
    {
        "name": "Medical Image Analysis",
        "pubmed_query": '("Medical Image Analysis"[Journal] OR "1361-8415"[ISSN] OR "1361-8423"[ISSN])',
        "issns": ["1361-8415", "1361-8423"],
    },
    {
        "name": "IEEE Transactions on Medical Imaging",
        "pubmed_query": '("IEEE Transactions on Medical Imaging"[Journal] OR "0278-0062"[ISSN] OR "1558-254X"[ISSN])',
        "issns": ["0278-0062", "1558-254X"],
    },
    {
        "name": "Artificial Intelligence in Medicine",
        "pubmed_query": '("Artificial Intelligence in Medicine"[Journal] OR "0933-3657"[ISSN] OR "1873-2860"[ISSN])',
        "issns": ["0933-3657", "1873-2860"],
    },
]

MAX_PER_JOURNAL = 30
HEADERS = {"User-Agent": "MammographyResearchCollector/1.0 (mailto:research@example.com)"}


def http_get(url: str, timeout: int = 30, retries: int = 3) -> bytes:
    last_err = None
    for attempt in range(retries):
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read().decode("utf-8", errors="ignore")[:300]
            except Exception:
                pass
            last_err = (e, body)
            if e.code == 429 and attempt < retries - 1:
                wait_s = 5.0 * (attempt + 1)
                try:
                    err_json = json.loads(body)
                    if "retryAfter" in err_json:
                        wait_s = min(int(err_json["retryAfter"]) + 2, 45)
                except Exception:
                    pass
                print(f"    [HTTP 429] Waiting {wait_s}s before retry...")
                time.sleep(wait_s)
                continue
            raise RuntimeError(f"HTTP {e.code} for {url}: {body}") from e
    raise last_err[0]


def clean_text(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def normalize_doi(doi: str) -> str:
    if not doi:
        return ""
    doi = doi.strip().lower()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    return doi


def normalize_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (title or "").lower())


def matches_keywords(title: str, abstract: str) -> bool:
    combined = f"{title} {abstract}".lower()
    return any(kw.lower() in combined for kw in KEYWORDS)


def parse_pubdate(pubdate_elem) -> str:
    if pubdate_elem is None:
        return ""
    year = (pubdate_elem.findtext("Year") or "").strip()
    month = (pubdate_elem.findtext("Month") or "").strip()
    day = (pubdate_elem.findtext("Day") or "").strip()
    medline_date = (pubdate_elem.findtext("MedlineDate") or "").strip()

    month_map = {
        "jan": "01", "feb": "02", "mar": "03", "apr": "04",
        "may": "05", "jun": "06", "jul": "07", "aug": "08",
        "sep": "09", "oct": "10", "nov": "11", "dec": "12",
    }

    if year:
        if month:
            m_low = month.lower()[:3]
            m_num = month_map.get(m_low, month.zfill(2) if month.isdigit() else "")
        else:
            m_num = ""
        d_num = day.zfill(2) if day.isdigit() else ""
        if m_num and d_num:
            return f"{year}-{m_num}-{d_num}"
        if m_num:
            return f"{year}-{m_num}"
        return year
    if medline_date:
        m = re.search(r"(20\d{2})", medline_date)
        if m:
            return m.group(1)
        return medline_date
    return ""


def parse_sort_date(date_str: str) -> tuple:
    if not date_str:
        return (0, 0, 0)
    parts = re.findall(r"\d+", date_str)
    y = int(parts[0]) if len(parts) >= 1 else 0
    m = int(parts[1]) if len(parts) >= 2 else 0
    d = int(parts[2]) if len(parts) >= 3 else 0
    return (y, m, d)


def fetch_pubmed_for_journal(journal_cfg: dict) -> list:
    kw_expr = " OR ".join(f'"{kw}"[Title/Abstract]' for kw in KEYWORDS)
    term = f'({journal_cfg["pubmed_query"]}) AND ({kw_expr}) AND ("2024/01/01"[Date - Publication] : "3000"[Date - Publication])'

    params = urllib.parse.urlencode({
        "db": "pubmed",
        "term": term,
        "retmax": 100,
        "sort": "pub+date",
        "retmode": "json",
    })
    url = f"{PUBMED_ESEARCH}?{params}"
    data = json.loads(http_get(url).decode("utf-8"))
    id_list = data.get("esearchresult", {}).get("idlist", [])
    total_count = int(data.get("esearchresult", {}).get("count", 0))
    print(f"  [PubMed] {journal_cfg['name']}: esearch found {total_count} records (fetching {len(id_list)})")

    if not id_list:
        return []

    time.sleep(0.4)
    records = []
    # Batch efetch in chunks of 50
    for i in range(0, len(id_list), 50):
        chunk = id_list[i:i + 50]
        efetch_params = urllib.parse.urlencode({
            "db": "pubmed",
            "id": ",".join(chunk),
            "retmode": "xml",
        })
        xml_bytes = http_get(f"{PUBMED_EFETCH}?{efetch_params}")
        root = ET.fromstring(xml_bytes)

        for article in root.findall(".//PubmedArticle"):
            pmid = clean_text(article.findtext(".//MedlineCitation/PMID") or "")
            title_elem = article.find(".//Article/ArticleTitle")
            title = clean_text("".join(title_elem.itertext())) if title_elem is not None else ""

            # Abstract
            abs_elems = article.findall(".//Article/Abstract/AbstractText")
            abs_parts = []
            for ae in abs_elems:
                label = ae.attrib.get("Label", "").strip()
                txt = clean_text("".join(ae.itertext()))
                if txt:
                    if label and label.upper() not in ("UNASSIGNED", ""):
                        abs_parts.append(f"{label}: {txt}")
                    else:
                        abs_parts.append(txt)
            abstract = clean_text(" ".join(abs_parts))
            if not abstract:
                continue

            # Authors
            author_list = []
            for author in article.findall(".//Article/AuthorList/Author"):
                last = clean_text(author.findtext("LastName") or "")
                fore = clean_text(author.findtext("ForeName") or "")
                collective = clean_text(author.findtext("CollectiveName") or "")
                if last and fore:
                    author_list.append(f"{fore} {last}")
                elif last:
                    author_list.append(last)
                elif collective:
                    author_list.append(collective)
            authors = "; ".join(author_list)

            # PubDate: prefer ArticleDate (electronic) or JournalIssue PubDate
            pubdate = parse_pubdate(article.find(".//Article/Journal/JournalIssue/PubDate"))
            if not pubdate or parse_sort_date(pubdate)[0] < 2024:
                edate_elem = article.find(".//Article/ArticleDate")
                edate = parse_pubdate(edate_elem)
                if edate and parse_sort_date(edate)[0] >= 2024:
                    pubdate = edate

            # Verify year >= 2024
            if parse_sort_date(pubdate)[0] < 2024:
                continue

            # DOI
            doi = ""
            for aid in article.findall(".//PubmedData/ArticleIdList/ArticleId"):
                if aid.attrib.get("IdType") == "doi":
                    doi = clean_text(aid.text or "")
                    break
            if not doi:
                for eloc in article.findall(".//Article/ELocationID"):
                    if eloc.attrib.get("EIdType") == "doi":
                        doi = clean_text(eloc.text or "")
                        break

            records.append({
                "Journal": journal_cfg["name"],
                "Title": title,
                "Authors": authors,
                "PubDate": pubdate,
                "DOI": normalize_doi(doi),
                "PMID": pmid,
                "Abstract": abstract,
                "_source": "PubMed",
            })

        time.sleep(0.4)

    records.sort(key=lambda r: parse_sort_date(r["PubDate"]), reverse=True)
    return records


def reconstruct_openalex_abstract(inverted_index: dict) -> str:
    if not inverted_index:
        return ""
    pos_word = []
    for word, positions in inverted_index.items():
        for pos in positions:
            pos_word.append((pos, word))
    pos_word.sort(key=lambda x: x[0])
    return clean_text(" ".join(w for _, w in pos_word))


def fetch_openalex_for_journal(journal_cfg: dict) -> list:
    issn_filter = "|".join(journal_cfg["issns"])
    filter_str = (
        f"primary_location.source.issn:{issn_filter},"
        f"from_publication_date:2024-01-01,"
        f"has_abstract:true"
    )
    records = []
    cursor = "*"
    pages_fetched = 0
    max_pages = 8  # up to 1600 works per journal since 2024-01-01
    total_scanned = 0

    while cursor and pages_fetched < max_pages:
        params = urllib.parse.urlencode({
            "filter": filter_str,
            "sort": "publication_date:desc",
            "per-page": 200,
            "cursor": cursor,
            "select": "id,doi,title,publication_date,publication_year,authorships,ids,abstract_inverted_index",
            "mailto": "research@example.com",
        })
        url = f"{OPENALEX_WORKS}?{params}"
        try:
            data = json.loads(http_get(url, retries=2).decode("utf-8"))
        except Exception as e:
            print(f"  [OpenAlex] Warning: failed on page {pages_fetched + 1} for {journal_cfg['name']}: {e}", flush=True)
            break

        results = data.get("results", [])
        if not results:
            break
        total_scanned += len(results)
        pages_fetched += 1

        for w in results:
            title = clean_text(w.get("title") or "")
            abstract = reconstruct_openalex_abstract(w.get("abstract_inverted_index"))
            if not abstract:
                continue
            if not matches_keywords(title, abstract):
                continue

            pubdate = (w.get("publication_date") or str(w.get("publication_year") or "")).strip()
            if parse_sort_date(pubdate)[0] < 2024:
                continue

            authors = "; ".join(
                clean_text(a.get("author", {}).get("display_name") or "")
                for a in (w.get("authorships") or [])
                if a.get("author", {}).get("display_name")
            )
            doi = normalize_doi(w.get("doi") or "")
            pmid_url = (w.get("ids") or {}).get("pmid") or ""
            pmid = re.sub(r"^https?://pubmed\.ncbi\.nlm\.nih\.gov/", "", pmid_url).strip("/")

            records.append({
                "Journal": journal_cfg["name"],
                "Title": title,
                "Authors": authors,
                "PubDate": pubdate,
                "DOI": doi,
                "PMID": pmid,
                "Abstract": abstract,
                "_source": "OpenAlex",
            })

        cursor = (data.get("meta") or {}).get("next_cursor")
        time.sleep(0.25)

    print(f"  [OpenAlex] {journal_cfg['name']}: scanned {total_scanned} recent works, matched {len(records)} records", flush=True)
    records.sort(key=lambda r: parse_sort_date(r["PubDate"]), reverse=True)
    return records


def main():
    all_records = []
    summary = []

    for jcfg in JOURNALS:
        print(f"\nCollecting papers for: {jcfg['name']}")
        pm_records = fetch_pubmed_for_journal(jcfg)

        # Deduplicate PubMed records
        seen_dois = set()
        seen_titles = set()
        merged = []
        for r in pm_records:
            d = r["DOI"]
            t = normalize_title(r["Title"])
            if (d and d in seen_dois) or (t and t in seen_titles):
                continue
            if d:
                seen_dois.add(d)
            if t:
                seen_titles.add(t)
            merged.append(r)

        pubmed_used = min(len(merged), MAX_PER_JOURNAL)
        oa_added = 0

        if len(merged) < MAX_PER_JOURNAL:
            print(f"  -> Fewer than {MAX_PER_JOURNAL} from PubMed ({len(merged)}). Supplementing with OpenAlex...")
            time.sleep(0.4)
            oa_records = fetch_openalex_for_journal(jcfg)
            for r in oa_records:
                if len(merged) >= MAX_PER_JOURNAL:
                    break
                d = r["DOI"]
                t = normalize_title(r["Title"])
                if (d and d in seen_dois) or (t and t in seen_titles):
                    continue
                if d:
                    seen_dois.add(d)
                if t:
                    seen_titles.add(t)
                merged.append(r)
                oa_added += 1

        merged.sort(key=lambda r: parse_sort_date(r["PubDate"]), reverse=True)
        final_j = merged[:MAX_PER_JOURNAL]
        pm_final = sum(1 for r in final_j if r["_source"] == "PubMed")
        oa_final = sum(1 for r in final_j if r["_source"] == "OpenAlex")

        all_records.extend(final_j)
        summary.append({
            "Journal": jcfg["name"],
            "Total": len(final_j),
            "PubMed": pm_final,
            "OpenAlex": oa_final,
        })

    out_path = "mammography_papers_2024_present.csv"
    fieldnames = ["Journal", "Title", "Authors", "PubDate", "DOI", "PMID", "Abstract"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in all_records:
            writer.writerow({k: r[k] for k in fieldnames})

    print("\n" + "=" * 60)
    print("COLLECTION SUMMARY")
    print("=" * 60)
    total_all = 0
    for s in summary:
        total_all += s["Total"]
        print(f"{s['Journal']}: {s['Total']} papers (PubMed: {s['PubMed']}, OpenAlex supplement: {s['OpenAlex']})")
    print(f"TOTAL: {total_all} papers saved to {out_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()
