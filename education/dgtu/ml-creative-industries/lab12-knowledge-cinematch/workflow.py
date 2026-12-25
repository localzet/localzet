import json, sqlite3, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'lab11-module-cinematch'))
from module import CONFIG
K=json.loads((ROOT/'knowledge.json').read_text(encoding='utf-8'))
class Workflow:
    def __init__(self,model,db):
        self.model=model
        self.db=sqlite3.connect(db)
        self.db.execute("CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY, movie_id INTEGER, action TEXT, actor TEXT, proposed_genre TEXT, status TEXT, data_version TEXT)")
        self.db.commit()
    def recommend(self,request):
        if not isinstance(request,dict) or set(request)-{'user_id','genre'}:
            return 400,{'status':'error','error':'invalid_fields'}
        code,out=self.model.respond({'user_id':request.get('user_id')})
        if code!=200:return code,out
        genre=request.get('genre')
        if genre is not None:
            if not isinstance(genre,str) or not genre.strip() or len(genre)>80:return 400,{'status':'error','error':'invalid_genre'}
            genre=K['aliases'].get(genre.strip().lower(),genre.strip())
            if genre not in K['genres']:
                return 200,{**out,'status':'no_matches','results':[],'reason':'unknown_genre','knowledge_version':K['version']}
        u=request['user_id']
        blocked={r[0] for r in self.db.execute("SELECT movie_id FROM feedback WHERE action='escalate' AND status='pending_review' AND data_version=?",(self.model.data_version,))}
        ids=[m for m in self.model.rank if m in self.model.allowed and m not in blocked and m not in self.model.seen.get(u,set()) and (genre is None or genre in self.model.movies[m]['genres'].split('|'))][:CONFIG['k']]
        out['results']=[{'movie_id':m,'title':self.model.movies[m]['title'],'genres':self.model.movies[m]['genres'],'score':self.model.counts[m],'source':self.model.data_version,'rights_status':'local_research_allowed'} for m in ids]
        out['status']=('ok' if u in self.model.seen else 'cold_start') if ids else 'no_matches'
        out['knowledge_version']=K['version']
        out['genre_filter']=genre
        return 200,out
    def feedback(self,r):
        def error(reason):return 400,{'status':'error','error':reason,'model_updated':False}
        if not isinstance(r,dict) or set(r)-{'movie_id','action','actor','proposed_genre'}:return error('invalid_fields')
        m,a,actor,g=(r.get(k) for k in ('movie_id','action','actor','proposed_genre'))
        if type(m) is not int or m not in self.model.movies:return error('unknown_movie')
        if actor!='viewer_demo' or a not in ('select','reject','correct','escalate'):return error('invalid_action_or_role')
        if a=='select' and (m not in self.model.allowed or self.db.execute("SELECT 1 FROM feedback WHERE movie_id=? AND action='escalate' AND status='pending_review' AND data_version=?",(m,self.model.data_version)).fetchone()):return error('movie_not_allowed')
        if a=='correct' and (not isinstance(g,str) or g not in K['genres']):return error('invalid_genre')
        if a!='correct' and g is not None:return error('unexpected_genre')
        status='pending_review' if a in ('correct','escalate') else 'recorded'
        with self.db:
            cur=self.db.execute("INSERT INTO feedback(movie_id,action,actor,proposed_genre,status,data_version) VALUES(?,?,?,?,?,?)",(m,a,actor,g,status,self.model.data_version))
        return 200,{'event_id':cur.lastrowid,'status':status,'movie_id':m,'action':a,'proposed_genre':g,'model_updated':False}
