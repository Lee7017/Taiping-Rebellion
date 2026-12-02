"""Add the researched 1851–1864 cultural supplement to a V3 database. Run once; IDs are stable."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
f=root/'events.json'; d=json.loads(f.read_text())
if any(e['id'].startswith('CULT_') for e in d['events']): raise SystemExit('文化补编已存在，避免重复录入。')
S=d['sources']; P=d['passages']; E=d['events']; places=d['places']
old_count=len(E)
for k,n,c,desc in [('culture_poetry','文化 · 诗词与文学','#8b527f','诗词创作、纪事文学及文学观念；同类不等于直接因果'),('culture_opera','文化 · 戏曲与演出','#a37518','戏班、戏园、剧本刊刻与演出环境'),('culture_print','文化 · 出版与译介','#427b9f','书籍刊印、知识传播及报刊')]:
 d['threads'][k]={'name':n,'color':c,'description':desc}
def place(k,n,lon,lat,modern,precision):
 places[k]=dict(id=k,name=n,lon=lon,lat=lat,modern=modern,precision=precision)
place('gaoyou','高邮州',119.45,32.79,'今江苏高邮市','州城附近；非刻书作坊原址')
place('taizhou','泰州',119.92,32.49,'今江苏泰州市海陵区','苏北活动地的区域定位，不等于准确写作处')
place('qintong','泰州溱潼一带',120.08,32.63,'今江苏泰州市姜堰区溱潼镇','词序所述海陵湖荡区域；不确定具体写作地点')
place('zunyi','遵义府',106.93,27.70,'今贵州遵义市','作者活动及作品所涉地区；非准确写作处')
place('haiyan','海盐县',120.95,30.52,'今浙江海盐县','县城附近；非倚晴楼原址')
place('suian','遂安县',118.77,29.48,'今浙江淳安县原遂安老县城一带（旧城已没入千岛湖）','旧县城概略位置')
def source(k,title,url,author='',cat='研究与馆藏资料',original=False,edition='',notes=''):
 S[k]=dict(id=k,title=title,url=url,author=author,category=cat,language='classical_chinese' if original else 'modern_chinese',edition=edition or ('在线电子转录' if original else '在线资料'),collectionStatus='indexed',rights='历史原作属公共领域；仅存已核对的古代作品文字，非现代评注。' if original else '仅保存书目、网址及自行整理的事实，不复制现代文章全文。',notes=notes)
source('C_SH_OPERA','上海社会科学院：晚清上海租界公共娱乐区的兴起（1860—1872）','https://www.sass.org.cn/_t31/2006/0112/c1282a33937/page.htm',notes='三雅园开张的资料；对毁坏年份的说法与小刀会起义结束时间不一致，未据此单独编排毁园日期。')
source('C_SH_DRAMA','清史研究所：近代上海戏剧娱乐文化研究','https://iqh.ruc.edu.cn/old/qdzwgxyj/zwgx_yjqy/wh/8c1ff743409b475697da7368d60261b4.htm',notes='上海戏曲移民、昆徽竞争。')
source('C_TP_PRINT','丁鼎：太平天国刻书情况（清史研究所）','https://iqh.ruc.edu.cn/old/jsmmhsymjjpyj/wxycb/afc2e478bef6434080ac00a39f99cc0c.htm','丁鼎')
source('C_YOUXUE','《幼学诗》','https://wk.100ke.info/wiki/幼學詩','太平天国','诗歌与蒙学',True,'壬子二年刻本电子转录', '此转录为1852年版；1851年已有刻本，不能将当前转录当作元年原刻照片。')
source('C_HAIGUO','国家博物馆：魏源《海国图志》版本研究','https://www.chnmuseum.cn/yj/yjxshjl/hy/ytyjyth_1/ytyjzk/202607/t20260717_280927.shtml','马琼')
source('C_JIHE','《几何原本》续译原序','https://zh.wikisource.org/wiki/幾何原本/續譯原序','李善兰、伟烈亚力','科技译著',True)
source('C_JIHE_STUDY','复旦大学：守山阁学人群体的崛起与明清“西学”的延续性','https://fddi.fudan.edu.cn/51/5d/c19046a479581/page.htm')
source('C_JINHE','胡适《五十年来中国之文学》所引金和纪事诗','https://zh.wikisource.org/zh-hans/五十年来中国之文学','胡适（引金和诗）','文学史与诗歌',True,'1922年文章电子转录','所收片段为金和诗句，不是胡适的评语。')
source('C_JINHE_DATES','《秋蟪吟馆诗钞》书目简介','https://m.pinshiwen.com/cidian/wendian/20190830234776.html',notes='《椒雨集》收1853—1854年作品；诗中记事日不直接等于写作日。')
source('C_SHUIYUN','蒋春霖《水云楼词》','https://zh.wikisource.org/zh-hans/水雲樓詞','蒋春霖','词集',True,'维基文库电子转录','词的系年另参考文艺报文章。')
source('C_JIANG_MULAN','文艺报：清代三大词人（含蒋春霖词引文）','https://wyb.chinawriter.com.cn/Pad/content/202009/09/content56276.html','蒋春霖','词集',True,'现代文章所引清代词句','用于核对两首词的写作年份及相关地域；仅收古代词句，不保存现代文章的评论原文。')
source('C_GESONG','国家博物馆藏《太平救世歌》','https://www.chnmuseum.cn/zp/zpml/gmww/202112/t20211206_252606.shtml','太平天国','馆藏古籍',False,'馆藏介绍','作品原文尚未收录，待核影印。')
source('C_CANTON_OPERA','中国文化研究院：红船与八和的关系','https://www.chiculture.org.hk/sc/china-five-thousand-years/4412')
source('C_CANTON_OPERA2','人民日报海外版：粤剧红船子弟','https://paper.people.com.cn/rmrbhwb/html/2013-09/06/content_1294832.htm',notes='1861年禁令稍弛的说法不是正式全面解禁日期。')
source('C_HUANG_DRAMA','《倚晴楼七种曲（韵珊外集）》咸丰七年刻本书目','https://www.guoxuedashi.com/shumu/295768o.html','黄燮清','戏曲剧本书目',False,'咸丰七年刻本目录','目录仅证明有此版本，非全文。')
source('C_HUANG_CHRON','戏曲文学年表（咸丰、同治）','https://doosho.com/cn/1125/3/2',notes='黄燮清汇刻、倚晴楼毁坏；需补核原书版本和具体日期。')
source('C_LIUHE','上海市民政局：老上海的期刊','https://mzj.sh.gov.cn/lnb-wsws/20200518/MZ_LNB12_13442.html')
source('C_CALCULUS','《代微积拾级》序','https://zh.wikisource.org/zh-hans/代微积拾级/序','李善兰、伟烈亚力','科技译著',True,'1859年序电子转录')
source('C_CALCULUS_STUDY','李善兰传播西方科学的研究','https://kxbz.cbpt.cnki.net/portal/journal/portal/client/paper/d7277158fc84567b8b685cc2eca412b6',notes='列1859年《代微积拾级》《代数学》及术语传播。')
source('C_PALACE','恭王府博物馆：清代宫廷与王府的戏剧活动','https://www.pgm.org.cn/pgm/xsyjou/200905/dd9f9f5bb2d04f4bb265f61a9eb14208.shtml')
source('C_SHENGPING','京剧往事：清朝管理戏曲的衙门与戏班戏园关系','https://m.bjnews.com.cn/detail/163936886714614.html',notes='咸丰十年选43名、十一年增选20名、同治二年裁退。')
source('C_ZHENG_STUDY','马卫中：道咸时期宋诗派源流考','https://www.aisixiang.com/data/173396.html','马卫中',notes='引用《郑子尹年谱》咸丰十一年作品目录。')
source('C_ZHENG_JINGSI','郑珍《经死哀》（作品原文转录）','https://www.pinshiwen.com/gsdq/msjs/20190716149388.html','郑珍','诗歌',True,'现代文章所录历史原作','作品写作年份及背景参考同页说明；诗中叙述是文学见证，不等于每项细节独立证实。')
source('C_WENYU','《中国通史》近代前编：诗文','https://szzy.7lue.cn/read/2d5ee2a71bbbbca268b6559e2fa7c888/ed75febbf3d395411a8e87f3a9f9a497.md',notes='《戒浮文巧言谕》的系年及文学主张。')
source('C_WENYU_TEXT','《戒浮文巧言谕》原文转录','https://bkso.baidu.com/item/戒浮文巧言谕/8530565?fromModule=lemma_inlink','洪仁玕等','文学与政令',True)
source('C_SH_NEWS','上海虹口区政府：近代中文报刊','https://www.shhk.gov.cn/xwzx/002005/20090414/69584193-b16c-40c9-a2d5-50eef01106d7.html',notes='记《上海新报》1861年11月创刊；另有12月说，因此本次仅按年份展示，待核原刊。')
source('C_SH_NEWS_ALT','《新闻与写作》：早期中西文日报','https://xwxz.cbpt.cnki.net/portal/journal/portal/client/paper/3406910e06164163bb34da55ce642009',notes='记1861年12月创刊，与其他资料月份不同。')
source('C_HONG_ARCHIVE','清史研究所：洪仁玕等被俘后亲笔文书研究','https://iqh.ruc.edu.cn/old/jsmmhsymjjpyj/mjzj/19e4d81bddec4d2db1b00a4209534eb8.htm',notes='档案署“廿七日仁玕”，不直接等于公历11月23日。')
source('C_HONG_POEM','洪仁玕诗文（绝命诗及遂安诗引文）','https://www.heroicprince.com/archives/3631','洪仁玕','诗歌',True,'据档案研究的电子转录','避免把英译回译的诗句当作中文原稿；未直接校勘档案照片。')
def passage(k,s,loc,o,m,notes='',kind='excerpt'):
 P[k]=dict(id=k,sourceId=s,locator=loc,originalText=o,modernChinese=m,verification='text_checked',notes=notes or '已核对所列网页文字；未校勘纸本。',kind=kind);S[s]['collectionStatus']='excerpt'
passage('C_YOUXUE_p1','C_YOUXUE','敬上帝（全首，壬子二年本转录）','眞神皇上帝 萬囯盡尊崇\n世上多男女 朝朝夕拜同','作者称上帝是真神、万国应尊崇；世间男女都应早晚同样礼拜。','此为太平天国宗教观念的表达，不是客观事实陈述；转录版不等同1851年原刻。','full_poem')
passage('C_JIHE_p1','C_JIHE','续译原序 · 岁壬子','歲壬子，來上海，與西士偉烈君亞力約續徐、利二公未完之業。','壬子年（1852），我来到上海，与西方学者伟烈亚力约定继续徐光启、利玛窦没有完成的翻译工作。')
passage('C_JINHE_p1','C_JINHE','《痛定》 · 胡适引卷二、页十二至二十中的片段','二月二十三，传闻大兵至，贼魁似皇皇，终日警三四。','农历二月二十三日，传说清军即将到来，太平军首领似乎很慌张，一天之内多次警戒。','原作称太平军为“贼”，是作者立场；所记日期不是已核实的写作日。')
passage('C_JINHE_p2','C_JINHE','《六月初二日纪事一百韵》 · 胡适引诗末','兵不血刃身不泥，全军而退归来兮！','兵器没有沾血，身上没有泥污，整支军队就这样撤回来了！','作者讽刺清军无功而退；诗句不独立证明军事细节。')
passage('C_JIANG_MULAN_p1','C_JIANG_MULAN','《木兰花慢》 · 破惊涛一叶（节选）','云埋蒋山自碧，打空城只有夜潮来。\n谁倚莫愁艇子，一川烟雨徘徊。','云雾笼罩着依然青翠的钟山，夜里只有江潮拍打空寂的城郭。不知还有谁倚着莫愁湖的小船，在一片烟雨中徘徊。','1854年词，取材于别人从南京逃往苏北的见闻；非词人亲历战场。')
passage('C_SHUIYUN_p1','C_SHUIYUN','《满庭芳》 · 黄叶人家（开篇节选）','黄叶人家，芦花天气，到门秋水成湖。','黄叶掩映着人家，芦花盛开时节，门前上涨的秋水连成湖泊。','对应1860年作品；本节选不包含全词。')
passage('C_CALCULUS_p1','C_CALCULUS','序 · 数学、代数与微分','数学有数求数，代数无数求数，然所推皆常数，微分能推一切变数。','普通算术从已知数求其他数，代数可借符号求未知量；作者接着区分常量与变量，强调微分处理变化量的能力。','这是译者当时的阐释，不是现代数学定义。')
passage('C_ZHENG_JINGSI_p1','C_ZHENG_JINGSI','《经死哀》开篇节选','虎卒未去虎隶来，催纳捐欠声如雷。\n雷声不住哭声起，走报其翁已经死。','一批凶狠的差役还未走，另一批又来了，像雷鸣般催缴欠捐。呵斥声未停，哭声便响起，有人跑来报告家中的老人已经死去。','不把文学描写当作精确个案档案。')
passage('C_WENYU_TEXT_p1','C_WENYU_TEXT','《戒浮文巧言谕》开篇节选','施行正道，存真去伪，一洗颓风。','要实行他们认定的正道，保存真实、去除虚假，改变此前被视为衰颓的风气。','文告中的自我评价，非中立历史结论。')
passage('C_HONG_POEM_p1','C_HONG_POEM','《绝命诗》第二行节选','足根踏破山云路，眼底空悬海月秋。','奔波跋涉，走遍山间云路；眼前只剩海上秋月空悬，寄托抱负未成的惆怅。','据网络转录，未核原件；写于被俘后，具体地点与日期仍待考。')
# helper: no invented month, no fabricated original text
seq=max(e.get('sequence',0) for e in E)
def event(k,thread,pl,title,y,b,ev,a,src,notes='',month=None,end=None,precision=None,certainty='certain',original=None,refs=(),cites=(),calendar='gregorian',basis=''):
 global seq
 seq+=1
 start=dict(year=y,precision=precision or ('month' if month else 'year'))
 if month:start['month']=month
 en=dict(year=end[0],precision='month' if len(end)>1 else 'year',**({'month':end[1]} if len(end)>1 else {})) if end else None
 time=dict(originalText=original or (f'{y}年{month}月' if month else f'{y}年')+(f'至{end[0]}年'+(f'{end[1]}月' if len(end)>1 else '') if end else ''),calendar=calendar,type='uncertainRange' if end else 'instant',certainty=certainty,start=start,end=en,conversionBasis=basis)
 cs=[dict(sourceId=P[p]['sourceId'],passageId=p,supports=fields,claim=claim,verification='partial') for p,fields,claim in cites]
 E.append(dict(id='CULT_'+k,sequence=seq,threadId='culture_'+thread,placeId=pl,title=title,before=b,event=ev,after=a,sources=list(dict.fromkeys(list(src)+[c['sourceId'] for c in cs])),verification='文化补编：已查所列来源，全文及原始底本仍待进一步考据',notes=notes,time=time,relatedEventIds=list(refs),citations=cs,researchStatus='partial' if cs else 'pending'))
# 1851—1854
event('001','opera','shanghai','三雅园开张',1851,'开埠后的上海吸引各地商人和艺人，营业性娱乐逐渐形成固定场所。','上海县署西首、四牌楼附近出现营业性戏园三雅园，为观众提供付费观看戏曲的场所。','戏曲演出由私人聚会和临时戏台进一步进入城市商业空间。', ['C_SH_OPERA','C_SH_DRAMA'],'年份可确定；未查到开业日。',refs=['E028'])
event('002','poetry','jintian','《幼学诗》刊印',1851,'太平天国建立后，需要以易懂、易背的文字向儿童及信众传播教义和伦理。','元年已有《幼学诗》刻本，采用短篇五言诗讲述敬上帝、敬耶稣、家庭伦理等内容。','诗歌兼作蒙学教材和宗教宣传文字，后来又有重刻版本。',['C_TP_PRINT','C_YOUXUE'],'地图标注金田仅作早期政权区域参考，元年版具体刻印地未核实；现存转录为1852年版。',refs=['E001'],cites=[('C_YOUXUE_p1',['event'],'教材使用五言诗传播宗教观念；此段为1852年本。')])
event('003','print','gaoyou','《海国图志》百卷本刊刻',1852,'鸦片战争促使魏源在既有世界地理资料基础上不断增订著作。','《海国图志》百卷本在高邮刊刻，篇幅较此前五十卷、六十卷版本进一步扩大。','世界地理、历史与海外知识获得更丰富的中文文本载体。',['C_HAIGUO'],'此为百卷本刊刻，不是作品首次问世。')
event('004','print','shanghai','李善兰与伟烈亚力开始合作续译',1852,'明代徐光启、利玛窦只译出《几何原本》前六卷；其余九卷长期未有完整汉译。','李善兰到上海，与伟烈亚力约定继续翻译尚未译出的部分。','合作为1857年后九卷译本的完成及其他科学汉译建立基础。',['C_JIHE','C_JIHE_STUDY'],refs=['CULT_010'],cites=[('C_JIHE_p1',['event','date','place'],'序文明确记载壬子年到上海相约续译。')])
event('005','poetry','nanjing','金和《痛定》纪事诗',1853,'江宁失守后，身在城中的金和经历了战时生活，并接触城内外消息。','金和以近似日记的形式写下《痛定》，记录城内人们对清军到来的期待、恐惧和消息传播。','这些诗为观察战争中的城市生活提供文学材料，也带有作者的政治立场。',['C_JINHE','C_JINHE_DATES'],'以诗所记1853年事件及诗集系年编排；实际动笔可能在事后，故使用1853—1854不确定区间。地图指诗中江宁。',end=(1854,),refs=['E016','CULT_006'],cites=[('C_JINHE_p1',['event'],'诗篇采用日期和城中传闻展开纪事。')])
event('006','poetry','nanjing','金和《六月初二日纪事一百韵》',1853,'金和对清军未能实现城中响应者所期待的攻城行动心存不满。','长篇纪事诗写将士准备出战的场面，末尾以撤军形成强烈反差。','诗歌既是战争见证，也是对清方军政失误的批评；具体军事过程须另核史料。',['C_JINHE','C_JINHE_DATES'],'标题日期为农历记事日，不是确定写作日；以诗集系年1853—1854作展示范围。地图为所叙江宁战区。',end=(1854,),refs=['CULT_005'],cites=[('C_JINHE_p2',['event'],'诗末以讽刺语气描写清军返回。')])
event('007','print','nanjing','《太平救世歌》刊行',1853,'建立都城前后，太平天国以刻印书籍传播教义和自身政治主张。','《太平救世歌》以东王杨秀清名义颁布，包含序文和三首歌。','宗教、政治宣传与歌谣相结合，形成太平天国特有的通俗传播方式。',['C_TP_PRINT','C_GESONG'],'仅据馆藏及刊刻研究；未收录歌词原文，不确定具体刊刻地点，地图取政权中心参考。',refs=['CULT_002','E016'])
event('008','poetry','taizhou','蒋春霖作《木兰花慢》',1854,'太平军据有江宁后，一位熟人从南京来到苏北，向蒋春霖讲述沿江见闻。','蒋春霖据此写词，以江潮、旧城、烟雨等景象表现逃离战乱后的惶恐和伤感。','词成为晚清战乱文学的代表材料之一，但取材于他人见闻，并非作者亲自经历战场。',['C_JIANG_MULAN'],'地图标注苏北泰州仅为作者活动地区参考，具体创作地点未知。',refs=['E016','CULT_015'],cites=[('C_JIANG_MULAN_p1',['event'],'词中以钟山、空城、莫愁舟写战乱江宁。')])
event('009','opera','foshan','粤剧红船遭查封、演出受限',1854,'粤剧演员李文茂率梨园弟子参加广东起义，戏班的组织和流动网络被清廷视为威胁。','官府对相关戏船和粤剧活动实施查禁，红船戏班演出遭受冲击。','艺人谋生和地方戏曲传承受到影响，后续禁令变化与地方政治形势相关。',['C_CANTON_OPERA','C_CANTON_OPERA2'],'1854为起义及查禁背景年，具体禁令颁布日及各地执行范围仍待核；不统一填写“禁演十五年”。',refs=['E042','CULT_018'])
# 1857–1860
event('010','print','shanghai','《几何原本》后九卷译成并刊行',1857,'1852年起李善兰和伟烈亚力合作补译，须解决数学概念和中文术语表达。','后九卷中文译本于这一时期完成刊行，使《几何原本》十五卷获得较完整的中文传本。','几何学知识传播取得进展，此后又有重刊和学校教学使用。',['C_JIHE','C_JIHE_STUDY'],'具体初印日未核，采用1857年。',refs=['CULT_004','CULT_013'],cites=[('C_JIHE_p1',['before'],'序文交代1852年续译工作的开端。')])
event('011','opera','haiyan','黄燮清汇刻《倚晴楼七种曲》',1857,'黄燮清长期创作传奇与杂剧，此前部分剧本以单行本流传。','咸丰七年汇刻《倚晴楼七种曲》（韵珊外集），把多个剧本集中出版。','汇刻让晚清文人戏曲创作获得较完整的版本载体，后来又出现其他刻本。',['C_HUANG_DRAMA','C_HUANG_CHRON'],'海盐为作者及刻书关联地；不把七种曲都记为1857年创作或首演。',refs=['CULT_019'])
event('012','print','shanghai','《六合丛谈》创刊',1857,'上海开埠后，墨海书馆等出版机构发展，中文读者有了新的知识传播渠道。','1月，《六合丛谈》在上海开始出版，刊载各类知识和宗教内容。','定期刊物把新知识带入更连续的阅读场景，成为上海早期中文期刊史的重要节点。',['C_LIUHE'],month=1,refs=['CULT_014','CULT_021'])
event('013','print','shanghai','《代微积拾级》译本刊行',1859,'数学汉译从几何扩展到代数及变化量的研究。','李善兰、伟烈亚力合作的《代微积拾级》在1859年刊行，介绍微分和积分等内容。','相关著作推动近代数学知识与术语在汉语世界的传播。',['C_CALCULUS','C_CALCULUS_STUDY'],refs=['CULT_010','CULT_014'],cites=[('C_CALCULUS_p1',['event'],'序言讨论代数、微分和变数。')])
event('014','print','shanghai','《代数学》译本刊行',1859,'科学著作的翻译需要一套表达抽象数学运算的汉语术语。','李善兰与伟烈亚力合译《代数学》，与同年《代微积拾级》构成近代数学译介的重要成果。','数学表达和教学逐步吸收来自西方的代数知识，为后来的科技教育提供材料。',['C_CALCULUS_STUDY'],refs=['CULT_004','CULT_013'])
event('015','poetry','qintong','蒋春霖作《满庭芳·黄叶人家》',1860,'江南战局再起，词人身处苏北海陵水乡，与来访乡人谈及战事和不能归乡的处境。','蒋春霖写《满庭芳》，以秋水、芦花、舟行和漂泊的感受，写出战乱时代的个人乡愁。','该词使宏大的历史战事有了普通士人的生活侧面，而不是一篇战场纪实。',['C_SHUIYUN','C_JIANG_MULAN'],'词序写海陵村落与秋水；仅按1860年展示，不把传统季节直接换成公历月份。',refs=['CULT_008'],cites=[('C_SHUIYUN_p1',['event','place'],'词开篇写芦花、秋水与水乡人家。')])
event('016','opera','shanghai','苏州战乱推动昆曲活动向上海转移',1860,'太平军进占苏州，战争促使江南居民和演艺人员流向相对集中的城市。','原在江南各地活动的昆曲班社和艺人进一步聚集上海，推动当地商业演剧。','上海在昆曲、徽班等不同声腔交流中逐渐成为重要的演出市场。',['C_SH_DRAMA'],'1860年为转移的重要背景节点，不表示所有戏班在同一天迁移。',refs=['E085','CULT_001'])
event('017','opera','beijing','三庆、四喜等戏班入宫承应',1860,'咸丰帝喜爱戏曲，宫廷万寿庆典需要从民间吸纳表演人才。','咸丰十年万寿期间，清宫征召民间戏班和艺人参加演出。','宫廷与民间皮黄戏演出联系加强，为后来清宫戏曲演出格局的发展提供条件。',['C_PALACE','C_SHENGPING'],'未指定某一剧目或公历演出日。',refs=['CULT_022','CULT_023'])
# 1861–1864
event('018','opera','foshan','粤剧禁演限制有所松动',1861,'广东起义相关武装先后失势，长期禁演使地方艺人需要寻找其他演出机会。','据地方戏曲史料，1861年查禁有所放松，一些本地戏班重新活动。','粤剧恢复是渐进过程，不能把此年说成全省正式解禁。',['C_CANTON_OPERA2','C_CANTON_OPERA'],'是否、何地恢复演出以及正式解禁时间仍需查具体档案。',refs=['CULT_009'])
event('019','opera','haiyan','黄燮清倚晴楼毁于战火',1861,'浙江战事波及海盐，文人的居所和藏书、刻书设施面临破坏。','太平军进入海盐后，黄燮清的倚晴楼遭毁，作者被迫避难。','剧本、诗词刻版的损失显示战争会破坏文化生产与作品保存条件。',['C_HUANG_CHRON'],'资料记传统十月十五；暂仅采用年份。楼中究竟毁失哪些版本仍待核。',refs=['CULT_011'])
event('020','poetry','zunyi','郑珍作《经死哀》等纪事诗',1861,'贵州多年地方冲突与军费征收令民众承受经济压力，郑珍在遵义一带观察这些处境。','郑珍在这一年写出《经死哀》《西家儿》《东家媪》《抽厘哀》等诗，借普通家庭遭遇反映地方生活。','这些作品使税捐、离散等社会问题进入晚清诗歌，也为理解战时基层社会提供不同于官方奏报的材料。',['C_ZHENG_STUDY','C_ZHENG_JINGSI'],'目前仅收《经死哀》开篇；其余作品名及系年据年谱引文，原文待补。',refs=['E031'],cites=[('C_ZHENG_JINGSI_p1',['event'],'《经死哀》开头描写催捐差役和家属的悲哀。')])
event('021','print','shanghai','《上海新报》创办',1861,'上海商贸活动和城市人口增长，市场需要持续传播新闻和商业信息。','字林洋行在上海创办中文《上海新报》。','中文商业报纸逐渐成为城市社会获取新闻与商业资讯的渠道。',['C_SH_NEWS','C_SH_NEWS_ALT'],'来源对创刊月份有11月、12月不同说法，暂只采用年份，不硬选其一。',refs=['CULT_012'])
event('022','opera','beijing','清宫再次选调民间戏曲艺人',1861,'咸丰十年已从民间选调艺人，宫廷继续补充戏曲演出人员。','咸丰十一年又选二十名艺人入内承差。','这批艺人与前一年选调的艺人继续成为清宫戏曲人员的一部分，后续有裁退安排。',['C_SHENGPING'],refs=['CULT_017','CULT_023'])
event('023','opera','beijing','清宫裁退此前选调的艺人',1863,'咸丰朝两次选调民间艺人后，宫廷演出管理发生调整。','同治二年，前两年选调的民间戏曲艺人被一并裁退。','这一批内廷承差结束，但民间皮黄戏仍继续发展。',['C_SHENGPING'],refs=['CULT_017','CULT_022'])
event('024','poetry','nanjing','洪仁玕等发布《戒浮文巧言谕》',1861,'太平天国政权希望改变文章流于形式和套语的风气，使文字服务政令与实际事务。','洪仁玕等联名发表文告，倡导文章真实、语言切合实际。','这份文告体现太平天国时期对文风和文字用途的主张，与传统文人创作形成不同的文化侧面。',['C_WENYU','C_WENYU_TEXT'],refs=['E078','CULT_002'],cites=[('C_WENYU_TEXT_p1',['event'],'开篇强调保存真实、去除虚假。')])
event('025','poetry','nanchang','洪仁玕被俘后留下《绝命诗》',1864,'天京陷落后洪仁玕辗转江西，10月被俘，太平天国政权已走向覆亡。','被囚期间留下署“廿七日仁玕”的诗作，抒发自己的志向、挫折和政治立场。','手稿后来成为研究太平天国领导人思想与末期处境的文献；英译回译与现存中文原稿须区分。',['C_HONG_ARCHIVE','C_HONG_POEM'],'日期在被俘至就义之间，具体哪月廿七日仍有考证分歧；南昌为羁押及就义关联地，未确认写作就在南昌。',month=10,end=(1864,11),refs=['E135','E137'],cites=[('C_HONG_POEM_p1',['event'],'诗句表达奔波与抱负未成的情绪。')])
source('C_TIANRI','《太平天日》书目及数字化线索','https://ctext.org/wiki.pl?if=gb&remap=gb&res=997810','太平天国','历史文献',False,'1862年刊本书目','初稿编纂时间早于项目时段，事件为刊行。')
event('026','print','nanjing','《太平天日》铜版刊行',1862,'太平天国早期已经编纂讲述自身起源与洪秀全经历的文献。','1862年《太平天日》刊行，封面注明铜版刷印，区别于许多木刻官书。','这部自述性质的历史文献为研究太平天国自我叙事提供材料，同时须与其他史料互证。',['C_TIANRI','C_TP_PRINT'],'地图取天京政权出版中心参考；未查具体印刷作坊。',refs=['CULT_007'])
passage('C_HONG_POEM_p2','C_HONG_POEM','《二月下瀚军次遂安城北吟于行府》· 研究引句','志在生灵愿未酬','心愿在于百姓，但这个愿望还没有实现。','据研究者引录，与1864年绝命诗有改写关系；未获全诗底本。')
event('027','poetry','suian','洪仁玕在遂安城北吟诗',1861,'洪仁玕奉命出征，在行府途中将自己的政治抱负写入诗中。','《二月下瀚军次遂安城北吟于行府》留下作者对生民及官员责任的思考。','研究者指出，1864年的绝命诗重用了其中部分诗句并有所修改，可观察其思想表达的变化。',['C_HONG_POEM','C_HONG_ARCHIVE'],'系年据绝命诗研究称三年前；题名二月属传统纪月，不直接换算为公历二月。',refs=['CULT_025'],cites=[('C_HONG_POEM_p2',['event'],'研究引录旧诗中的生灵之句。')])
# save data and audit queue
f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
queue=[dict(id=e['id'],title=e['title'],time=e['time']['originalText'],researchStatus=e['researchStatus'],sourceIds=e['sources'],passageIds=[c['passageId'] for c in e['citations']]) for e in E if e['researchStatus']!='reviewed']
(root/'research_queue.json').write_text(json.dumps(queue,ensure_ascii=False,indent=2)+'\n')
print('新增事件',len(E)-old_count,'总数',len(E),'史料',len(S),'段落',len(P),'地点',len(places),'脉络',len(d['threads']))
