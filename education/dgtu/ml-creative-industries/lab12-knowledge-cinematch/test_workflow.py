import unittest,json
from workflow import Workflow
from module import Ranker
def fixture():
    movies={1:{'title':'A','genres':'Drama'},2:{'title':'B','genres':'Comedy'},3:{'title':'C','genres':'Comedy'}}
    return Workflow(Ranker(movies,[(1,1,5,1),(2,2,5,1),(3,3,5,1)],{1,2},'synthetic-v1'),':memory:')
def scenario():
    w=fixture()
    steps=[]
    def call(method,r):
        code,out=getattr(w,method)(r)
        steps.append({'method':method,'input':r,'http_status':code,'output':out})
        return out
    call('recommend',{'user_id':1,'genre':'комедия'})
    call('feedback',{'movie_id':2,'action':'correct','actor':'viewer_demo','proposed_genre':'Drama'})
    call('recommend',{'user_id':1,'genre':'комедия'})
    call('feedback',{'movie_id':2,'action':'escalate','actor':'viewer_demo'})
    call('recommend',{'user_id':1,'genre':'комедия'})
    call('feedback',{'movie_id':2,'action':'select','actor':'viewer_demo'})
    return w,steps
class Tests(unittest.TestCase):
    def test_scenario(self):
        w,s=scenario()
        self.assertEqual([x['movie_id'] for x in s[0]['output']['results']],[2])
        self.assertEqual(s[1]['output']['status'],'pending_review')
        self.assertEqual(s[2]['output']['results'],s[0]['output']['results'])
        self.assertEqual(s[4]['output']['status'],'no_matches')
        self.assertEqual(s[5]['http_status'],400)
        self.assertEqual(w.model.movies[2]['genres'],'Comedy')
        self.assertEqual(w.db.execute('SELECT count(*) FROM feedback').fetchone()[0],2)
        w.db.close()
    def test_unknown(self):
        w=fixture()
        self.assertEqual(w.recommend({'user_id':1,'genre':'unknown'})[1]['reason'],'unknown_genre')
        self.assertEqual(w.feedback({'movie_id':2,'action':'correct','actor':'admin','proposed_genre':'Drama'})[0],400)
        w.db.close()
    def test_blank_and_invalid_genres(self):
        w=fixture()
        try:
            for genre in ('', '   ', 42, 'x'*81):
                with self.subTest(genre=genre):
                    code,out=w.recommend({'user_id':1,'genre':genre})
                    self.assertEqual(code,400)
                    self.assertEqual(out['error'],'invalid_genre')
            self.assertEqual(w.recommend({'user_id':1})[0],200)
        finally:
            w.db.close()
if __name__=='__main__':unittest.main()
