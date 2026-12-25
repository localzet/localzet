import json
from pathlib import Path
from test_workflow import scenario
w,steps=scenario()
p=Path('results');p.mkdir(exist_ok=True)
(p/'feedback_examples.json').write_text(json.dumps({'steps':steps,'journal':w.db.execute('SELECT * FROM feedback ORDER BY id').fetchall(),'catalog_after':w.model.movies},ensure_ascii=False,indent=2),encoding='utf-8')
w.db.close()
