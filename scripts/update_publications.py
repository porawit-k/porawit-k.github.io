"""Quarterly updater: add new papers from PubMed and ORCID to data/publications.json.

- New PubMed records for the author query are added with an automatic topic guess.
- Entries marked "Advance online publication" get volume/issue/pages once PubMed has them.
- ORCID works with a DOI that is not on the list yet are added using Crossref metadata.
Writes a short Markdown summary to $GITHUB_STEP_SUMMARY / changes.md when something changed.
Standard library only, so it runs on GitHub Actions without installs.
"""
import datetime, json, os, pathlib, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data/publications.json"
SITE = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
UA = {"User-Agent": "personal-website-updater/1.0 (GitHub Actions)"}
TODAY = datetime.date.today().isoformat()
SMALL = {"of", "and", "the", "in", "for", "on", "a", "an", "to", "with", "at", "by"}

RULES = [  # first match wins
    ("implant", r"implant"),
    ("gero", r"older adult|elderly|geriatr|gerodont|xerostomia|dry mouth|special care|nursing home|dementia|aged care"),
    ("digital", r"cad[- /]?cam|3d[- ]print|digital|scanner|denture|crown|prosth|occlusion|milled|additive manufactur"),
    ("bio", r"hydroxyapatite|cement|pulp|bone|regenerat|stem cell|biomaterial|enamel|dentin|scaffold|remineral"),
]


def get(url, accept=None):
    h = dict(UA)
    if accept:
        h["Accept"] = accept
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40) as r:
                return r.read()
        except Exception as ex:  # retry transient errors
            if i == 2:
                raise
            time.sleep(3 * (i + 1))


def title_case(s):
    words = s.split()
    return " ".join(w if (i and w.lower() in SMALL) else (w[:1].upper() + w[1:]) for i, w in enumerate(words))


def guess_topic(text):
    t = text.lower()
    for topic, pat in RULES:
        if re.search(pat, t):
            return topic
    return "misc"


def norm_doi(d):
    return (d or "").lower().strip().removeprefix("https://doi.org/")


def apa_name(last, initials):
    return f"{last}, " + " ".join(f"{c}." for c in initials) if initials else last


def pubmed_records():
    q = urllib.parse.quote(SITE["pubmed_query"])
    ids = json.loads(get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=500&term={q}"))["esearchresult"]["idlist"]
    if not ids:
        return []
    root = ET.fromstring(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=" + ",".join(ids)))
    out = []
    for art in root.iter("PubmedArticle"):
        mc = art.find("MedlineCitation")
        a = mc.find("Article")
        j = a.find("Journal")
        ji = j.find("JournalIssue")
        year = ji.findtext("PubDate/Year") or (ji.findtext("PubDate/MedlineDate") or "")[:4] or a.findtext("ArticleDate/Year") or ""
        doi = ""
        for el in art.iter("ArticleId"):
            if el.get("IdType") == "doi":
                doi = el.text or ""
        pages = a.findtext("Pagination/MedlinePgn") or ""
        if not pages:
            for el in a.findall("ELocationID"):
                if el.get("EIdType") == "pii" and el.text:
                    pages = el.text
        pages = pages.replace("-", "–")
        authors = []
        for au in a.findall("AuthorList/Author"):
            if au.findtext("LastName"):
                authors.append(apa_name(au.findtext("LastName"), au.findtext("Initials") or ""))
            elif au.findtext("CollectiveName"):
                authors.append(au.findtext("CollectiveName"))
        title = "".join(a.find("ArticleTitle").itertext()).strip().rstrip(".")
        kw = " ".join(k.text or "" for k in mc.iter("Keyword"))
        jt = j.findtext("Title") or ""
        jt = re.split(r"\s*:\s*", jt)[0]
        out.append(dict(pmid=mc.findtext("PMID"), doi=doi, title=title, year=int(year) if year.isdigit() else TODAY[:4],
                        journal=title_case(jt), volume=ji.findtext("Volume") or "", issue=ji.findtext("Issue") or "",
                        pages=pages if ji.findtext("Volume") else "", authors=authors, kw=kw))
    return out


def orcid_dois():
    data = json.loads(get(f"https://pub.orcid.org/v3.0/{SITE['orcid']}/works", "application/json"))
    out = set()
    for g in data.get("group", []):
        for x in g.get("external-ids", {}).get("external-id", []):
            if x.get("external-id-type") == "doi":
                out.add(norm_doi(x.get("external-id-value")))
    return out


def crossref(doi):
    m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi)))["message"]
    authors = [apa_name(a.get("family", ""), "".join(p[0] for p in re.split(r"[\s.-]+", a.get("given", "")) if p)) for a in m.get("author", [])]
    year = (m.get("published-print") or m.get("published-online") or m.get("issued") or {}).get("date-parts", [[None]])[0][0]
    return dict(title=(m.get("title") or [""])[0], journal=title_case((m.get("container-title") or [""])[0]), year=year or int(TODAY[:4]),
                volume=m.get("volume", ""), issue=m.get("issue", ""), pages=(m.get("page") or m.get("article-number") or "").replace("-", "–"), authors=authors)


def entry(rec, topic):
    p = dict(topic=topic, authors=rec["authors"], year=rec["year"], title=rec["title"], journal=rec["journal"],
             volume=rec.get("volume", ""), issue=rec.get("issue", ""), pages=rec.get("pages", ""), doi=rec.get("doi", ""),
             pmid=rec.get("pmid", ""), url=f"https://doi.org/{rec['doi']}" if rec.get("doi") else f"https://pubmed.ncbi.nlm.nih.gov/{rec.get('pmid')}/",
             note="" if rec.get("volume") else "Advance online publication", kind="article", added=TODAY)
    return p


def main():
    pubs = json.loads(DATA.read_text(encoding="utf-8"))
    have_doi = {norm_doi(p.get("doi")): p for p in pubs if p.get("doi")}
    have_pmid = {p.get("pmid"): p for p in pubs if p.get("pmid")}
    added, updated, errors = [], [], []

    try:
        for r in pubmed_records():
            old = have_pmid.get(r["pmid"]) or have_doi.get(norm_doi(r["doi"]))
            if old:
                if not old.get("pmid"):
                    old["pmid"] = r["pmid"]
                if old.get("note") == "Advance online publication" and r["volume"]:
                    old.update(volume=r["volume"], issue=r["issue"], pages=r["pages"], year=r["year"], note="")
                    updated.append(old)
                continue
            p = entry(r, guess_topic(r["title"] + " " + r["kw"] + " " + r["journal"]))
            pubs.append(p); added.append(p)
            have_doi[norm_doi(p["doi"])] = p
    except Exception as ex:
        errors.append(f"PubMed: {ex}")

    try:
        for d in sorted(orcid_dois()):
            if d and d not in have_doi:
                r = crossref(d); r["doi"] = d
                p = entry(r, guess_topic(r["title"] + " " + r["journal"]))
                pubs.append(p); added.append(p); have_doi[d] = p
    except Exception as ex:
        errors.append(f"ORCID/Crossref: {ex}")

    if added or updated:
        DATA.write_text(json.dumps(pubs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lines = []
    if added:
        lines.append("### New publications added\n")
        lines += [f"- {p['title']} ({p['journal']}, {p['year']}), topic: **{p['topic']}**. {p['url']}" for p in added]
    if updated:
        lines.append("\n### Volume and pages filled in\n")
        lines += [f"- {p['title']} ({p['journal']} {p['volume']}, {p['pages']})" for p in updated]
    if errors:
        lines.append("\n### Problems\n")
        lines += [f"- {x}" for x in errors]
    text = "\n".join(lines)
    print(text or "No changes.")
    if text:
        (ROOT / "changes.md").write_text(text + "\n", encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text or "No changes.")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"changed={'true' if (added or updated) else 'false'}\n")


if __name__ == "__main__":
    main()
