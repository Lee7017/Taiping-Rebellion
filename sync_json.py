"""Regenerate all derived data files from the current events.json."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
obj=json.loads((root/'events.json').read_text(encoding='utf-8'))
expected={'schemaVersion','period','storylines','places','sources','events','sourceSchemaVersion','passages','mainlineSchemaVersion','categorySchemaVersion','categories','books','bookSchemaVersion'}
assert set(obj)==expected and obj['schemaVersion']==4 and isinstance(obj['events'],list), '仅支持当前数据格式'
assert all(set(p)<={'id','name','lon','lat','modern','precision','aliases'} for p in obj['places'].values()), '地点字段不符合当前格式'
def write(name,value):
    (root/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for key in ('sources','passages','books'):
    write(key+'.json',obj[key])
write('source-library.json',{k:obj[k] for k in ('sourceSchemaVersion','bookSchemaVersion','books','sources','passages')})
write('mainline-index.json',{'mainline':'太平天国','events':{e['id']:{'title':e['title'],**e['mainline'],'storylineIds':e['storylineIds']} for e in obj['events']}})
write('person-index.json',{'events':{e['id']:{'personNames':e['personNames'],'personReferences':e.get('personReferences',[]),'personRoles':e.get('personRoles',{})} for e in obj['events']}})
(root/'data.js').write_text('window.ATLAS_DATA = '+json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n',encoding='utf-8')
print('已同步当前数据库、离线镜像及索引。')
