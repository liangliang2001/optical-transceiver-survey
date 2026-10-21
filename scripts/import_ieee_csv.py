#!/usr/bin/env python3
"""Import IEEE Xplore bibliographic CSV to candidate queue; never infer performance."""
from pathlib import Path
import argparse,csv,re
def normalized(row):
    keys={re.sub(r"[^a-z0-9]","",k.lower()):v for k,v in row.items() if k}
    def f(*ks):
        for k in ks:
            v=keys.get(re.sub(r"[^a-z0-9]","",k.lower()),"")
            if v and v.strip(): return v.strip()
        return ""
    title=f("Document Title","Article Title","Title")
    venue=f("Publication Title","Journal Title","Source Title")
    doi=f("DOI","Digital Object Identifier").removeprefix("https://doi.org/")
    return {"title":title,"authors":f("Authors","Author"),"year":f("Publication Year","Year"),
            "venue":venue,"doi":doi,"source_url":f("Document Link","PDF Link","Link") or
                ("https://doi.org/"+doi if doi else ""),
            "abstract":f("Abstract"),"review_status":"Metadata only"}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("input",help="CSV exported from IEEE Xplore")
    p.add_argument("--output",default="data/candidates.csv")
    p.add_argument("--strict-jssc",action="store_true",
                   help="Ignore rows whose journal title is not JSSC")
    a=p.parse_args()
    with open(a.input,encoding="utf-8-sig",newline="") as f:
        items=[normalized(row) for row in csv.DictReader(f)]
    if a.strict_jssc:
        items=[r for r in items if ("solid-state circuits" in r["venue"].lower()
              or r["venue"].upper()=="JSSC")]
    items=[r for r in items if r["title"]]
    dedup={}
    for r in items:
        k=(r["doi"] or re.sub(r"\W+","",r["title"].lower()))
        dedup[k]=r
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    with open(out,"w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=["title","authors","year","venue","doi","source_url","abstract","review_status"])
        w.writeheader();w.writerows(dedup.values())
    print(f"{len(items)} candidate rows -> {len(dedup)} unique in {out}")
if __name__=="__main__":main()
