from pathlib import Path
import json, math, collections, re
p=Path(__file__).parent
threads={
'rise': ['金田至定都','#b04832','从广西起事到长江中下游建立政权'],
'north':['北伐孤军','#8154a3','北进、援军失败与孤军覆灭'],
'west':['西征与长江争夺','#316e9a','湘军、太平军争夺中游与安庆'],
'court':['天京政局与保卫','#a16a28','建都、内讧、重组与都城覆灭'],
'east':['苏浙沪战局','#1e8279','东进、列强介入和江南反攻'],
'qing':['清廷与地方军','#555d75','清方组织、继承与权力转移'],
'foreign':['列强与条约','#a13569','第二次鸦片战争、边界和条约'],
'nian':['捻军','#677a35','淮北联合与跨省作战'],
'local':['会党与地方起义','#ba6b3a','小刀会、广东红兵与大成国'],
'southwest':['西南西北动荡','#527b51','云南与西北的地方起事（非同一组织）'],
'stone':['翼王转战','#7a6152','石达开离京后的独立征战'],
'reform':['制度与社会','#297f9c','财政、教育、经济、河患和制度'],
'diplomacy':['天京对外交涉','#a13569','列强与太平天国交涉']}
sources={
'CHRON':['英王府·天国风云编年（网络年表，需进一步核对）','https://www.heroicprince.com/grandhall/taiping'],
'EARLY':['《中国近代史》·金田起义与定都天京','https://szzy.7lue.cn/read/959eeaa96f97f3229a0a3141011f7c30/d7c3a2bf991fc7c2ca835eb6bd96bf25.md'],
'Q':['《清史稿》卷二十·文宗本纪','https://zh.wikisource.org/wiki/清史稿/卷20'],
'Q2':['《清史稿》卷二十一·穆宗本纪一','https://zh.wikisource.org/wiki/清史稿/卷21'],
'T':['太平天国历史年表（检索线索）','https://zh.wikipedia.org/wiki/太平天國歷史年表'],
'N':['《中国通史》近代前编·太平军北伐和西征','https://szzy.7lue.cn/read/2d5ee2a71bbbbca268b6559e2fa7c888/c71432e3f1910a8c3bc2deeb6b7c69de.md'],
'H':['《中国近代史》与《清史稿》相关章节（进一步核对线索）','https://zh.wikisource.org/wiki/清史稿'],
'H2':['《中国通史》近代前编·镇压太平天国','https://szzy.7lue.cn/read/29da71229b2ec3c409269745e15bcb8e/867d1765b943d73544c1c3b786c2c333.md'],
'H3':['《中国近代史（四版）》·分裂后的形势和《资政新篇》的提出','https://szzy.7lue.cn/read/e361f4f92830aef9396068a7eef3d4b0/6aa652392d20ec1b337acf67723aa2cc.md'],
'O':['故宫博物院·第二次鸦片战争','https://www.dpm.org.cn/lemmas/241730.html'],
'DPM':['故宫博物院·咸丰皇帝','https://www.dpm.org.cn/court/lineage/226247.html'],
'DPM2':['故宫博物院·同治皇帝','https://www.dpm.org.cn/court/lineage/226248.html'],
'NI':['故宫博物院·捻军起义','https://www.dpm.org.cn/lemmas/241754.html'],
'YN':['云南省民族宗教事务委员会·杜文秀','https://mzzj.yn.gov.cn/html/2002/yunnanlishiminzurenwu_0101/8346.html'],
'SD':['山东地方志·北伐军高唐、冯官屯之战','https://shandong-chorography.org/database/a/section/17/article/382/'],
'SD2':['山东地情档案·镇压捻军','https://shandong-chorography.org/database/a/section/12/article/233/'],
'LAND':['罗尔纲《太平天国史》卷二十三·天朝田亩制度','https://szzy.7lue.cn/read/4d8f66d4e6706a0bad046a9998df08be/851fa80957f6489b87dbe35f20c3ec6c.md'],
'SELF':['《李秀成自述》及编者注','https://szzy.7lue.cn/read/11337db11c81ad3d4b0afd057a020652/4705ee7f68f64d865d8e94f9990ab059.md'],
'RED':['《中国近代史》·各地民众的反清斗争','https://szzy.7lue.cn/read/959eeaa96f97f3229a0a3141011f7c30/0f3e23b139a31cf5f07a5e2514c7c189.md'],
'RIVER':['铜瓦厢决口资料（检索线索）','https://bkso.baidu.com/item/铜瓦厢/8146479']}
cal=json.loads((p/'calibration.json').read_text()); places={}
for line in (p/'places.tsv').read_text().splitlines():
 k,n,lon,lat,now=line.split('|'); lon=float(lon);lat=float(lat)
 places[k]={'id':k,'name':n,'lon':lon,'lat':lat,'modern':now,'precision':'近似县治/区域' if '近似' in now or '一带' in now else '今址附近（非精确遗址）'}
places['nanjing']['aliases']=[{'from':'1853-03','until':'1864-07','name':'天京（江宁府）'}]
places['xunzhou']['aliases']=[{'from':'1855-09','until':'1861-08','name':'秀京（浔州府）'}]
# 1848 map is not a modern projection: only manually selected rough regional positions; normalized to preview.
places['aigun']['reference1848']=[.795,.26];places['kuldja']['reference1848']=[.231,.408];places['kucha']['reference1848']=[.265,.477];places['urumqi']['reference1848']=[.337,.431]
events=[]
for i,line in enumerate((p/'events.tsv').read_text().splitlines(),1):
 date,thread,place,title,before,what,after,src=line.split('|'); assert thread in threads and place in places
 ids=src.split(','); assert all(s in sources for s in ids)
 if '红兵' in title or '大成国' in title: ids.append('RED')
 if '铜瓦厢' in title: ids.append('RIVER')
 events.append({'id':f'E{i:03}','date':date,'sequence':i,'datePrecision':{4:'year',7:'month',10:'day'}[len(date)],'threadId':thread,'placeId':place,'title':title,'before':before,'event':what,'after':after,'sources':list(dict.fromkeys(ids)),'verification':'初编：日期与定位待逐条校勘','notes':'仅知年份，不指定月份。' if len(date)==4 else ''})
events.sort(key=lambda e:(e['date'][:7] if len(e['date'])>4 else e['date']+'-99',e['sequence']))
data={'schemaVersion':1,'period':{'start':'1851-01','end':'1864-11'},'threads':{k:{'name':v[0],'color':v[1],'description':v[2]} for k,v in threads.items()},'places':places,'sources':{k:{'title':v[0],'url':v[1]} for k,v in sources.items()},'calibration':cal,'events':events}
from upgrade_data import upgrade
data=upgrade(data,True)
(p/'events.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
(p/'data.js').write_text('window.ATLAS_DATA = '+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+';\n')
print(len(data['events']),len(places))
