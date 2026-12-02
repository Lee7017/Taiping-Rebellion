"""Generate the browser mirror from the single authoritative database."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
obj=json.loads((root/'events.json').read_text(encoding='utf-8'))
expected={'schemaVersion','period','events','places','categories','storylines','persons','factions','documents','chapters','sources','passages'}
assert set(obj)==expected and obj['schemaVersion']==5 and isinstance(obj['events'],list), '仅支持当前数据格式'
for e in obj['events']:
    for r in e['references']:
        assert set(r)<={'passageId','supports','claim','personIds'}
        assert obj['passages'][r['passageId']]['originalText'].strip()
(root/'data.js').write_text('window.ATLAS_DATA = '+json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n',encoding='utf-8')
print('已同步当前数据库和离线镜像。')
