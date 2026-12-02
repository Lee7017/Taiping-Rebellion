"""Regenerate offline data.js and independent library snapshots from the full events.json backup."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
obj=json.loads((root/'events.json').read_text(encoding='utf-8'))
assert obj['schemaVersion'] in (1,2) and isinstance(obj['events'],list)
if obj.get('sourceSchemaVersion')==1:
    for key in ('sources','passages'):
        (root/(key+'.json')).write_text(json.dumps(obj[key],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (root/'source-library.json').write_text(json.dumps({k:obj[k] for k in ('sourceSchemaVersion','sources','passages')},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(root/'data.js').write_text('window.ATLAS_DATA = '+json.dumps(obj,ensure_ascii=False).replace('</','<\\/')+';\n',encoding='utf-8')
print('已同步离线镜像和史料库快照。若之前有浏览器本地编辑，请先备份，再恢复初始数据。')

if obj.get('mainlineSchemaVersion')==1:
    (root/'mainline-index.json').write_text(json.dumps({'mainline':'太平天国','events':{e['id']:{'title':e['title'],**e['mainline']} for e in obj['events']}},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (root/'research_queue.json').write_text(json.dumps([{'id':e['id'],'title':e['title'],'researchStatus':e['researchStatus'],'sources':e['sources']} for e in obj['events'] if e['researchStatus']!='reviewed'],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
