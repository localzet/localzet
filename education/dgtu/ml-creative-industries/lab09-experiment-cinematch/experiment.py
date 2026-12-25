import argparse, sys, json, math, hashlib, platform
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'lab07-baseline-cinematch'))
from baseline import read_data, split, grade, dcg

def run(source):
    movies, ratings = read_data(source)
    parts = split(ratings)
    counts = Counter(m for u,m,r,t in parts['train'] if r>=4)
    catalog = {m for u,m,r,t in parts['train']}
    genres = {m:movies[m]['genres'].split('|') for m in catalog}
    df = Counter(g for gs in genres.values() for g in gs)
    vocab = sorted(df)
    idf = [math.log((1+len(catalog))/(1+df[g]))+1 for g in vocab]
    def norm(v):
        n=math.sqrt(sum(x*x for x in v))
        return [x/n for x in v] if n else v
    vectors={m:norm([w if g in gs else 0 for g,w in zip(vocab,idf)]) for m,gs in genres.items()}
    train=defaultdict(list)
    truth=defaultdict(dict)
    for u,m,r,t in parts['train']: train[u].append((m,r))
    for u,m,r,t in parts['validation']: truth[u][m]=grade(r)
    ranking=sorted(counts,key=lambda m:(-counts[m],m))
    rows=[]
    for u,items in sorted(train.items()):
        seen={m for m,r in items}
        profile=norm([sum(vectors[m][i] for m,r in items if r>=4) for i in range(len(vocab))])
        cand=[m for m in ranking if m not in seen]
        b=cand[:10]
        c=sorted(cand,key=lambda m:(-sum(x*y for x,y in zip(vectors[m],profile)),m))[:10] if any(profile) else b
        y=truth[u]
        ideal=dcg(sorted(y.values(),reverse=True)[:10])
        pos=sum(g==2 for g in y.values())
        def evaluate(rec):
            assert not seen.intersection(rec) and len(rec)==len(set(rec))
            g=[y.get(m,0) for m in rec]
            return dict(nd=dcg(g)/ideal if ideal else None,hit=int(2 in g) if pos else None,obs=sum(m in y for m in rec),rec=rec,g=g)
        rows.append(dict(n=len(y),pos=pos,b=evaluate(b),c=evaluate(c)))
    def stats(rs,k):
        nd=[r[k]['nd'] for r in rs if r[k]['nd'] is not None]
        hit=[r[k]['hit'] for r in rs if r[k]['hit'] is not None]
        return dict(n=len(rs),nd=sum(nd)/len(nd),hit=sum(hit)/len(hit),miss=hit.count(0),zero=sum(r[k]['obs']==0 for r in rs))
    segments=[dict(name=name,b=stats(rs,'b'),c=stats(rs,'c')) for name,rs in [('all',rows),('1–10',[r for r in rows if r['n']<=10]),('11–30',[r for r in rows if 10<r['n']<=30]),('>30',[r for r in rows if r['n']>30])]]
    assert len(rows)==610 and [len(parts[k]) for k in ('train','validation','test')]==[62070,19067,19699]
    assert abs(segments[0]['b']['nd']-0.08785510932151701)<1e-10
    return dict(segments=segments,idf_sha256=hashlib.sha256(json.dumps(list(zip(vocab,idf)),separators=(',',':')).encode()).hexdigest(),python=platform.python_version(),seed=None)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source')
    p.add_argument('--output',default='results/replication.json')
    a=p.parse_args()
    result=run(a.source)
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))
