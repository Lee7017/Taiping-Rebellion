"""V3.4 initial editorial mainline classification; no change to original event narratives."""
import json,re
from pathlib import Path
p=Path(__file__).resolve().parent
D=json.loads((p/'events.json').read_text());
if D.get('mainlineSchemaVersion')==1: raise SystemExit('主线已存在；不覆盖人工审核。请使用未升级的 V3.3 数据运行。')
E=D['events']; ids={e['id']:e for e in E}
main='太平天国'
core={'rise':'起事、建制及进军经过','north':'北伐及其结局','west':'西征及长江中游争夺','court':'天京政局、制度及保卫战','east':'苏浙沪战局与中外军事介入','stone':'翼王部离京后转战及结局','diplomacy':'太平天国直接对外交涉'}
direct={}
context={}
pending={}
def assign(dst,keys,reason):
 for k in keys.split():
  assert k in ids,k
  dst[k]=reason
assign(direct,'E017 E034 E068','清方针对太平天国的军事组织或战事')
assign(direct,'E150 E154 E158 E064 E142','捻军与太平军的联络或联合作战')
assign(direct,'E031 E100','清方筹措镇压太平天国的军饷或军械')
assign(direct,'E138 CULT_002 CULT_007 CULT_024 CULT_026 R2_049','太平天国政权制度、政令或官书出版')
assign(direct,'CULT_025 CULT_027 R2_024','太平天国将领在政权末期或军旅期间留下的诗文')
assign(direct,'R2_027','容闳直接向太平天国提出改革建议')
assign(direct,'R2_037 R2_042','淮军随战局发展设立或迁移的军械机构')
assign(direct,'QG_006 QG_010 QG_020 QG_021 QG_025 QG_028 QG_030 QG_031 QG_037','清方军政人物、军费、任免、奖惩或江防调整与太平天国战局相连')
assign(context,'E051 E096 E120','捻军组织、独立战事或领导层变化，是其与太平军合作的相关背景；不等同于共同参战')
assign(context,'E029 E028 E042 E046 E052 D002','同期会党反清斗争与东南、广西战局牵动；不等同于太平天国所属部队')
assign(context,'E061 D003 E093','第二次鸦片战争起止及议和影响清廷内外军政重点；并非太平天国直接参战')
assign(context,'E098 E101 QG_022 QG_024 QG_026','清廷继承和权力重组，构成战时清方决策背景')
assign(context,'CULT_005 CULT_006 CULT_008 CULT_015','文学作品记录太平天国相关战乱与民众处境')
assign(context,'CULT_016 CULT_019 R2_028 R2_046','太平天国相关战乱对文化、公共卫生与战后恢复的影响')
assign(context,'R2_005 R2_006 R2_007 QG_011 QG_027','清方战时筹饷、财政压力和宫廷节支的相关背景')
assign(context,'QG_012 QG_016 QG_029 QG_032 QG_035 QG_036','战时地方治理、赋役与战后善后')
assign(context,'R2_009 R2_010 R2_011 R2_023','上海小刀会及战时口岸治理的相关变化，非太平天国直接活动')
assign(context,'R2_019 R2_032','清方军政出版或安庆军械所相关技术发展')
assign(pending,'E054 E066 E067 E069 E071 E072 E073 E076 E079 E089 E090 E091 E092 E094 E095 E102 E113 E134 R2_029 R2_030 R2_031 R2_033 R2_034 R2_036 R2_039 QG_007 QG_033','与战时清廷外交、通商或政治环境有关，尚待核实具体主线联系')
assign(pending,'E058 E060 E114 E145 E131 E146 R2_035 R2_040 R2_050 R2_053 CULT_009 CULT_018 CULT_020 R2_017 QG_001 QG_003 QG_008 QG_015 QG_018','其他地方动荡或社会治理可能牵动战局，暂缺具体关联依据')
assign(context,'R2_041','李泰国购置舰队及指挥权争议与清方借外力镇压太平军相关')
# Tags denote forces relevant to the event narrative, not a verified participant roster.
labels={'太平天国':r'太平军|太平天国|天京|洪秀全|幼天王|翼王部|洪仁玕|太平國','清政府':r'清廷|清政府|清军|清方|朝廷|咸丰帝|督抚|清朝','湘军':r'湘军|曾国藩|曾国荃','淮军':r'淮军','捻军':r'捻军|捻党','常胜军 / 洋枪队':r'常胜军|洋枪队|洋鎗队','小刀会':r'小刀会','广东红兵 / 大成国':r'红兵|大成国','英法等外国势力':r'英法|英国|法国|外籍|外国|英方|法方|英美','地方团练':r'团练'}
for e in E:
 k=e['id']; t=e['threadId']; text=' '.join(e[x] for x in ['title','before','event','after']); factions=[n for n,pat in labels.items() if re.search(pat,text)]
 if t in core: rel,reason='direct',core[t]
 elif k in direct: rel,reason='direct',direct[k]
 elif k in context: rel,reason='context',context[k]
 elif k in pending: rel,reason='pending',pending[k]
 else: rel,reason='none','现有正文未提供与太平天国主线的具体联系；暂留全景纪事。'
 if t in core and '太平天国' not in factions:factions.insert(0,'太平天国')
 if t=='nian' and '捻军' not in factions:factions.append('捻军')
 e['mainline']={'relation':rel,'reason':reason,'factions':factions,'review':'initial'}
# Supplement only genuinely missing narrative nodes. Reuse source IDs by URL.
def source(key,title,url):
 for k,s in D['sources'].items():
  if s['url']==url:return k
 D['sources'][key]={'id':key,'title':title,'url':url,'author':'','category':'研究资料 / 馆藏机构资料','language':'modern_chinese','edition':'网络版','collectionStatus':'indexed','rights':'仅保存书目与链接；不复制现代研究原文。','notes':'主线补编检索依据，待进一步查原始史料。'};return key
nm=source('MLS_001','中国国家博物馆：肃顺与曾国藩集团关系述论','https://www.chnmuseum.cn/yj/xscg/xslw/201812/t20181224_36280.shtml')
gd=source('MLS_002','文史广东：湘军与淮军','https://www.gdwsw.gov.cn/shsy/content/post_21995.html')
ni=source('MLS_003','故宫博物院：捻军起义','https://www.dpm.org.cn/lemmas/241754.html')
sd=source('MLS_004','山东地情档案：镇压捻军','https://shandong-chorography.org/database/a/section/12/article/233/')
zw=source('MLS_005','《中国通史》：太平军北伐和西征','https://szzy.7lue.cn/read/2d5ee2a71bbbbca268b6559e2fa7c888/c71432e3f1910a8c3bc2deeb6b7c69de.md')
hz=source('MLS_006','《中国近代战争史（1）》：太平军余部的继续奋战与最后失败','https://szzy.7lue.cn/read/a182ac0da58b44a762c75af3a10d7f91/72a86e6c80eca14ad621906573e5c74c.md')
hz2=source('MLS_007','《近代史资料》总90号：湖州相关史料','https://www.sklib.cn/booklib/bookPreview?ID=4087602&SiteID=122&fromSubID=303')
fl=source('MLS_008','《中国通史》：对外妥协与御侮的双重心态','https://szzy.7lue.cn/read/29da71229b2ec3c409269745e15bcb8e/87ef662af9a8d10b21caef6c46883307.md')
seq=max(e['sequence'] for e in E)
def add(n,title,y,m,d,thread,place,before,event,after,src,people,factions,reason,related,notes=''):
 global seq
 seq+=1;pt={'year':y,'precision':'day' if d else 'month' if m else 'year'}
 if m:pt['month']=m
 if d:pt['day']=d
 date=str(y)+(f'-{m:02}' if m else '')+(f'-{d:02}' if d else '')
 e={'id':f'ML_{n:03}','sequence':seq,'title':title,'threadId':thread,'placeId':place,'before':before,'event':event,'after':after,'sources':src,'time':{'type':'instant','calendar':'gregorian','certainty':'certain','start':pt,'end':None,'originalText':date,'conversionBasis':''},'verification':'主线补编：研究资料初核，待原始史料复核','researchStatus':'pending','citations':[],'notes':notes,'personNames':people,'relatedEventIds':related,'mainline':{'relation':'direct','reason':reason,'factions':factions,'review':'initial'}}
 assert e['id'] not in ids and place in D['places']; E.append(e)
add(1,'曾国藩奉命帮办湖南团练',1853,1,21,'qing','changsha','清廷正规军难以遏制太平军进展，急需地方武装。','曾国藩接到协助湖南巡抚办理团练的谕旨。','他逐步组织地方兵力，后来形成湘军。',[nm],['曾国藩'],['清政府','湘军','地方团练','太平天国'],'清方动员对抗太平军的起点之一',['E013','E034'],'地图为湖南军政关联地，并非接旨精确地点。')
add(2,'曾国藩发布《讨粤匪檄》',1854,2,None,'qing','changsha','湘军逐渐成形，曾国藩需要动员地方士绅和军民。','曾国藩在出师之际发布檄文，以维护传统礼教为号召反对太平天国。','檄文成为湘军动员及政治宣传的重要文本。',[gd],['曾国藩'],['湘军','清政府','太平天国'],'清方针对太平天国的政治动员',['E034','E037'],'按月记录；长沙为湘军关联地，具体发布地点待互证。')
add(3,'张乐行等响应太平军北伐',1853,5,None,'nian','yongcheng','太平军北伐进入安徽、河南，淮北地方捻党原已存在。','张乐行等组织力量响应北伐，参与反清斗争。','捻军与太平天国的联系由此有了进一步发展的条件。',[ni,sd],['张乐行'],['捻军','太平天国','清政府'],'捻军与太平军北伐的响应关系',['E021','E051','E150'],'永城为张乐行活动区域参考定位；不是具体会师地点。')
add(4,'吴如孝与秦日纲解镇江之围',1856,3,None,'east','zhenjiang','镇江受到清军围困，天京需要维持长江下游通道。','镇江守将吴如孝与秦日纲所部协同，击退围城清军。','镇江围困暂解，推动天京外围反攻。',[zw],['吴如孝','秦日纲'],['太平天国','清政府'],'太平天国下游防御与天京解围',['E053','E055'],'据《中国通史》所列公历3月；其他著作月份有异，待历谱复核。')
add(5,'清廷购置的阿思本舰队发生指挥权争议',1863,None,None,'foreign','beijing','清廷试图引入外国舰船应对太平军，但购船安排涉及外国人员指挥权。','舰队抵达后，李泰国与阿思本方面提出的指挥安排受到清方大员反对，曾国藩、李鸿章要求解散。','购舰计划未能按原来设想为清军提供战力，海关人事与外交问题随之变化。',[fl],['李泰国','阿思本','曾国藩','李鸿章'],['清政府','英法等外国势力','太平天国'],'清方试图借外力镇压太平军的军政外交事件',['R2_041'],'年度记录；京师为交涉关联地。')
add(6,'天京余部转入湖州',1864,8,None,'court','huzhou','天京陷落后，幼天王和洪仁玕需要寻找尚存的据点。','洪仁玕等抵达湖州，与黄文金所部会合，清军持续进攻。','湖州成为天京陷落后太平天国余部暂时维持组织的据点。',[hz,hz2],['洪天贵福','洪仁玕','黄文金'],['太平天国','湘军','淮军','清政府'],'天京陷落后的政权余部活动',['E132','E135'],'按8月记录会合阶段，不将不同人员到达日混为同一日。')
add(7,'太平军撤离湖州',1864,8,28,'court','huzhou','湖州守军遭到清军围攻，城中防御日益困难。','太平军于8月28日撤出湖州。','浙江重要据点失去，余部继续转战，幼天王等最终在江西被俘。',[hz2,hz],['黄文金','洪天贵福','洪仁玕','左宗棠','李鸿章'],['太平天国','湘军','淮军','清政府'],'天京陷落后余部的重大转折',['ML_006','E135'])
D['mainlineSchemaVersion']=1
(p/'events.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
from collections import Counter
print('total',len(E),Counter(e['mainline']['relation'] for e in E))
