import unittest,json
from module import Ranker
from pathlib import Path
def fixture():
    movies={i:{'title':f'Synthetic {i}','genres':'Drama'} for i in range(1,5)}
    return Ranker(movies,[(1,1,5,1),(2,2,5,1),(3,2,4,1),(3,3,5,2),(4,4,5,1)],{1,2,3},'synthetic-v1')
CASES=[('normal',{'user_id':1},200,'ok',[2,3]),('cold_start',{'user_id':99},200,'cold_start',[2,1,3]),('empty',{},400,'invalid_fields',[]),('wrong_type',{'user_id':'1'},400,'user_id_must_be_integer',[]),('bool',{'user_id':True},400,'user_id_must_be_integer',[]),('too_large',{'user_id':2147483648},400,'user_id_out_of_range',[]),('array',[],400,'object_required',[]),('unknown_language',{'user_id':'未知'},400,'user_id_must_be_integer',[])]
class Tests(unittest.TestCase):
    def test_cases(self):
        for name,request,code,status,ids in CASES:
            with self.subTest(name=name):
                actual,out=fixture().respond(request)
                self.assertEqual(actual,code)
                self.assertEqual(out['error'] or out['status'],status)
                self.assertEqual([x['movie_id'] for x in out['results']],ids)
    def test_no_matches(self):
        m=fixture();m.allowed=frozenset()
        self.assertEqual(m.respond({'user_id':1})[1]['status'],'no_matches')
if __name__=='__main__':
    unittest.main()
