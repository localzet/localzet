import json
from pathlib import Path
from test_module import CASES,fixture
rows=[]
for name,request,code,status,ids in CASES:
    actual,out=fixture().respond(request)
    rows.append({'case':name,'input':request,'expected':{'http_status':code,'status_or_error':status,'ids':ids},'http_status':actual,'output':out})
p=Path(__file__).resolve().parent/'results'/'api_examples.json'
p.parent.mkdir(exist_ok=True)
p.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print(p)
