import json
from pathlib import Path
r=Path(__file__).resolve().parent; d=json.loads((r/'events.json').read_text()); S=d['sources'];P=d['passages'];E=d['events'];L=d['places'];T=d['threads']; old=len(E)
assert not any(e['id'].startswith('R2_') for e in E)
for k,n,c,desc in [('economy','经济 · 货币与商贸','#927039','财政货币、商业与港口'),('livelihood','民生 · 医疗与社会','#90745e','疫病、医疗与生活'),('art','文化 · 绘画与摄影','#a05b75','艺术创作、摄影与美术教育'),('science','科技 · 机器与工程','#386f86','科学技术与工程试制'),('education','教育 · 学堂与人才','#58754a','教育及知识传承')]: T[k]=dict(name=n,color=c,description=desc+'；类别相同不代表直接因果')
for k,n,lon,lat,m in [('changhua','彰化县',120.54,24.08,'今彰化市'),('douliu','彰化县斗六门',120.54,23.71,'今云林县斗六市'),('zhujian','淡水厅竹堑',120.97,24.80,'今新竹市'),('xujiahui','上海县徐家汇',121.44,31.19,'今上海市徐汇区'),('tush anwan'.replace(' ',''),'上海县土山湾',121.43,31.18,'今上海市徐汇区'),('changle_fj','长乐县黄石村一带',119.52,25.97,'今福州市长乐区（县域参考）')]: L[k]=dict(id=k,name=n,lon=lon,lat=lat,modern=m,precision='今址或县域附近，非精确遗址')
# Only source metadata and independently written summaries for modern works.
def src(k,t,u,notes='',author='',classical=False):
 k='R2S_'+k
 S[k]=dict(id=k,title=t,url=u,author=author,category='历史原作' if classical else '研究与馆藏资料',language='classical_chinese' if classical else 'modern_chinese',edition='网页转录' if classical else '在线资料',collectionStatus='indexed',rights='公共领域历史原作；转录来源见链接' if classical else '仅收书目和事实摘要，不复制现代全文',notes=notes)
 return k
src('CUSTOMS','上海市口岸办：近代上海海关','https://kab.sww.sh.gov.cn/xxgk/003006/003006004/20180813/b97efec8-1862-4836-b676-68fa6cee4ad1.html','第3节，1853—1863洋关制度形成')
src('MONEY','上海博物馆：清代户部官票','https://www.shanghaimuseum.net/mu/frontend/pg/article/id/P00005038')
src('NOTE','国家博物馆：大清宝钞','https://www.chnmuseum.cn/zp/zpml/hb/202106/t20210610_250285.shtml','始发年份有1853或1854两说')
src('COIN','华东师范大学数字博物馆：咸丰通宝','https://digitalmuseum.ecnu.edu.cn/b1/16/c37313a438550/page.htm')
src('FZ','福州史志：大事记','https://fz.fjdsfzw.org.cn/wap/2010-06-13/content_8613.html','咸丰二年至同治二年各年条；年号月份不直接当公历月份')
src('FZC','《仓山区志》大事记','https://data.fjdsfzw.org.cn/upload/Annals/2011/%E4%BB%93%E5%B1%B1%E5%8C%BA%E5%BF%97/epub/ops/7.htm')
src('TEA','福州史志：福州茶叶贸易历史','https://fz.fjdsfzw.org.cn/wap/2021-05-31/content_104774.html')
src('SHGOV','国家博物馆：上海公共租界界碑碑心','https://www.chnmuseum.cn/zp/zpml/gmww/202112/t20211206_252601.shtml')
src('SHDATES','上海租界形成史','https://www.thepaper.cn/newsDetail_forward_6758807')
src('FR','上海法租界研究：旧上海一市三制如何而来','https://www.thepaper.cn/newsDetail_forward_1248177')
src('SHIP','招商局历史博物馆：近代航运史','https://1872.cmhk.com/shuyuan/285.html')
src('INS','中国保险学会：近代上海保险业','https://www.isc-org.cn/bxsh/4937.jhtml')
src('PORT','中国人民大学清史研究所：长江各口开埠与海关','https://iqh.ruc.edu.cn/old/qdjjsyj/jjs_ztyj/dwmy/fd35f01bd03140d2b6e4ee1792407ea2.htm','区分开埠、设关、开始独立征税')
src('HANKOU','武汉市档案馆：汉口旧领事馆','https://www.whda.org.cn/dawh/whjy/202512/t20251223_2699332.shtml')
src('ZJ','镇江开埠及港口变迁研究','https://m.thepaper.cn/newsDetail_forward_14529688')
src('EPID','中国人民大学清史研究所：江南霍乱历史研究','https://iqh.ruc.edu.cn/old/zgzhslt/ztyj_zh/mq/3f5774e1a7314911b7de909515626111.htm')
src('SHMED','上海党史网：市一医院与时疫','https://www.ccphistory.org.cn/shds/shkyws/content/48e27cf1-55cd-4d1e-838a-a87a3ae54427.html','页面1864与同治四年不一致，医院另据虹口区资料，仅取公历年')
src('HOSP','上海虹口区：上海公济医院历史','https://www.shhk.gov.cn/xwzx/002008/002008040/20230112/191e163f-bdad-49ec-a55a-02c03a28926c.html','开院日期其他资料有异，暂只记年')
src('REN','故宫博物院：任熊大梅诗意图页','https://www.dpm.org.cn/collection/paint/233687.html')
src('DOG','中央美术学院美术馆：海派绘画展','https://cafamuseum.org/exhibit/newsdetail/3048','展品任熊《狗》轴标1854')
src('PLUM','人民网：任熊艺术简历','https://art.people.com.cn/n/2015/0825/c398773-27515394.html','1855《四梅图》')
src('PHOTO','纽约现代艺术博物馆：Beato, Entrance to Treasury, Canton','https://www.moma.org/collection/works/44337')
src('PEKING','Wellcome Collection：Beato, Beijing panorama','https://wellcomecollection.org/works/gjsrqedh')
src('XH','徐汇区档案馆：徐汇大事记','https://www.xuhui.gov.cn/xhda/xhda/xhbl/xhqz/2015/12/07/d_105572.html')
src('STEAM','中国机械工程数字博物馆：近代机械工业','https://museum.cmes.org/machinery/detail/d34432ca70bc4a0ab65da2899caed56a')
src('EDU','人民教育出版社：中国近代教育史教学参考资料（上册）','https://www.pep.com.cn/products/jc/201808/t20180803_1927933.shtml')
src('SCHOOL','中国作家网：晚清同文三馆启示录','https://www.chinawriter.com.cn/n1/2023/0404/c442005-32656994.html')
src('GIRLS','上海师范大学：教会女子高等教育早期发展','https://xzx.shnu.edu.cn/9e/ff/c18438a499455/page.htm')
src('YUNG','孙中山故居纪念馆：容闳','https://www.sunyat-sen.org/portal/list/index.html?id=440','1860访天京、1863入曾幕')
src('HK','中科院自然科学史所：香港旧报纸全文数据库','https://www.ihns.ac.cn/njgsz/zcbm/lytsg/zydh/sjkdh/wwdj/202310/t20231026_6909737.html')
src('BOOK','《中国通史》：图书出版事业','https://szzy.7lue.cn/read/2d5ee2a71bbbbca268b6559e2fa7c888/8c38a9ecea37313d3ff83913bb32af33.md')
src('LAW','北京师范大学：惠顿《万国公法》中文译本研究','https://bnuhh.bnu.edu.cn/sxll/104161.html')
src('LAWBOOK','中国哲学书电子化计划：《万国公法》书目','https://ctext.org/datawiki.pl?if=gb&remap=gb&res=899326')
src('NEWS','上海交通大学图书馆：字林洋行报纸数据库','https://old.lib.sjtu.edu.cn/f/database/database_detail.shtml?id=78')
src('OPERA1','故宫博物院：《万年甲子》（总本）','https://www.dpm.org.cn/ancient/text/141471.html','列咸丰二、九、十年同乐园演出日')
src('OPERA2','故宫博物院：《万民感仰》（总本）','https://www.dpm.org.cn/ancient/text/159492.html','列咸丰二、三、五年重华宫承应')
src('SHI','石达开：《广西白龙洞题壁诗》','https://zh.wikisource.org/zh-hans/%E5%BB%A3%E8%A5%BF%E7%99%BD%E9%BE%8D%E6%B4%9E%E9%A1%8C%E5%A3%81%E8%A9%A9','序署庚申十年季春；历法未换算到具体公历月','石达开',True)
src('DIARY','《中国通史》：私家著作','https://szzy.7lue.cn/read/2d5ee2a71bbbbca268b6559e2fa7c888/d26a39ddb01e54c3087e429f1646472e.md')
src('ZHAO','常州史志：赵烈文','https://fzg.changzhou.gov.cn/html/fzg/2015/FNBDOFDF_1225/26450.html')
src('DAI','立法机构档案：戴潮春事件','https://daap.ly.gov.tw/tw/daap/125-3997.html','1862—1865事件，项目截至1864年11月')
src('DAI2','国家文化记忆库：《戴施两案纪略》','https://tcmb.culture.tw/zh-tw/detail?id=600218&indexCode=Culture_Object')
# Public-domain original; exact text as in linked transcription, not a reconstructed verse.
P['R2P_SHI']=dict(id='R2P_SHI',sourceId='R2S_SHI',locator='诗（全首）',originalText='挺身登峻岭，举目照遥空。\n毁佛崇天帝，移民复古风。\n临军称将勇，玩洞羡诗雄。\n剑气冲星斗，文光射日虹。',modernChinese='挺身登上高岭，抬眼望向遥远的天空。作者主张排斥佛教、崇拜天帝，改变民众习俗以恢复他所理解的古风。带兵时赞赏将领的勇武，游洞时仰慕诗人的才华。以剑气直冲星斗、文采照耀日虹表达豪情。',verification='text_checked',notes='据电子转录，未校勘原刻；宗教主张是作者立场。',kind='full_poem');S['R2S_SHI']['collectionStatus']='excerpt'
P['R2P_SHI_SEQ']=dict(id='R2P_SHI_SEQ',sourceId='R2S_SHI',locator='序 · 开头',originalText='太平天囯庚申拾年，师驻庆远，时于季春，予以政暇，偕诸大员巡视荒郊。',modernChinese='太平天国庚申十年，军队驻在庆远，时值暮春，我在处理政务的空闲时与多位官员一同到郊外巡视。',verification='text_checked',notes='原文采用太平天国纪年；未换算季春的确切公历日期。',kind='excerpt')
seq=max(e['sequence'] for e in E)
def ev(thread,pl,title,y,b,v,a,srcs,*,month=None,day=None,end=None,duration=False,notes='',refs=(),p=(),original=None,certainty='certain'):
 global seq
 seq+=1; start=dict(year=y,precision='day' if day else 'month' if month else 'year');
 if month:start['month']=month
 if day:start['day']=day
 en=dict(year=end,precision='year') if end else None
 ss=[s if s in S else 'R2S_'+s for s in srcs.split()];cs=[dict(sourceId=P[x]['sourceId'],passageId=x,supports=['event','date','place'] if x.endswith('SEQ') else ['event'],claim='该段原文支持所述创作及作者表达。',verification='partial') for x in p]
 E.append(dict(id=f'R2_{len(E)-old+1:03}',sequence=seq,threadId=thread,placeId=pl,title=title,before=b,event=v,after=a,sources=list(dict.fromkeys(ss+[c['sourceId'] for c in cs])),verification='第二轮补编：据所列网页资料整理；待逐段校勘',notes=notes,time=dict(originalText=original or f'{y}年'+(f'{month}月' if month else '')+(f'{day}日' if day else '')+(f'至{end}年' if end else ''),calendar='gregorian',type='duration' if duration else 'uncertainRange' if end else 'instant',certainty=certainty,start=start,end=en,conversionBasis=''),relatedEventIds=list(refs),citations=cs,researchStatus='partial' if cs else 'pending'))
ev('livelihood','shanghai','上海伤寒流行',1851,'开埠后的城市人口往来增多，卫生条件有限。','地方卫生史记录1851年5至7月上海伤寒流行。','疾病给家庭生活和城市医疗带来压力。','SHMED',notes='5—7月为资料所记流行区间；此处按全年背景展示，未核具体起止日。')
ev('art','ningbo','任熊绘《大梅诗意图》',1851,'姚燮以诗歌创作见长，与画家任熊交往。','任熊应姚燮邀请，为其诗句绘制一百二十页诗意画。','诗画结合留下晚清文人交往与艺术实践的实物。','REN',notes='馆藏注明1851年；宁波为姚氏活动地区，非精确画室。')
ev('culture_opera','yuanmingyuan','同乐园演出《万年甲子》',1852,'清宫以礼仪戏曲祝颂皇室。','故宫馆藏戏本记咸丰二年六月初九同乐园早膳承应此剧。','宫廷节庆与戏曲演出档案得以保留。','OPERA1',notes='原日期为农历，未可靠换算公历月，按年份展示。',original='咸丰二年六月初九（农历；公历月份待核）')
ev('education','fujian','仓山设教会学塾',1852,'福州开埠后，传教团体逐步建立教育据点。','美以美会在仓山设置学塾。','该校后来发展为宗教教育机构。','FZC')
ev('economy','beijing','户部官票发行',1853,'镇压各地起义的军费上升，清廷财政承压。','户部开始发行以银两计值的纸票。','纸币成为筹饷手段之一，信用与兑现问题随之突出。','MONEY',refs=['E031'])
ev('economy','beijing','咸丰大钱开铸',1853,'国库不足以应付战时支出。','清廷推行面值高于普通制钱的大钱。','铸币政策改变了货币流通，并给物价与支付带来压力。','COIN',refs=['E031','R2_005'])
ev('economy','beijing','大清宝钞开始发行',1853,'银票及大钱仍不能彻底解决财政困难。','户部发行以制钱计值的宝钞，与以银两计值的官票并行。','纸币流通成为咸丰时期货币制度变化的重要部分。','NOTE MONEY',end=1854,notes='国家博物馆记始发于1853或1854，保留不确定区间。',refs=['R2_005','R2_006'])
ev('livelihood','fujian','屈臣氏西药房开业',1853,'福州开埠后，西式医疗与商业活动进入城市。','中外商人在大岭顶合办西药房。','福州市民逐渐接触通过商铺供应的西药。','FZC')
ev('economy','shanghai','上海江海关业务陷入停顿',1853,'上海小刀会占领县城，原海关官员避入租界。','海关尝试迁移征税地点，但遭外国商人与领事抵制。','关税管理危机成为次年引入外籍税务人员的背景。','CUSTOMS',month=9,notes='资料称1853年秋；9月是县城失守起点，非每处临时关所设立日。',refs=['E028','R2_010'])
ev('economy','shanghai','三国关税管理委员会成立',1854,'原江海关征税陷入困境，外国领事要求介入。','6月29日吴健彰与英美法领事议定由外籍人员办理税务。','此后外籍税务管理逐步扩大到其他通商口岸。','CUSTOMS',month=6,day=29,refs=['R2_009'])
ev('foreign','shanghai','租界工部局成立',1854,'租界人口和管理需求增加，外国领事利用战乱扩大自治权。','7月租地人会议通过新土地章程，建立工部局。','市政与警务逐渐转入租界机构控制，城市行政分割加深。','SHGOV SHDATES',month=7,refs=['E028'])
ev('art','shanghai','任熊绘《狗》轴',1854,'任熊以人物、花鸟及动物画见长，在江浙沪活动。','中央美术学院美术馆展览著录一件1854年的任熊《狗》轴。','该作品是晚清绘画题材多样化的一个实物例证。','DOG',notes='上海为画家活动地区参考，实际创作地点未核。')
ev('art','shanghai','任熊作《四梅图》',1855,'梅花是传统文人绘画的重要题材。','任熊创作《四梅图》轴，作品现藏中国美术馆。','作品提供观察画家中晚期花卉艺术的线索。','PLUM',notes='上海仅作活动地区参考，具体创作地待核。')
ev('culture_opera','beijing','重华宫演出《万民感仰》',1855,'清宫承应戏常以节庆、地方土产与祝颂为内容。','馆藏戏本记咸丰五年十一月初二在重华宫演出此剧。','剧目反映宫廷如何在戏曲中表现各地民俗与帝国秩序。','OPERA2',original='咸丰五年十一月初二（农历；公历月待核）',notes='未将农历十一月直接当公历十一月。')
ev('culture_print','hongkong','《遐迩贯珍》创刊',1853,'香港的中文读者需要接触海外新闻与新知识。','中文月刊《遐迩贯珍》于8月发行。','刊物成为早期中文近代期刊及知识传播的载体。','HK',month=8)
ev('culture_print','hongkong','《遐迩贯珍》停刊',1856,'期刊自1853年起持续传播新闻及知识。','现存馆藏目录记其刊期截至1856年5月。','留下的报刊成为研究香港与早期中西交流的材料。','HK',month=5,refs=['R2_015'])
ev('livelihood','fujian','福州南台民众反对铁钱',1858,'官府尝试以新的金属货币应付财政需求。','福州地方志记咸丰八年三月，南台市民因铁钱问题抗议，并包围总督衙门。','货币政策与日常交易的冲突进入地方政治生活。','FZ',original='咸丰八年三月（农历）',notes='未换算公历月，按年份背景展示。',refs=['R2_006','R2_007'])
ev('economy','changle_fj','东昇号生产茉莉花茶',1858,'福州茶叶加工与出口市场发展。','地方史资料记林天河在长乐黄石创办东昇号，生产茉莉花茶。','花茶生产逐渐成为地方茶业的特色。','TEA')
ev('culture_print','wuchang','胡林翼设武昌书局',1859,'官府及幕府需要印刷文献、军事读物与地图。','胡林翼在武昌设书局，刊刻史籍与军政相关书籍。','官办刻书机构成为晚清出版事业的重要组成部分。','BOOK')
ev('culture_print','fujian','美华书局设机械印刷机',1859,'福州教会出版需求增长。','美以美会在仓山建立书局并配置印刷机，印行宗教读物。','当地开始出现机械印刷的出版机构。','FZC')
ev('education','fujian','仓山太茂女校创设',1859,'教会教育逐渐扩展到女孩。','美以美会在土地庙一带建立寄宿女校。','该校后来发展为女子初级学校，为研究近代女学提供案例。','FZC FZ')
ev('culture_print','fujian','《福州府差报》创刊',1859,'通商口岸出现英文新闻与商业信息需求。','福州出现英文报纸 The Foochow Courier。','地方报刊开始成为外侨社会信息交流的渠道。','FZ')
ev('economy','shanghai','李泰国获任总税务司',1859,'上海外籍关税管理制度已运行数年。','5月李泰国获任总税务司，总税务司署设于上海。','地方关税管理逐步发展为跨口岸的外籍税务司体系。','CUSTOMS',month=5,refs=['R2_010'])
ev('culture_poetry','qingyuan','石达开题《广西白龙洞题壁诗》',1860,'翼王部驻庆远期间，石达开与随员游览白龙洞。','诗序记作者在暮春游洞，与随员依韵赋诗，并刻石留念。','诗歌将宗教主张、军旅身份和游览经验写在同一作品中。','SHI',notes='季春属于原纪年表述，未换算到具体公历月份。全诗据电子转录。',original='太平天国庚申十年季春（1860年）',refs=['E166'],p=['R2P_SHI','R2P_SHI_SEQ'])
ev('art','guangzhou','贝亚托摄影记录广州',1860,'摄影技术开始用于记录远东城市和殖民战争。','4月贝亚托拍摄广州财政衙署入口等城市景象，馆藏有注明月份的照片。','照片成为观察当时城市建筑与外国摄影视角的资料。','PHOTO',month=4)
ev('art','beijing','贝亚托拍摄北京城市全景',1860,'第二次鸦片战争期间，外国摄影师随军进入北方。','贝亚托拍摄北京城市建筑的全景照片，现存蛋白相纸印本。','早期影像留下当时城市景观，但其取景带有殖民时代的视角。','PEKING',refs=['E092'])
ev('education','nanjing','容闳访问天京并提出新政建议',1860,'容闳留学归国后，希望推动教育及实业改革。','容闳访问天京，向洪仁玕提出包括教育改革在内的建议。','建议未被采纳，容闳后来转向参与清方洋务事业。','YUNG',refs=['E143'])
ev('livelihood','hangzhou','江南战乱期间霍乱流行',1861,'江南战争、人口流动及卫生条件恶化构成疫情背景。','研究据地方记录指出1861至1864年间江南出现大范围霍乱流行。','疫情与战争共同加重了居民生活负担。','EPID',end=1864,duration=True,notes='区域多次流行的概括，不意味着杭州每月持续疫情；杭州为区域参考点。')
ev('economy','hankou','汉口开埠通商',1861,'《天津条约》等改变长江沿线对外通商安排。','4月27日长江各口通商暂行章程公布，汉口辟为商埠。','外国商人深入内地，汉口贸易结构与港口管理发生变化。','HANKOU PORT',month=4,refs=['E073'])
ev('economy','zhenjiang','镇江开埠通商',1861,'镇江位于长江与运河交汇区域，被条约列为通商口岸。','5月镇江正式开埠。','沿江国际贸易与口岸管理逐步形成。','ZJ PORT',month=5,refs=['R2_029'])
ev('economy','jiujiang','九江开埠通商',1861,'长江航运向外国商船开放，领事开始商办开埠。','至1861年夏九江已经开埠通商。','九江逐步成为江西货物进入长江贸易网络的节点。','PORT',notes='资料仅确定至夏已开埠，未强定月份。',refs=['R2_029','R2_030'])
ev('science','anqing','徐寿、华蘅芳试制蒸汽机模型',1862,'安庆内军械所开展自行制造机器的尝试。','徐寿、华蘅芳等试制小型蒸汽机模型，资料记4月30日成功。','试制为后来研制轮船动力积累经验。','STEAM',month=4,day=30,refs=['E100'])
ev('economy','shanghai','旗昌轮船公司开办',1862,'长江开埠后，轮船运输出现新的商业机会。','美国商人在上海成立旗昌轮船公司，经营长江航运。','外资轮船企业深入内河运输，传统帆船航运面临新竞争。','SHIP',refs=['R2_029','R2_031'])
ev('foreign','shanghai','法租界退出联合市政管理',1862,'英美法租界联合管理中存在不同的利益。','4月法国领事宣布退出联合协定，并建立独立的市政管理机构。','上海逐渐形成华界、英美租界及法租界分治的格局。','FR',month=4,refs=['R2_011'])
ev('local','changhua','戴潮春事件爆发',1862,'台湾中部会党与地方团练、官府冲突加剧。','戴潮春等发动反清起事，影响彰化及周边地区。','官府调兵应对，冲突延续至次年及更晚。','DAI DAI2',notes='不把太平天国与戴潮春事件视为同一组织。')
ev('education','shanghai','上海同文馆设立',1863,'外交和通商事务增加，官府需要外语人才。','李鸿章推动在上海开办外语学堂。','成为后来上海广方言馆的前身，培养翻译与新式知识人才。','EDU SCHOOL',refs=['E113'])
ev('science','songjiang','松江洋炮局创设',1863,'淮军需要修理及补充近代军械。','4月松江洋炮局作为随军修械机构建立。','次年随军迁苏州，成为苏州洋炮局的前身。','STEAM',month=4,refs=['E107'])
ev('economy','shanghai','洋行在沪设立保家行',1863,'轮船和贸易扩张带来船货风险分担的需要。','多家洋行在上海开设保险业务机构。','近代商业保险进一步进入口岸经济。','INS',refs=['R2_033'])
ev('foreign','shanghai','英美租界合并',1863,'法租界退出联合管理后，英美双方继续协商市政安排。','9月英美租界合并，由工部局管理。','形成后来通称公共租界的管理区域。','SHGOV FR',month=9,refs=['R2_011','R2_034'])
ev('local','zhujian','丁曰健赴台处理戴潮春事件',1863,'台湾中部起事延续，原有官兵未能迅速平息。','8月新任台湾道丁曰健率援军抵台，进驻竹堑。','清廷加大对台湾中部局势的控制力度。','DAI',month=8,refs=['R2_035'])
ev('foreign','shanghai','赫德继任总税务司',1863,'李泰国与清廷在委托采购外国舰队及指挥权上产生争执。','11月李泰国被免去总税务司职务，赫德继任。','海关的外籍总税务司制度继续发展。','CUSTOMS',month=11,refs=['R2_023'])
ev('science','suzhou','松江洋炮局迁苏州',1864,'清军攻占苏州后，随军修械机构迁移。','1月松江洋炮局移驻苏州并改名苏州洋炮局。','军用工业布局随战事转移。','STEAM',month=1,refs=['R2_037','E124'])
ev('livelihood','shanghai','上海公病院开始运行',1864,'在沪侨民与慈善募资活动推动综合医院筹建。','上海公病院（后来公济医院）开始运行。','近代综合西医医疗设施进一步进入上海城市生活。','HOSP SHMED',notes='开院日不同资料有差异，此处只记年。')
ev('art','tushanwan','土山湾孤儿院与画馆',1864,'教会孤儿救助活动需要安置儿童并提供职业训练。','孤儿院迁至土山湾，设置画馆进行绘画训练。','成为近代西式美术传播与工艺教育的一个据点。','XH')
ev('education','guangzhou','广东同文馆创办',1864,'京师与上海设外语学堂后，两广官员推动类似教育。','广东同文馆在广州设立，培养外语人才。','官办外语教育由京沪扩展到华南。','EDU SCHOOL',refs=['E113','R2_036'])
ev('culture_print','nanjing','金陵书局设立',1864,'战后江宁需要恢复书籍供应与文化事业。','曾国藩在南京设金陵书局，开展官办刊刻。','地方官书局成为战后文献保存与传播的重要力量。','BOOK',refs=['E132','R2_019'])
ev('culture_print','shanghai','《字林西报》独立发行',1864,'《北华捷报》及其商业航运副刊已积累读者。','航运商业日报扩大业务并改名《字林西报》，独立发行。','英文日报持续记录上海贸易与社会生活。','NEWS')
# Source says winter publication; do not include December-only unsupported date outside atlas. Use year estimate with explicit note.
ev('culture_print','beijing','《万国公法》中文译本刊行',1864,'涉外事务增加，清廷需要了解西方国际法规则。','丁韪良翻译惠顿国际法著作，得到总理衙门支持，1864年京师刊行。','国际法概念逐渐进入中文外交知识体系。','LAW LAWBOOK',notes='仅确定1864年；可能为冬季刊行，超出本项目11月截止的可能性尚待核实，作为年度背景而非确定月事件。',refs=['E095','E113'])
# Add source reuse: prior Taiping publication study covers 1853 creation of its bookmaking agencies.
ev('culture_print','nanjing','天京设镌刻营与刷书衙',1853,'定都之后，政权需要批量印行政令与宗教教材。','相关出版史研究记天京设专门的刻书、印书机构。','官书印行成为政权传播制度与宗教观念的工具。','C_TP_PRINT',notes='资料称1853年春，具体日期未核。',refs=['E016','CULT_007'])
# Regional politics and literature, not just treaty-port history.
for k,n,lon,lat,m in [('taigong','台拱厅',108.32,26.67,'今贵州台江县'),('tianzhu','天柱县',109.21,26.91,'今贵州天柱县'),('taiyuan','太原府',112.55,37.87,'今山西太原市')]: L[k]=dict(id=k,name=n,lon=lon,lat=lat,modern=m,precision='厅县或府城附近，非精确遗址')
src('MIAO','故宫博物院：贵州苗民起义','https://www.dpm.org.cn/lemmas/241758.html')
src('MIAODATE','《中国近代战争史》：贵州苗军起义','https://szzy.7lue.cn/read/a182ac0da58b44a762c75af3a10d7f91/f521628dfe216437cb188d0c9366daa8.md')
src('DONG','《中国民族史》：姜应芳、潘维干领导的侗族农民起义','https://szzy.7lue.cn/read/5635ed7e662cffd3f7946e6453f91d82/7420f5b0290101965699e25ec8b6f78d.md')
src('NOVEL','福州市政府：魏秀仁与《花月痕》','https://www.fuzhou.gov.cn/zgfzzt/zjrc/mdfc/mdrj/201009/t20100908_129485.htm')
ev('southwest','taigong','张秀眉领导贵州苗民起义',1855,'台拱地区苗民提出减免赋税的要求，地方官府拒绝并镇压。','张秀眉等于4月30日在台拱起事，周边地区相继响应。','起事发展为延续到同治后期的贵州地方反清斗争。','MIAO MIAODATE',month=4,day=30,notes='不将贵州各起义群体等同于太平军。')
ev('culture_poetry','taiyuan','魏秀仁创作《花月痕》主体',1858,'魏秀仁科举受挫后游幕山西，在太原知府家中授徒。','1858年间，他把自己的生活经历与虚构人物融入小说，完成其主体内容。','小说后来成为晚清狭邪小说代表之一；创作与后期刊行并非同一时间。','NOVEL',notes='资料记暮春至重九前；未换算公历月，未将此视为全书最终定稿或刊印。')
ev('culture_opera','yuanmingyuan','同乐园再次演出《万年甲子》',1859,'宫廷承应戏有沿用旧戏目的传统。','故宫所藏总本著录咸丰九年六月初九同乐园演出此剧。','同一剧目多次搬演的记录提供观察清宫戏曲制度的具体节点。','OPERA1',original='咸丰九年六月初九（农历；公历月待核）',notes='这是另一次独立演出，不是1852年演出的重复记录。',refs=['R2_003'])
ev('southwest','tianzhu','侗族与苗族起义力量会合',1860,'贵州多地起事逐步出现联系。','《中国民族史》记姜应芳部在天柱县境黄桥与张秀眉部会合，并推举姜应芳为定平王。','不同地方起义力量出现协作，贵州清方治理压力进一步增加。','DONG',notes='黄桥位置待核，地图取天柱县城附近。',refs=['R2_050'])
ev('education','beijing','贝满女子学校前身创办',1864,'教会在通商口岸积累了女子教育的经验，并向京师扩展。','公理会创设后来发展成贝满女子中学的学校。','为京师女学提供了一个早期办学实例。','GIRLS',notes='1864年为创始年份，不等于后来中学课程的设立时间。')
# Tighten uncertain display dates without manufacturing precision.
by={e['id']:e for e in E}
by['R2_001']['time'].update(type='duration',start=dict(year=1851,month=5,precision='month'),end=dict(year=1851,month=7,precision='month'),originalText='1851年5至7月')
by['R2_001']['notes']='资料所记流行区间；不是病例逐月统计。'
by['R2_009']['time'].update(type='instant',start=dict(year=1853,precision='season',season='autumn'),originalText='1853年秋')
by['R2_009']['notes']='资料称1853年秋；季节按网站公历展示约定，不指定海关停顿日。'
by['R2_028']['time']['type']='uncertainRange'
# Remove unreferenced new sources; existing library is untouched.
used={s for e in E for s in e['sources']}
for k in list(S):
 if k.startswith('R2S_') and k not in used: del S[k]
for k in ['douliu','xujiahui']:
 if not any(e['placeId']==k for e in E): L.pop(k,None)
# check all relationships and produce independent supplement
new=E[old:]; ids={e['id'] for e in E}; assert len(ids)==len(E)
for e in new:
 assert e['placeId'] in L and e['threadId'] in T and all(s in S for s in e['sources']) and set(e['relatedEventIds'])<=ids,e
 assert all(c['passageId'] in P for c in e['citations'])
for name,obj in [('events.json',d),('research_queue.json',[dict(id=e['id'],title=e['title'],time=e['time']['originalText'],researchStatus=e['researchStatus'],sourceIds=e['sources'],passageIds=[c['passageId'] for c in e['citations']]) for e in E if e['researchStatus']!='reviewed']),('round2-supplement.json',dict(description='V3.2 多领域补编，非完整备份',events=new,threads={k:T[k] for k in {e['threadId'] for e in new}},places={k:L[k] for k in {e['placeId'] for e in new}},sources={k:S[k] for k in {s for e in new for s in e['sources']}},passages={k:P[k] for k in {c['passageId'] for e in new for c in e['citations']}}))]: (r/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
from collections import Counter
print(len(new),len(E),len(S),len(P),len(L),Counter(e['threadId'] for e in new))
