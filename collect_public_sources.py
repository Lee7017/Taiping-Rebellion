"""Optional Mac proxy-assisted acquisition; never marks downloaded text verified/full.
Usage: python3 collect_public_sources.py --proxy http://127.0.0.1:7890 --input events.json
Output: collected-sources/ (original HTML and staged importable JSON).
"""
import argparse, hashlib, json, re, subprocess, time, unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.stack=[]; self.inside=False; self.rootdepth=0; self.pdepth=None; self.buffer=[]; self.paragraphs=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs); void=tag in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
        classes=attrs.get('class','').split(); ignored=tag in {'script','style','sup','table','nav'} or any(c in {'mw-editsection','reference','navbox','noprint'} for c in classes)
        if not void: self.stack.append((tag,ignored)); self.skip+=int(ignored)
        if not self.inside and 'mw-parser-output' in classes and not void: self.inside=True;self.rootdepth=len(self.stack)
        if self.inside and tag=='p' and self.pdepth is None and not self.skip: self.pdepth=len(self.stack);self.buffer=[]
        if self.pdepth is not None and tag=='br' and not self.skip:self.buffer.append('\n')
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        positions=[i for i,x in enumerate(self.stack) if x[0]==tag]
        if not positions:return
        i=positions[-1];depth=i+1
        if self.pdepth is not None and depth<=self.pdepth:
            txt=re.sub(r'[\t\r\f ]+',' ',''.join(self.buffer)).strip()
            if txt:self.paragraphs.append(txt)
            self.pdepth=None;self.buffer=[]
        if self.inside and depth<=self.rootdepth:self.inside=False
        self.skip-=sum(x[1] for x in self.stack[i:]);del self.stack[i:]
    def handle_data(self,txt):
        if self.inside and self.pdepth is not None and not self.skip:self.buffer.append(txt)

def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
def main():
    ap=argparse.ArgumentParser(description='批量获取公共领域历史原著网页，整理为待核对段落；保留原网页。')
    ap.add_argument('--proxy',default='http://127.0.0.1:7890');ap.add_argument('--input',default='events.json');ap.add_argument('--output',default='collected-sources');ap.add_argument('--only',nargs='*',help='只获取指定史料 ID，例如 book-qing book-jishi LAND_ORIG');ap.add_argument('--refresh',action='store_true',help='重新下载已有网页');args=ap.parse_args()
    db=json.loads(Path(args.input).read_text(encoding='utf-8'));out=Path(args.output);out.mkdir(parents=True,exist_ok=True);dout={};pout={};report=[]
    allowed={'史籍','制度文献','条约','笔记史料'}
    if db.get('schemaVersion')!=6:raise ValueError('仅支持当前数据库格式')
    targets={}
    for did,doc in db['documents'].items():
        if args.only and did not in args.only:continue
        if doc['category'] not in allowed or '公共领域' not in doc['rights']:continue
        candidates=[(p['chapter'],p['url']) for p in db['passages'].values() if p['documentId']==did and p['url']]
        if not candidates and doc['url']:candidates=[('正文',doc['url'])]
        for chapter,url in candidates:
            parsed=urlparse(url)
            if parsed.scheme=='https' and parsed.hostname=='zh.wikisource.org':
                targets[(did,chapter,url)]=doc
    for (did,chapter,url),document in targets.items():
        sid='web-'+hashlib.sha256((did+'\n'+chapter+'\n'+url).encode()).hexdigest()[:20]
        path=out/(sid+'.html');print('获取',did,document['title'],chapter,flush=True)
        try:
            if not path.exists() or args.refresh:
                tmp=path.with_suffix('.tmp');cmd=['curl','--fail','--location','--connect-timeout','15','--max-time','120','--retry','1','--user-agent','ShanheAtlasHistoricalResearch/3.0 (local personal archive)','--proxy',args.proxy,url,'-o',str(tmp)]
                subprocess.run(cmd,check=True);tmp.replace(path);time.sleep(1)
            parser=Paragraphs();parser.feed(path.read_text(encoding='utf-8'));texts=parser.paragraphs
            if not texts:raise ValueError('未识别正文段落，请检查保存的 HTML，不能自动标记全文。')
            existing={norm(p['originalText']) for p in db['passages'].values() if p['documentId']==did and p['chapter']==chapter and p['url']==url};n=0
            for i,text in enumerate(texts,1):
                key=norm(text)
                if not key or key in existing:continue
                pid=sid+'-web-'+hashlib.sha256(key.encode()).hexdigest()[:20];existing.add(key)
                pout[pid]={'id':pid,'documentId':did,'chapter':chapter,'url':url,'locator':f'网页正文候选段落 {i}（待校对）','originalText':text,'modernChinese':None,'notes':'自动提取自来源 URL；可能含网页说明、校注或转录错误，须人工核对原文、权利与段落定位后再引用。'};n+=1
            if n:dout[did]=document
            report.append({'id':sid,'paragraphs':len(texts),'new':n,'status':'pending_review'})
        except Exception as e:report.append({'id':sid,'status':'failed','reason':str(e)});print('失败',sid,e,flush=True)
    (out/'source-library-staged.json').write_text(json.dumps({'schemaVersion':6,'documents':dout,'passages':pout},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (out/'collection-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'已整理 {len(pout)} 个候选段落，原文及译文均需核对；输出：{out.resolve()}')
if __name__=='__main__':main()
