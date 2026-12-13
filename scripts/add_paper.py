"""Parse a GitHub issue-form body and prepend the paper to papers.json."""
import json, os, re, urllib.request, xml.etree.ElementTree as ET
from datetime import date, datetime

ATOM = "{http://www.w3.org/2005/Atom}"


def parse_form(body):
    fields = {}
    for m in re.finditer(r"^### (.+?)\s*\n(.*?)(?=^### |\Z)", body, re.S | re.M):
        value = m.group(2).strip()
        fields[m.group(1).strip().lower()] = "" if value == "_No response_" else value
    return fields


def arxiv_meta(url):
    m = re.search(r"arxiv\.org/(?:abs|pdf|html)/(\d{4}\.\d{4,5})", url)
    if not m:
        return {}
    try:
        with urllib.request.urlopen(f"https://export.arxiv.org/api/query?id_list={m.group(1)}", timeout=20) as r:
            entry = ET.fromstring(r.read()).find(f"{ATOM}entry")
        names = [a.findtext(f"{ATOM}name") for a in entry.findall(f"{ATOM}author")]
        return {
            "title": " ".join(entry.findtext(f"{ATOM}title").split()),
            "authors": ", ".join(n.split()[-1] for n in names),
            "year": int(entry.findtext(f"{ATOM}published")[:4]),
            "url": f"https://arxiv.org/abs/{m.group(1)}",
            "abstract": " ".join(entry.findtext(f"{ATOM}summary").split()),
        }
    except Exception as e:
        print(f"arXiv lookup failed: {e}")
        return {}


def read_date(s):
    try:
        return datetime.strptime(s.strip(), "%d-%m-%Y").date().isoformat()
    except ValueError:
        return date.today().isoformat()


f = parse_form(os.environ["ISSUE_BODY"])
url = f.get("link", "")
meta = arxiv_meta(url)
fallback_title = os.environ.get("ISSUE_TITLE", "").removeprefix("[Paper]").strip()

paper = {
    "id": int(os.environ.get("ISSUE_NUMBER", 0)),
    "title": f.get("title") or meta.get("title") or fallback_title or url,
    "authors": meta.get("authors", ""),
    "year": meta.get("year"),
    "url": meta.get("url", url),
    "abstract": f.get("abstract") or meta.get("abstract", ""),
    "learnings": f.get("what i learnt", ""),
    "tags": [t.strip().lower() for t in f.get("tags", "").split(",") if t.strip()],
    "rating": int(f["rating"]) if f.get("rating", "").isdigit() else None,
    "read": read_date(f.get("date read", "")),
}

with open("_data/papers.json") as fh:
    papers = json.load(fh)
papers.insert(0, paper)
with open("_data/papers.json", "w") as fh:
    json.dump(papers, fh, indent=2, ensure_ascii=False)
    fh.write("\n")
print(f"Added: {paper['title']}")
