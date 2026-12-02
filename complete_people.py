import json
from pathlib import Path
p=Path(__file__).parent; f=p/'events.json'; x=json.loads(f.read_text());by={e['id']:e for e in x['events']}
refs={'PERS_DPM_SENG':('故宫博物院 · 僧格林沁','https://www.dpm.org.cn/lemmas/243417.html'),'PERS_XM':('中国人民大学清史研究所 · 厦门小刀会','https://iqh.ruc.edu.cn/old/jsmmhsymjjpyj/mmzjymmhs/67e485d16e684b6bb59bcc54fb64d020.htm'),'PERS_LI_KAIFANG':('太平天国史 · 李开芳传','https://szzy.7lue.cn/read/ad2a00c736fb871c1297d7371a99085c/e2f25f5e6c9f529a3adb68ab17ece7b4.md'),'PERS_ZJ2':('清史纪事本末 · 卷五十一','https://ctext.org/wiki.pl?chapter=116651&if=en&remap=gb'),'PERS_WEST2':('中国通史 · 太平军北伐和西征','https://szzy.7lue.cn/read/2d5ee2a71bbbbca268b6559e2fa7c888/c71432e3f1910a8c3bc2deeb6b7c69de.md'),'PERS_HOPE':('中国文化研究院 · 英法联军战事再起','https://chiculture.org.hk/sc/photo-story/1208')}
for k,(t,u) in refs.items():x['sources'][k]={'id':k,'title':t,'url':u,'category':'史籍' if k=='PERS_ZJ2' else '研究资料','language':'classical_chinese' if k=='PERS_ZJ2' else 'modern_chinese','collectionStatus':'indexed','notes':'人物参与关系核对线索，待进一步校勘。'}
for ids,src,names in [('E011 E012','PERS_LI_KAIFANG','李开芳'),('E029','PERS_XM','黄德美 黄位'),('E079 E089 E090','PERS_DPM_SENG','僧格林沁'),('E079','PERS_HOPE','何伯'),('E103','PERS_ZJ2','李世贤'),('E053','PERS_WEST2','秦日纲 吴如孝'),('E155 E162','CHRON','陈玉成'),('D003','PERS_DPM_SENG','僧格林沁')]:
 for id in ids.split():
  e=by[id]; ns=names.split();e['personNames']=list(dict.fromkeys(e['personNames']+ns));e.setdefault('personReferences',[]).append({'names':ns,'sourceId':src,'status':'pending_review'});e['sources']=list(dict.fromkeys(e['sources']+[src]))
# Only a few specific battle examples have source-supported roles; no inference from name occurrence.
roles={'E075':[('陈玉成','太平军参战统帅之一'),('李秀成','太平军参战统帅之一'),('李续宾','湘军参战将领')], 'E044':[('塔齐布','湘军陆师将领'),('罗泽南','湘军陆师将领'),('李续宾','随罗泽南参战'),('杨岳斌','湘军水师将领（原名杨载福）'),('彭玉麟','湘军水师将领')], 'E116':[('李秀成','回援天京的太平军将领'),('曾国荃','雨花台湘军统帅'),('洪秀全','下令回援天京')], 'E029':[('黄德美','闽南小刀会起义领导人'),('黄位','闽南小刀会起义领导人')], 'E079':[('僧格林沁','清军大沽防务督办'),('何伯','英方舰队指挥官')], 'E024':[('赖汉英','西征太平军将领'),('江忠源','南昌守城清方将领'),('张芾','参与守城的江西巡抚')]}
for id,rs in roles.items():by[id]['personRoles']={n:r for n,r in rs if n in by[id]['personNames']}
# Link original curated associations to general source lines if no specific relationship reference available; mark pending.
for e in x['events']:
 for n in e['personNames']:
  if not any(n in r['names'] for r in e.get('personReferences',[])):
   e.setdefault('personReferences',[]).append({'names':[n],'sourceId':e['sources'][0],'status':'pending_review'})
f.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');(p/'person-index.json').write_text(json.dumps({'notes':'人物事迹关联并非完整参与名单，空数组暂不显示；初编关联待校勘。','events':{e['id']:{'personNames':e['personNames'],'personReferences':e.get('personReferences',[]),'personRoles':e.get('personRoles',{})} for e in x['events']}},ensure_ascii=False,indent=2)+'\n');print(len(x['events']),len(x['sources']),len(x['passages']),sum(bool(e['personNames']) for e in x['events']),len({n for e in x['events'] for n in e['personNames']}))
