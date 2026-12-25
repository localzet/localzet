"""CineMatch / Lab 7: deterministic train-only popularity baseline."""
from __future__ import annotations
import argparse, csv, hashlib, io, json, math, platform, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from urllib.request import urlopen

BLOBS={"ratings.csv":"51974adb19938bda0e00b2d8c051438fb33893f0","movies.csv":"2c1b2e74fe24d0fc851aa9745702fcd7777f690a"}
MIRROR="https://raw.githubusercontent.com/smanihwr/ml-latest-small/master/"
VERSION="cinematch-popularity-v1.0.0"
def read_data(source):
    if source:
        p=Path(source)
        if p.is_file():
            with zipfile.ZipFile(p) as z:data={n:z.read("ml-latest-small/"+n) for n in BLOBS}
        else:data={n:(p/n).read_bytes() for n in BLOBS}
    else:data={n:urlopen(MIRROR+n,timeout=30).read() for n in BLOBS}
    for n,b in data.items():
        sha=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
        if sha!=BLOBS[n]:raise ValueError(f"{n}: data version mismatch, {sha}")
    movies={int(r["movieId"]):r for r in csv.DictReader(io.StringIO(data["movies.csv"].decode("utf-8-sig")))}
    ratings=[(int(r["userId"]),int(r["movieId"]),float(r["rating"]),int(r["timestamp"])) for r in csv.DictReader(io.StringIO(data["ratings.csv"].decode("utf-8-sig")))]
    if len({(u,m) for u,m,_,_ in ratings})!=len(ratings):raise ValueError("Duplicate userId/movieId; run Lab6 clean step")
    return movies,ratings

def split(rows):
    by=defaultdict(lambda:defaultdict(list))
    for row in rows:by[row[0]][row[3]].append(row)
    result={k:[] for k in ("train","validation","test")}
    for u,ts in by.items():
        times=sorted(ts)
        if len(times)<3:raise ValueError(f"Not evaluable user: {u}")
        a,b=max(1,int(len(times)*.6)),max(1,int(len(times)*.2))
        if a+b>=len(times):a,b=len(times)-2,1
        for i,t in enumerate(times):
            result["train" if i<a else "validation" if i<a+b else "test"].extend(ts[t])
    return result

def grade(rating):return 2 if rating>=4 else 1 if rating>=3 else 0
def dcg(grades):return sum((2**g-1)/math.log2(i+2) for i,g in enumerate(grades))
def evaluate(parts):
    counts=Counter(m for _,m,r,_ in parts["train"] if r>=4)
    ranking=sorted(counts,key=lambda m:(-counts[m],m))
    seen=defaultdict(set);holdout=defaultdict(dict)
    for u,m,_,_ in parts["train"]:seen[u].add(m)
    for u,m,r,_ in parts["validation"]:holdout[u][m]=grade(r)
    detail=[]
    for u,truth in sorted(holdout.items()):
        rec=[m for m in ranking if m not in seen[u]][:10]
        observed=[truth.get(m,0) for m in rec] # unjudged is NOT an observed negative judgement
        best=sorted(truth.values(),reverse=True)[:10];ideal=dcg(best)
        pos=sum(x==2 for x in truth.values())
        detail.append({"userId":u,"NDCG@10":dcg(observed)/ideal if ideal else None,
            "Hit@10":int(2 in observed) if pos else None,"positive_validation":pos,
            "observed_recommended":sum(m in truth for m in rec),
            "recommended_movie_ids":rec,"observed_grades":observed})
    nd=[x["NDCG@10"] for x in detail if x["NDCG@10"] is not None]
    hit=[x["Hit@10"] for x in detail if x["Hit@10"] is not None]
    metrics={"version":VERSION,"k":10,"split_counts":{k:len(v) for k,v in parts.items()},
       "validation_users":len(detail),"NDCG@10":sum(nd)/len(nd) if nd else None,"NDCG_denominator":len(nd),
       "HitRate@10":sum(hit)/len(hit) if hit else None,"HitRate_denominator":len(hit),
       "hits":sum(hit),"top10_no_observed_matches":sum(x["observed_recommended"]==0 for x in detail)}
    return metrics,detail

def run(source,output):
    movies,ratings=read_data(source)
    parts=split(ratings)
    metrics,detail=evaluate(parts)
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    (output/"metrics.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2)+"\n")
    (output/"validation_detail.json").write_text(json.dumps(detail,ensure_ascii=False,indent=2)+"\n")
    with (output/"validation_metrics.csv").open("w",newline="",encoding="utf-8") as f:
        cols=["userId","NDCG@10","Hit@10","positive_validation","observed_recommended","recommended_movie_ids","observed_grades"]
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for d in detail:w.writerow({c:json.dumps(d[c]) if isinstance(d[c],list) else d[c] for c in cols})
    good=sorted((d for d in detail if d["Hit@10"]==1),key=lambda d:(-d["NDCG@10"],d["userId"]))[:10]
    bad=sorted((d for d in detail if d["Hit@10"]==0),key=lambda d:(-d["positive_validation"],d["userId"]))[:10]
    with (output/"case_studies.csv").open("w",newline="",encoding="utf-8") as f:
        cols=["category","userId","NDCG@10","Hit@10","positive_validation","recommended_movie_ids","observed_grades"]
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for category,items in (("success",good),("error",bad)):
            for d in items:w.writerow({**{k:json.dumps(d[k]) if isinstance(d[k],list) else d[k] for k in cols if k!="category"},"category":category})
    (output/"environment.json").write_text(json.dumps({"python":platform.python_version(),"platform":platform.platform(),"seed":None,"dependencies":"standard library"},indent=2))
    print(json.dumps(metrics,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("command",choices=["run"]);p.add_argument("--source");p.add_argument("--output",default="results")
    a=p.parse_args();run(a.source,a.output)
