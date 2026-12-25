import unittest
from alpha import recommend, demo_model
from workflow import Workflow

class FallbackTests(unittest.TestCase):
    def setUp(self):
        self.w = Workflow(demo_model(), ':memory:')

    def tearDown(self):
        self.w.db.close()

    def test_requested_genre_fails_closed(self):
        code, out = recommend(self.w, {'user_id': 1, 'genre': 'комедия'}, True)
        self.assertEqual(code, 503)
        self.assertEqual(out['status'], 'degraded_unavailable')
        self.assertEqual(out['error'], 'genre_filter_unavailable')
        self.assertEqual(out['results'], [])

    def test_no_genre_uses_safe_fallback_and_keeps_quarantine(self):
        self.w.feedback({'movie_id': 3, 'action': 'escalate', 'actor': 'viewer_demo'})
        code, out = recommend(self.w, {'user_id': 1}, True)
        self.assertEqual(code, 200)
        self.assertEqual(out['status'], 'fallback')
        ids = [x['movie_id'] for x in out['results']]
        self.assertNotIn(1, ids)
        self.assertNotIn(3, ids)
        self.assertTrue(set(ids).issubset({2, 5}))

    def test_fallback_still_validates_user_id(self):
        code, out = recommend(self.w, {'user_id': True, 'genre': 'комедия'}, True)
        self.assertEqual(code, 400)
        self.assertEqual(out['error'], 'user_id_must_be_integer')

    def test_normal_mode_keeps_genre_filter(self):
        code, out = recommend(self.w, {'user_id': 1, 'genre': 'комедия'}, False)
        self.assertEqual(code, 200)
        self.assertTrue(all('Comedy' in x['genres'] for x in out['results']))

if __name__ == '__main__':
    unittest.main()
