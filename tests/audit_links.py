"""Read-only deployed URL audit. Generates a TSV report; external failures are
recorded, not treated as proof that an external resource is absent."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit, urldefrag, unquote
from urllib.request import Request, build_opener, HTTPRedirectHandler

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links = set()
        self.ids = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if d.get("id"):
            self.ids.add(d["id"])
        self.links.update(d[k] for k in ("href", "src", "poster") if d.get(k))


class PublicRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not (newurl.startswith("https://sophlaugh.github.io/LoveDataScience-/") or public_external(newurl)):
            raise ValueError("Redirect target excluded from public audit")
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def fetch(url):
    try:
        with build_opener(PublicRedirect()).open(Request(url, headers={"User-Agent":"LoveDataScience educational link audit/1.0"}), timeout=12) as r:
            payload = r.read(12 * 1024 * 1024)
            return str(r.status), r.geturl(), r.headers.get_content_type(), payload
    except Exception as error:
        return "unavailable", url, "", str(error).encode()


def public_external(url):
    # Never follow storage, sign-in, account, or token-bearing links.
    part=urlsplit(url)
    host=(part.hostname or '').lower()
    return (not part.username and not part.password and not part.query
            and (host in ("commons.wikimedia.org","upload.wikimedia.org","thumb.wikimedia.org","creativecommons.org","github.com","arxiv.org","www.python.org","docs.python.org","numpy.org","jupyterlab.readthedocs.io","www.computerhistory.org","timeline.intel.com","www.ibm.com","www.nasa.gov","www.sri.com","www.darpa.mil") or host.endswith(".nasa.gov"))
            and not any(k in part.path.lower() for k in ('/login','/signin','/share/','/account/','/oauth/','/token/')))

def main():
    args = argparse.ArgumentParser()
    args.add_argument("--base", default="https://sophlaugh.github.io/LoveDataScience-/")
    args.add_argument("--output", required=True)
    args.add_argument("--internal-only", action="store_true")
    ns = args.parse_args()
    base = ns.base.rstrip("/") + "/"
    refs = set()
    html_files = [p for p in ROOT.rglob("*.html") if not any(x.startswith(".") or x=="output" for x in p.relative_to(ROOT).parts)]
    # Deployed HTML, not just the local checkout, supplies the link list.
    pages = {urljoin(base,p.relative_to(ROOT).as_posix()) for p in html_files}
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = dict(zip(sorted(pages), pool.map(fetch, sorted(pages))))
        for url,(status,final,typ,body) in results.items():
            if status.startswith("2") and "html" in typ:
                refs.update((url,urljoin(final,u)) for u in Links(body.decode("utf-8","replace")).links)
        # Additionally audit repository README/lesson links via the published path.
        for p in ROOT.rglob("*.md"):
            rel = p.relative_to(ROOT)
            if any(x.startswith(".") or x in ("output","docs") for x in rel.parts):
                continue
            source = urljoin(base,rel.as_posix())
            refs.update((source,urljoin(source,u)) for u in re.findall(r"\[[^\]]+\]\(((?:[^\s()]|\([^()]*\))+)\)",p.read_text(encoding="utf-8")))
        targets = sorted({urldefrag(u)[0] for _,u in refs if urlsplit(u).scheme in ("http","https") and (u.startswith(base) or (not ns.internal_only and public_external(u)))} - results.keys())
        results.update(zip(targets,pool.map(fetch,targets)))
    rows=[]
    for source,u in sorted(refs | {(url,url) for url in pages}):
        target,anchor=urldefrag(u)
        if target not in results:
            if urlsplit(target).scheme in ("http","https") and not target.startswith(base):
                rows.append((source, (urlsplit(target).hostname or "external") + " [excluded]", "external","not checked","","External destination excluded from this public audit",""))
            continue
        status,final,typ,body=results[target]
        internal=target.startswith(base)
        note=""
        if status.startswith("2"):
            if anchor and internal and "html" in typ:
                if unquote(anchor) not in Links(body.decode("utf-8","replace")).ids:
                    note="missing anchor"
            elif anchor and internal and urlsplit(target).path.endswith(".md"):
                text=body.decode("utf-8","replace")
                headings=re.findall(r"^#{1,6} +(.+)$",text,re.M)
                slugs=[re.sub(r"[^\w -]","",h.lower()).replace(" ","-") for h in headings]
                if unquote(anchor) not in slugs:
                    note="markdown heading not found"
            ext=urlsplit(target).path.lower()
            if ext.endswith(".pdf") and not body.startswith(b"%PDF"):
                note="invalid PDF signature"
            if ext.endswith(".ipynb"):
                import json
                try:
                    assert isinstance(json.loads(body)["cells"],list)
                except Exception:
                    note="invalid notebook"
            if internal and ext.endswith((".py",".txt",".md",".json")) and "html" in typ:
                note="unexpected HTML instead of download"
        else:
            note=body.decode("utf-8","replace")[:180]
        rows.append((source,u,"internal" if internal else "external",status,typ,note,final))
    with open(ns.output,"w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,delimiter="\t",lineterminator="\n")
        writer.writerow(("source","target","scope","status","content_type","finding","final_url"))
        writer.writerows(rows)
    bad=[r for r in rows if r[2]=="internal" and (not r[3].startswith("2") or r[5])]
    print(f"{len(rows)} references; {len(results)} distinct fetches; {len(bad)} internal findings")
    for row in bad: print(row[1],row[3],row[5])
    print("External unavailable:",sum(r[2]=="external" and r[3]=="unavailable" for r in rows))
    print("External excluded:",sum(r[2]=="external" and r[3]=="not checked" for r in rows))
    if bad:
        raise SystemExit(1)


if __name__=="__main__":
    main()
