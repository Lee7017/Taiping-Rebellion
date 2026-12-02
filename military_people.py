import json
from pathlib import Path
p=Path(__file__).parent; x=json.loads((p/'events.json').read_text()); by={e['id']:e for e in x['events']}
# source, locator, manually identified participants, not inferred by text matching.
refs={
'PERS_YONG':('中国近代战争史 · 占领永安，粉碎围攻','https://szzy.7lue.cn/read/a182ac0da58b44a762c75af3a10d7f91/7f17ae1fd1df34f404dc91533a385ebd.md'),
'PERS_GUI':('论太平军围攻桂林之役及其战略意义','https://m.fx361.com/news/2022/1116/11040071.html'),
'PERS_NORTH':('天津市西青区档案馆 · 太平军北伐','https://www.tjxqda.com/content/23b224d51d2ac243518d68efa3820fc2'),
'PERS_NORTH2':('山东地方志 · 北伐军高唐、冯官屯之战','https://shandong-chorography.org/database/a/section/17/article/382/'),
'PERS_NORTH3':('中国近代史 · 太平军的北伐和西征','https://szzy.7lue.cn/read/959eeaa96f97f3229a0a3141011f7c30/8dc0009c2d9cbf6d56ca5c0ab33e7504.md'),
'PERS_WEST':('中国近代战争史 · 胜利进军','https://szzy.7lue.cn/read/a182ac0da58b44a762c75af3a10d7f91/c42971a377a6ee75283c6a17a452e928.md'),
'PERS_LUZHOU':('中国近代战争史 · 取九江，克庐州','https://szzy.7lue.cn/read/a182ac0da58b44a762c75af3a10d7f91/defae74fe88991021e447c9a10a882ae.md'),
'PERS_Q409':('清史稿 · 卷409 塔齐布等传','https://zh.wikisource.org/zh-hans/清史稿/卷409'),
'PERS_HUKOU':('中国近代战争史 · 转败为胜','https://szzy.7lue.cn/read/a182ac0da58b44a762c75af3a10d7f91/b15b44312263671c07721498cff9db67.md'),
'PERS_BREAK':('知识服务 · 天京破围战','https://gj.bpglunyang.com/home/devent/detail.html?id=1146'),
'PERS_EAST':('中国近代史 · 重振天朝的努力','https://szzy.7lue.cn/read/959eeaa96f97f3229a0a3141011f7c30/3b52332d82a64e35a9f9684a486d4c7d.md'),
'PERS_FINAL':('世界近代后期军事史 · 天京变乱后的防御作战及太平天国的失败','https://szzy.7lue.cn/read/95560a3b97ca534f56e47988052a0e6c/07abeeca0fb9ffcb60104768055b2107.md'),
'PERS_YU':('故宫学术季刊 · 同治元年的雨花台攻防战','https://theme.npm.edu.tw/Academic/Book-Content.aspx?a=2599&bid=5729&eid=0&l=1&listid=2598&type=12'),
'PERS_ENC':('中国大百科全书中国历史 · 太平天国','https://szzy.7lue.cn/read/fd49474ea4b458f2d0c9cc879fd1d534/4b0b2b62cda3a0c9f66c78079b249457.md'),
'PERS_SANHE':('中国通史 · 镇压太平天国','https://szzy.7lue.cn/read/29da71229b2ec3c409269745e15bcb8e/867d1765b943d73544c1c3b786c2c333.md'),
'PERS_Q475':('清史稿 · 卷475','https://zh.wikisource.org/zh-hans/清史稿/卷475')}
for k,(title,url) in refs.items():
 x['sources'][k]={'id':k,'title':title,'url':url,'category':'史籍' if '清史稿' in title else '研究资料','language':'classical_chinese' if '清史稿' in title else 'modern_chinese','collectionStatus':'indexed','notes':'人物参与关系补充来源，具体原文及其他事实待进一步校勘。'}
rows=[
('E003','PERS_YONG','洪秀全 杨秀清'),('E005','PERS_YONG','洪秀全 杨秀清 向荣 乌兰泰'),('E006','PERS_GUI','洪秀全 杨秀清'),
('E021 E025 E026 E027 E030','PERS_NORTH','林凤祥 李开芳'),('E027','PERS_NORTH','讷尔经额'),('E030','PERS_Q475','僧格林沁'),('E033 E039','PERS_NORTH2','林凤祥 李开芳'),('E039','PERS_NORTH2','僧格林沁'),('E040','PERS_NORTH2','胜保'),('E035 E036','PERS_NORTH3','曾立昌 陈仕保 许宗扬'),('E047 E049','PERS_Q475','僧格林沁'),('D001','PERS_Q475','林凤祥 李开芳 僧格林沁 胜保'),
('E022 E023','PERS_WEST','胡以晃 赖汉英'),('E024','PERS_WEST','赖汉英 江忠源 张芾'),('E032','PERS_LUZHOU','胡以晃 曾天养 江忠源'),('E038','PERS_Q409','塔齐布'),('E043','PERS_Q409','塔齐布'),('E044','PERS_Q409','塔齐布 罗泽南 李续宾 杨岳斌 彭玉麟'),('E045','PERS_HUKOU','石达开 胡以晃 曾国藩'),('E055','PERS_BREAK','秦日纲 陈玉成 李秀成 托明阿'),('E057','PERS_BREAK','石达开 秦日纲 向荣'),('E075','PERS_SANHE','陈玉成 李秀成 李续宾'),('E070','Q','李续宾 胡林翼'),('E068','Q','和春 张国梁'),('E160','PERS_EAST','和春 张国梁'),('E082','PERS_EAST','洪仁玕 李秀成'),('E083','PERS_EAST','李秀成 和春 张国梁'),('E084','PERS_EAST','李秀成'),('E097 E099','PERS_FINAL','曾国荃 陈玉成'),('E116','PERS_YU','曾国荃 李秀成 洪秀全'),('E121 E124','PERS_ENC','李鸿章 戈登'),('E125','PERS_ENC','李鸿章 戈登'),('E132','PERS_FINAL','曾国荃 曾国藩'),('D002','T','刘丽川')]
# E039 is specifically Lín's garrison, not Li's later station; only Lín and Seng associated.
for ids,src,names in rows:
 for id in ids.split():
  e=by[id]; ns=names.split()
  if id=='E039':ns=[n for n in ns if n!='李开芳']
  e['personNames']=list(dict.fromkeys(e['personNames']+ns));e.setdefault('personReferences',[]).append({'names':ns,'sourceId':src,'status':'pending_review'});
  if src not in e['sources']:e['sources'].append(src)
# Named direct accomplishments and personal careers from original record.
for id,names in {'R2_019':'胡林翼','E100':'曾国藩 徐寿 华蘅芳','E001':'杨秀清','E059':'韦昌辉','E099':'吴定彩','E101':'肃顺 载垣 端华','E111':'胜保','QG_006':'胡林翼','CULT_002':'','E016':'洪秀全','E046':'刘丽川','E093':'奕訢','E095':'奕訢','E128':'戈登','E132':'李秀成','E047':'林凤祥','E049':'李开芳'}.items():
 e=by[id];e['personNames']=list(dict.fromkeys(e['personNames']+names.split()))
# remove questionable inferred attribution if not direct subject
by['R2_002']['personNames']=['任熊']
# preserve prior curated spelling; display alternative name where appropriate.
for e in x['events']:
 e['personNames']=list(dict.fromkeys(e.get('personNames',[])))
(p/'events.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
(p/'person-index.json').write_text(json.dumps({'notes':'按具体人物事迹关联；不是完整传记或将帅名单。空数组表示未纳入人物志，可能尚待查证。','events':{e['id']:{'personNames':e['personNames'],'personReferences':e.get('personReferences',[])} for e in x['events']}},ensure_ascii=False,indent=2)+'\n')
print('事件',len(x['events']),'人物事件',sum(bool(e['personNames']) for e in x['events']),'人物',len({n for e in x['events'] for n in e['personNames']}))
