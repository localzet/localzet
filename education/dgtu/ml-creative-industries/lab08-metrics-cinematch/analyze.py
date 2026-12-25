import csv, math
from pathlib import Path
from statistics import mean
def dcg(g):
    return sum((2**v-1)/math.log2(i+2) for i,v in enumerate(g))
def ndcg(g,ideal):
    d=dcg(ideal)
    return dcg(g)/d if d else None
assert abs(ndcg([1,2,0],[2,1,0])-0.7967075809905066)<1e-9
assert ndcg([2,1],[2,1])==1
assert ndcg([],[2,1])==0
assert ndcg([],[0]) is None
p=Path(__file__).resolve().parent.parent/'lab07-baseline-cinematch/results/validation_anonymized.csv'
with p.open(encoding='utf-8') as f: rows=list(csv.DictReader(f))
assert len(rows)==610
def report(name,rs):
    nd=[float(r['ndcg_at_10']) for r in rs if r['ndcg_at_10']!='']
    hit=[int(r['hit_at_10']) for r in rs if r['hit_at_10']!='']
    print(name,len(rs),len(nd),mean(nd),len(hit),mean(hit),sum(int(r['observed_top_10'])==0 for r in rs))
report('all',rows)
for name,fn in [('1–10',lambda n: n<=10),('11–30',lambda n:10<n<=30),('>30',lambda n:n>30)]:
    report(name,[r for r in rows if fn(int(r['validation_ratings']))])
for name,fn in [('1–5 positive',lambda n:0<n<=5),('>5 positive',lambda n:n>5)]:
    report(name,[r for r in rows if fn(int(r['positive_validation']))])
miss=[r for r in rows if r['hit_at_10']=='0']
zero=[r for r in miss if int(r['observed_top_10'])==0]
partial=[r for r in miss if float(r['ndcg_at_10'])>0]
low=[r for r in miss if int(r['observed_top_10'])>0 and float(r['ndcg_at_10'])==0]
print('miss',len(miss),'unjudged',len(zero),'partial',len(partial),'low',len(low), 'low example',low[0]['case_id'])
assert (len(miss),len(zero),len(partial),len(low))==(373,328,31,14)
