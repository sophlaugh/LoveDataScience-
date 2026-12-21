"""Inventory historical plates and compare the displayed attribution to their
linked Commons record. A human review of caption and reuse terms remains necessary."""
import csv
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def record(p):
    text=p.read_text(encoding='utf-8')
    rows=[]
    for plate in re.findall(r'<figure class="archive-plate".*?</figure>',text,re.S):
        field=lambda attr: unescape(re.search(r'\b'+attr+r'="([^"]+)"',plate).group(1))
        caption=unescape(re.sub(r'<[^>]+>','',re.search(r'<figcaption>(.*?)</figcaption>',plate,re.S).group(1)))
        license_links=re.findall(r'href="(https://creativecommons.org/[^"]+)"',plate)
        rows.append([p.relative_to(ROOT).as_posix(),field('id'),field('href'),field('src'),field('alt'),caption,'; '.join(license_links)])
    return rows


def check(row):
    url=row[2]
    try:
        with urlopen(Request(url,headers={'User-Agent':'LoveDataScience educational image attribution audit/1.0'}),timeout=15) as r:
            html=r.read(4*1024*1024).decode('utf-8','replace')
            licenses=sorted(set(re.findall(r'https?://creativecommons\.org/(?:licenses|publicdomain)/[\w-]+/[\d.]+/?',html)))
            status=f'HTTP {r.status}; license links: '+('; '.join(licenses) or 'none detected; source may declare public domain')
    except Exception as e:
        status='Source retrieval unavailable: '+str(e)
    return row+[status]


def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);a=ap.parse_args()
    rows=[r for p in sorted((ROOT/'AI-for-Seniors/Chapters').glob('*/index.html')) for r in record(p)]
    with ThreadPoolExecutor(max_workers=5) as ex: rows=list(ex.map(check,rows))
    with open(a.output,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(('chapter','plate','source record','image file','alt text','published caption/credit','stated CC link','source retrieval'));w.writerows(rows)
    print(f'{len(rows)} plates; {sum(bool(r[4]) for r in rows)} alt texts; {sum(r[-1].startswith("HTTP 200") for r in rows)} accessible source records')
    for r in rows: print(r[1],r[-1])

if __name__=='__main__':main()
