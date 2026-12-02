from pathlib import Path
import json, subprocess
P=Path(__file__).parent
x=json.loads((P/'events.json').read_text())
# Explicit editorial subject classification; no name substring matching.
groups={
'洪秀全':'E001 E002 E004 E062 E080 E129 E143', '冯云山':'E004 E007','杨秀清':'E004 E008 E059 CULT_007','萧朝贵':'E004 E008 E010','韦昌辉':'E004 E062','石达开':'E004 E045 E065 E081 E166 E122 E123 R2_024','文咸':'E020','林凤祥':'E021 E039 E047','李开芳':'E021 E040 E049','刘丽川':'E028','江忠源':'E032','曾国藩':'E034 E037 E168 E172','曾立昌':'E035','陈开':'E042 E052','李文茂':'E042','张乐行':'E051 E150 E064 E120','马赖':'E054','载淳':'E056 E098','杜文秀':'E058 E060','李秀成':'E150 E152 E158 E159 E141 E074 E075 E167 E144 E082 E170 E104 E133','林启荣':'E151 E070','陈玉成':'E152 E154 E156 E157 E163 E141 E074 E075 E142 E167 E144 E174 E176 E111 E112','杨辅清':'E153','叶名琛':'E069','和春':'E160','洪仁玕':'E077 E078 E143 E135 E137 CULT_024 CULT_025 CULT_027','李世贤':'E170 E173 E177 E178','华尔':'E086 E087 E115','咸丰帝':'E091 E098','奕訢':'E091 E101','赵浩然':'E096','僧格林沁':'E096','叶云来':'E099','慈安':'E101','慈禧':'E101','王有龄':'E104','李鸿章':'E107','曾国荃':'E110','苗沛霖':'E111','马如龙':'E145','戈登':'E119','左宗棠':'E126','洪天贵福':'E130 E135 E136','魏源':'CULT_003','李善兰':'CULT_004 CULT_010 CULT_013 CULT_014','伟烈亚力':'CULT_004 CULT_010 CULT_013 CULT_014','金和':'CULT_005 CULT_006','蒋春霖':'CULT_008 CULT_015','黄燮清':'CULT_011 CULT_019','郑珍':'CULT_020','任熊':'R2_002 R2_012 R2_013','姚燮':'R2_002','林天河':'R2_018','李泰国':'R2_023 R2_041','贝亚托':'R2_025 R2_026','容闳':'R2_027','徐寿':'R2_032','华蘅芳':'R2_032','戴潮春':'R2_035','丁曰健':'R2_040','赫德':'R2_041','丁韪良':'R2_048','张秀眉':'R2_050 R2_053','魏秀仁':'R2_051','姜应芳':'R2_053'}
byid={e['id']:e for e in x['events']}
for e in x['events']:e['personNames']=[]
for name,ids in groups.items():
 for id in ids.split():byid[id]['personNames'].append(name)
# Retain only subjects of a personal action, career, work or named personal experience.
x['threads'].update({
 'qing_court':{'name':'清廷 · 皇室与中枢','color':'#6b527c','description':'宫廷个人经历、皇位继承与中枢人事'},
 'qing_officials':{'name':'清廷 · 督抚与官员','color':'#4f6878','description':'官员任免、仕途、奏议及奖惩'},
 'qing_admin':{'name':'清廷 · 政务与民生','color':'#94794a','description':'行政、赋役、救济、司法及善后措施'} })
# Reuse existing sources, add only new sources where actually consulted.
for id,title,url,author,lang in [
 ('Q412','《清史稿》卷412 · 左宗棠','https://zh.wikisource.org/wiki/清史稿/卷412','赵尔巽等编纂','classical_chinese'),
 ('Q406','《清史稿》卷406 · 胡林翼等','https://zh.wikisource.org/wiki/清史稿/卷406','赵尔巽等编纂','classical_chinese'),
 ('QGS_CIXI','故宫博物院：慈禧太后','https://www.dpm.org.cn/court/figure/102753.html','故宫博物院','modern_chinese'),
 ('QGS_ARCH','故宫博物院：《懿贵妃遇喜档》','https://www.dpm.org.cn/ancient/archive/148518.html','故宫博物院','modern_chinese')]:
 if id not in x['sources']:x['sources'][id]={'id':id,'title':title,'url':url,'author':author,'category':'史籍' if lang=='classical_chinese' else '馆藏资料','language':lang,'edition':'电子转录本' if lang=='classical_chinese' else '馆藏介绍','collectionStatus':'indexed','rights':'公共领域史籍' if lang=='classical_chinese' else '仅保存出处与摘要','notes':'后出编纂，需互证' if lang=='classical_chinese' else '馆方资料；非整档转录'}
# ICU Chinese calendar supplies candidate Gregorian month windows; not asserted as exact historical conversion.
js="""const f=new Intl.DateTimeFormat('en-u-ca-chinese',{year:'numeric',month:'numeric',day:'numeric',timeZone:'Asia/Shanghai'});let o={};for(let d=new Date('1851-01-01T12:00:00Z');d<=new Date('1865-03-01T12:00:00Z');d.setUTCDate(d.getUTCDate()+1)){let p=Object.fromEntries(f.formatToParts(d).map(x=>[x.type,x.value]));let k=p.relatedYear+'-'+p.month;let m=d.toISOString().slice(0,7);(o[k]??=[]).push(m)};console.log(JSON.stringify(Object.fromEntries(Object.entries(o).map(([k,v])=>[k,[v[0],v.at(-1)]]))))"""
windows=json.loads(subprocess.check_output(['node','-e',js]))
cn='正 二 三 四 五 六 七 八 九 十 十一 十二'.split()
def point(s):return {'year':int(s[:4]),'month':int(s[5:]),'precision':'month'}
def time(y,m=None):
 if m is None:return {'type':'instant','calendar':'gregorian','certainty':'certain','start':{'year':y,'precision':'year'},'end':None,'originalText':str(y)+'年','conversionBasis':''}
 a,b=windows[f'{y}-{m}']; era=('咸丰'+('元' if y==1851 else str(y-1850))) if y<1862 else ('同治'+('元' if y==1862 else str(y-1861)))
 return {'type':'uncertainRange' if a!=b else 'instant','calendar':'reign','certainty':'approximate','start':point(a),'end':point(b) if a!=b else None,'originalText':era+'年'+cn[m-1]+'月','conversionBasis':'ICU Chinese 历法估算对应公历月份范围；未以清代历谱逐日复核，不作精确日期。'}
# title, year, lunar month or None, thread, place, named subjects, source, excerpt, modern translation, context, result.
rows=[
('清廷减免旧欠钱粮及受灾地区赋税',1851,None,'qing_admin','beijing',[],'Q','是歲，普免道光三十年以前民欠錢糧。','这一年，普遍免除道光三十年以前拖欠的钱粮。','新帝即位后面对历年积欠和地方灾情。','本纪还记录多地灾赋、盐课减免；实际落实程度待查。'),
('军机章京考试规则厘定',1851,8,'qing_admin','beijing',[],'Q','定考試軍機章京例。','制定军机章京的考试规则。','军机处需要选拔承办文书的人员。','形成有关选任的规则；具体条款需查实录。'),
('朝廷商议河运与海运并行漕粮',1851,9,'qing_admin','beijing',[],'Q','詔議河海並運漕米章程。','下令商议河运与海运并行运送漕米的章程。','漕粮关系京师供给，河道运输面临困难。','为运输方式调整提出制度议题，并不等于当月已全面实施。'),
('慈禧入宫获封兰贵人',1852,None,'qing_court','beijing',['慈禧'],'QGS_CIXI','','1852年，叶赫那拉氏入宫，初获兰贵人封号。','清宫按制度选纳秀女。','这是她宫廷经历的起点；本条不把后来掌权倒推到此时。'),
('道光帝安葬慕陵',1852,3,'qing_court','beijing',[],'Q','大葬宣宗成皇帝於慕陵。','将道光帝安葬于慕陵。','道光帝去世后，朝廷筹备陵寝礼仪。','清廷完成正式安葬仪式。地图标注京师为朝廷关联地，非陵寝坐标。'),
('左宗棠出任湖南巡抚幕僚',1852,None,'qing_officials','changsha',['左宗棠','张亮基'],'Q412','咸豐初，廣西盜起，張亮基巡撫湖南，禮闢不就。林翼敦勸之，乃出。','咸丰初年广西发生起事，张亮基任湖南巡抚，礼聘左宗棠未果；胡林翼劝说后，左宗棠出山。','太平军进入湖南，湖南地方官府急需军政人才。','左宗棠由地方士人进入督抚幕府，参与长沙防务。'),
('恭亲王奕訢进入军机处',1853,10,'qing_court','beijing',['奕訢'],'Q','命恭親王奕訢在軍機處行走。','命恭亲王奕訢在军机处办事。','北方战局紧张，朝廷调整中枢人员。','奕訢开始在军机处参与政务。'),
('清廷减免多省灾赋',1853,None,'qing_admin','beijing',[],'Q','是歲，免奉天、直隸、山東、山西、浙江、湖北、湖南、廣西、雲南、甘肅等省三百四十四廳州縣衛災賦。','该年免除所列多省三百四十四厅、州、县、卫的灾害赋税。','战事与地方灾害影响征收。','减免为朝廷宣布的措施，地方具体执行仍需调查。'),
('慈禧晋封懿嫔',1854,None,'qing_court','beijing',['慈禧'],'QGS_ARCH','','1854年，兰贵人晋封懿嫔。','她此前以兰贵人身份入宫。','宫中名位提高；档案保留了其后怀孕与产育记录。'),
('内库拨银支援胜保军营',1854,1,'qing_admin','beijing',[],'Q','撥內庫銀三十萬兩解赴勝保軍營。','从内库拨出三十万两银送往胜保军营。','战争导致军饷支出增加。','皇室内库被用于军需；具体解运和核销待查。'),
('朝廷拒绝曾国藩所请的捐银入祀',1854,2,'qing_officials','beijing',['曾国藩'],'Q','鄉賢鉅典，非可以捐納得之。','入祀乡贤是重大礼典，不能通过捐钱取得。','曾国藩为杨健之孙捐银后请求杨健入祀乡贤祠。','咸丰帝拒绝，并交有关部门议处曾国藩，反映筹款与名器之间的冲突。'),
('清廷命整顿团练流弊',1855,5,'qing_admin','beijing',[],'Q','各督撫其尚加意整頓，勿令日久釀患。','各督抚应认真整顿，不要使问题积累成祸患。','河南等地发生抗粮、抗官问题。','朝廷要求督抚约束团练；并未因此停止所有团练。'),
('康慈皇太后去世',1855,7,'qing_court','beijing',['康慈皇太后'],'Q','尊皇貴太妃為康慈皇太后。','尊皇贵太妃为康慈皇太后。','奕訢的生母此前为皇贵太妃。','本纪同月记皇太后去世；宫廷随之安排丧礼。'),
('奕訢退出军机处',1855,7,'qing_court','beijing',['奕訢'],'Q','恭親王奕訢罷直軍機，回上書房讀書。','恭亲王奕訢不再在军机处值班，回上书房读书。','康慈皇太后去世后，宫廷人事发生变化。','奕訢暂时离开军机处，后来在对外交涉中再度承担重任。'),
('内帑续赈直隶山东灾民',1855,9,'qing_admin','beijing',[],'Q','發內帑十萬兩續賑直隸、山東災民。','从内帑拨十万两银继续救济直隶、山东灾民。','直隶、山东受灾，地方救济需要财力。','朝廷续拨赈款；不能仅凭拨款记录推定灾民均实际领到救济。'),
('合肥获免三年额赋',1855,10,'qing_admin','luzhou',[],'Q','免合肥三年額賦。','免除合肥三年的规定赋税。','庐州刚被清军收复，地方受战事影响。','以减赋作为战后安排，具体征收结果待查。'),
('慈禧由懿嫔晋封懿妃',1856,None,'qing_court','beijing',['慈禧'],'QGS_ARCH','','生育皇子载淳后，懿嫔很快晋封懿妃。','1856年她生下咸丰帝的皇长子载淳。','宫廷名位进一步提高，后续又晋封贵妃。'),
('京师米价上涨并开设饭厂',1856,9,'qing_admin','beijing',[],'Q','京師米貴，開五城飯廠，並撥倉穀制錢賑固安六州縣飢民。','京师米价上涨，在五城开设饭厂，同时拨出仓粮和制钱救济固安等六州县饥民。','粮价上涨使贫困居民生活困难。','施粥供饭与粮钱救济同时展开，具体覆盖人数未载。'),
('慈禧晋封懿贵妃',1857,None,'qing_court','beijing',['慈禧'],'QGS_CIXI','','1857年，懿妃又晋封懿贵妃。','她已生育皇长子并获晋封懿妃。','成为宫廷中名位较高的妃嫔。'),
('曾国藩父丧获准回乡治丧',1857,3,'qing_officials','changsha',['曾国藩'],'Q','曾國籓丁父憂，給假治喪。','曾国藩遭逢父丧，获假办理丧事。','他此前承担湘军军务。','军务临时交接，个人仕途出现阶段性变化；长沙为湖南关联定位，不是祖居精确点。'),
('胡林翼建议改定漕粮征收章程',1857,10,'qing_admin','wuchang',[],'Q','胡林翼奏漕糧積弊，請改章徵收，以濟軍需，從之。','胡林翼上奏漕粮积弊，请求改变征收章程以补军需，朝廷同意。','湖北军费与漕粮征收紧密相关。','获准调整章程；本条关注制度，不因奏折署名纳入人物志。'),
('八大臣获命赞襄政务',1861,7,'qing_court','chengde',['载垣','端华','景寿','肃顺','穆荫','匡源','杜翰','焦佑瀛'],'Q2','命載垣、端華、景壽、肅順、穆廕、匡源、杜翰、焦佑瀛贊襄政務。','命载垣等八大臣协助处理政务。','咸丰帝病重，继承人为年幼的载淳。','形成赞襄政务的安排，随后在辛酉政变中被撤销。'),
('载淳就学由李鸿藻授读',1861,None,'qing_court','beijing',['载淳','李鸿藻'],'Q2','十一年，就學，編修李鴻藻授讀。','咸丰十一年，载淳开始学习，由编修李鸿藻教读。','皇长子年幼，需要接受宫廷教育。','李鸿藻成为其师傅之一；具体学习地点以京师关联定位。'),
('董元醇奏请皇太后权理朝政',1861,8,'qing_officials','chengde',['董元醇'],'Q2','御史董元醇請皇太后權理朝政，簡親王一二人輔弼。','御史董元醇请求皇太后暂时处理朝政，选择一两位亲王辅佐。','咸丰帝去世后，八大臣辅政安排受到质疑。','载垣等拟旨驳回，反映垂帘听政问题上的分歧。'),
('胡林翼因病去世',1861,None,'qing_officials','wuchang',['胡林翼'],'Q406','林翼久病，聞文宗崩於熱河行在，大慟嘔血，八月，卒。','胡林翼久病，得知咸丰帝去世后悲痛呕血，八月去世。','他长期参与湖北军政，身体状况恶化。','湖北军政出现人事更替；具体公历日期另待核对。'),
('奕訢任议政王',1861,10,'qing_court','beijing',['奕訢'],'Q2','命恭親王奕訢為議政王，在軍機處行走。','命恭亲王奕訢为议政王，在军机处办事。','辛酉政变后朝廷重组中枢。','奕訢获新的政治职务，参与朝廷决策。'),
('两宫要求内务府节俭',1861,10,'qing_admin','beijing',[],'Q2','懿旨以物力維艱，誡內務府，宮闈器用，力行節儉。','太后谕旨指出物力艰难，要求内务府对宫中器用厉行节俭。','战争与财政压力影响宫廷开支。','朝廷提出节俭要求，具体削减项目尚需查档。'),
('曾国藩获统辖苏皖赣浙军务',1861,10,'qing_officials','anqing',['曾国藩'],'Q2','命曾國籓統轄蘇、皖、贛、浙軍務，節制巡撫、提督以下各官。','命曾国藩统辖江苏、安徽、江西、浙江军务，节制巡抚、提督以下官员。','安庆战事改变长江中游形势，清廷需要协调多省。','曾国藩获跨省军事职权；地图以其军政驻地作关联定位。'),
('清廷命难民归来免罪',1862,6,'qing_admin','beijing',[],'Q2','詔難民陷賊來歸者，概予免罪。','下令对曾陷于敌方控制区而归来的难民一律免罪。','持续战事造成居民流离与控制权反复。','规定难民归返的处置原则；并不证明地方执行一致。'),
('清廷重议何桂清案并下令处斩',1862,6,'qing_officials','beijing',['何桂清'],'Q2','命六部、九卿再議何桂清罪。','命六部及九卿重新议定何桂清的罪责。','此前江南战局失利，前两江总督何桂清被追究。','同月本纪记下令处斩；本条是判决，不是实际行刑时间。'),
('安庆定为省治并议设长江水师提督',1862,5,'qing_admin','anqing',[],'Q2','允曾國籓議，仍以安慶為省治，設長江水師提督，駐蕪湖。','同意曾国藩建议，仍以安庆为省治，并设驻芜湖的长江水师提督。','安庆已被清方控制，需要重新安排省级政务和江防。','朝廷批准有关省治与水师的安排；本条记录批准，不等于所有机构立即到位。'),
('朝廷议减苏浙部分漕粮',1863,6,'qing_admin','beijing',[],'Q2','詔曾國籓、左宗棠等議減江蘇常、鎮，浙江杭、嘉、湖屬漕糧。','命曾国藩、左宗棠等商议减少江苏常州、镇江及浙江杭州、嘉兴、湖州所属漕粮。','江南与浙江长期战乱，地方赋役承受压力。','启动减漕讨论，不能将议减等同于最终减额。'),
('李鸿章暂兼南洋通商大臣',1863,7,'qing_officials','shanghai',['李鸿章'],'Q2','命李鴻章暫兼南洋通商大臣。','命李鸿章暂时兼任南洋通商大臣。','上海及长江口岸的通商事务不断扩大。','李鸿章的职务增加了通商职责。'),
('沈桂芬实授山西巡抚',1864,7,'qing_officials','taiyuan',['沈桂芬'],'Q2','實授沈桂芬山西巡撫。','正式任命沈桂芬为山西巡抚。','同治初年朝廷调整各省督抚。','他正式取得山西巡抚职务。'),
('清廷命抚恤江南民众',1864,7,'qing_admin','beijing',[],'Q2','江南新復，民生彫敝，有司招徠撫恤之。','江南刚被收复，民生凋敝，地方官应招徕并抚恤居民。','天京陷落后，江南许多地区仍面临战后恢复问题。','提出招徕与抚恤方针；具体地方善后尚需更多材料。'),
('裁撤江北厘金并恢复两淮盐务',1864,7,'qing_admin','beijing',[],'Q2','裁江北釐金。復兩淮鹺務。','裁撤江北厘金，恢复两淮盐务。','江南战局改变，战时税收和盐务需调整。','清廷宣布财政善后措施；不意味着全国厘金被废。'),
('曾国藩与曾国荃获封爵',1864,6,'qing_officials','nanjing',['曾国藩','曾国荃'],'Q2','晉封曾國籓一等候；曾國荃一等伯，加太子少保銜。','晋封曾国藩一等侯、曾国荃一等伯，并加曾国荃太子少保衔。','清军攻克天京后，朝廷论功。','兄弟二人获封爵；本纪转录“候”为原文用字。地图为江宁关联定位。'),
]
# append with known excerpt, no modern copyrighted text copied
seq=max(e['sequence'] for e in x['events'])
for i,(title,y,m,th,p,names,s,orig,translation,before,after) in enumerate(rows,1):
 id=f'QG_{i:03d}';cs=[];t=time(y,m);notes='地点为政务发生地或人物关联驻地；日期原文见出处。'
 if i==2: # leap eighth month per source
  a,b=windows['1851-8bis'];t.update(type='uncertainRange',start=point(a),end=point(b),originalText='咸丰元年闰八月')
 if orig:
  pid=s+'-'+id; x['passages'][pid]={'id':pid,'sourceId':s,'locator':t['originalText']+'；检索句：'+orig[:14],'originalText':orig,'modernChinese':translation,'verification':'text_checked','notes':'据公开电子本节选；只支持所引事实，不独立证明前因后果或公历换算。','kind':'excerpt'}; x['sources'][s]['collectionStatus']='excerpt';cs=[{'sourceId':s,'passageId':pid,'supports':['event'],'claim':translation,'verification':'partial'}]
 e={'id':id,'sequence':seq+i,'threadId':th,'placeId':p,'title':title,'before':before,'event':translation,'after':after,'sources':[s],'time':t,'verification':'清廷补编：出处已查；前因后果及日期仍需互证','notes':notes,'citations':cs,'researchStatus':'partial' if cs else 'pending','personNames':names,'relatedEventIds':[]}
 # some excerpts only cover part of event, add relevant source fact separately
 if '康慈皇太后去世'==title:e['event']+=' 本纪同月另记皇太后去世。'
 if '清廷重议何桂清' in title:e['event']+=' 同月又有处斩谕旨。'
 x['events'].append(e)
assert len(set(e['id'] for e in x['events']))==len(x['events'])
(P/'events.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
(P/'qing-supplement.json').write_text(json.dumps({'events':[e for e in x['events'] if e['id'].startswith('QG_')],'sources':{k:v for k,v in x['sources'].items() if k in {r[6] for r in rows}},'passages':{k:v for k,v in x['passages'].items() if '-QG_' in k},'threads':{k:v for k,v in x['threads'].items() if k.startswith('qing_')},'places':{k:v for k,v in x['places'].items() if k in {r[4] for r in rows}}},ensure_ascii=False,indent=2)+'\n')
(P/'research_queue.json').write_text(json.dumps([{'id':e['id'],'title':e['title'],'researchStatus':e['researchStatus'],'sources':e['sources']} for e in x['events'] if e['researchStatus']!='verified'],ensure_ascii=False,indent=2)+'\n')
print(len(rows),len(x['events']),len(x['sources']),len(x['passages']),sum(bool(e['personNames']) for e in x['events']),len({p for e in x['events'] for p in e['personNames']}))
