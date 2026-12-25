import json, sys, hashlib
from pathlib import Path
from collections import Counter, defaultdict
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'lab07-baseline-cinematch'))
from baseline import read_data, split, BLOBS
CONFIG=json.loads((ROOT/'config.json').read_text())
class Ranker:
    def __init__(self,movies,train,allowed,data_version):
        self.movies=movies
        self.allowed=frozenset(allowed)
        self.data_version=data_version
        self.seen=defaultdict(set)
        self.counts=Counter()
        for u,m,r,t in train:
            if m not in movies: raise ValueError('unknown movie')
            self.seen[u].add(m)
            if r>=CONFIG['positive_rating']: self.counts[m]+=1
        self.rank=sorted(self.counts,key=lambda m:(-self.counts[m],m))
    def respond(self,request):
        def result(status,items=None,error=None):
            return {'status':status,'error':error,'model':CONFIG['model'],'model_version':CONFIG['model_version'],'data_version':self.data_version,'results':items or [],'human_decision_required':True}
        if not isinstance(request,dict): return 400,result('error',error='object_required')
        if set(request)!={'user_id'}: return 400,result('error',error='invalid_fields')
        u=request['user_id']
        if type(u) is not int: return 400,result('error',error='user_id_must_be_integer')
        if not 1<=u<=CONFIG['max_user_id']: return 400,result('error',error='user_id_out_of_range')
        ids=[m for m in self.rank if m in self.allowed and m not in self.seen.get(u,set())][:CONFIG['k']]
        items=[{'movie_id':m,'title':self.movies[m]['title'],'genres':self.movies[m]['genres'],'score':self.counts[m],'source':self.data_version,'rights_status':'local_research_allowed'} for m in ids]
        return 200,result(('ok' if u in self.seen else 'cold_start') if items else 'no_matches',items)
def load(source,rights):
    movies,ratings=read_data(source)
    raw=Path(rights).read_bytes()
    registry=json.loads(raw)
    if registry.get('dataset_blobs')!=BLOBS or registry.get('scope')!='local_research' or registry.get('approved') is not True:
        raise ValueError('data rights not approved')
    allowed=registry.get('allowed_movie_ids')
    if not isinstance(allowed,list) or any(type(m) is not int or m not in movies for m in allowed):
        raise ValueError('invalid rights registry')
    return Ranker(movies,split(ratings)['train'],allowed,'MovieLens:'+BLOBS['movies.csv']+':'+BLOBS['ratings.csv']+':rights:'+hashlib.sha256(raw).hexdigest())
