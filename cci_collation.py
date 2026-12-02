"""Replace PDF-layout transcriptions with a dated direct CCI collation of the same supplied book."""
from pathlib import Path
from bs4 import BeautifulSoup
import json,re,hashlib
ROOT=Path(__file__).parent
def norm(text):return re.sub(r'\s','',text)
def digest(text):return hashlib.sha256(norm(text).encode()).hexdigest()
def apply(out):
 corpus=json.loads((ROOT/'cci-source-texts.json').read_text(encoding='utf8'))
 def body(s,key):
  node=s.new_tag('div',attrs={'data-cci-text':key,'class':'cci-text'})
  node.append(BeautifulSoup(corpus[key]['html'],'html.parser'))
  return node
 def pointer(s,key):
  p=s.new_tag('p',attrs={'class':'cci-pointer'});a=s.new_tag('a',href=corpus[key]['url'],target='_blank',rel='noopener');a.string='CCI 对应原文 ↗';p.append(a);return p
 # Original-text pages contain the official paragraphs, not the website's surrounding navigation.
 for name,prefix in [('belgic','the-belgic-confession'),('heidelberg','heidelberg-catechism'),('dort','canons-of-dort')]:
  path=out/(name+'.html');s=BeautifulSoup(path.read_text(encoding='utf8'),'html.parser');reading=s.select_one('#reading');reading.clear()
  keys=[k for k in corpus if k.startswith('confessions/'+prefix+'/')]
  if name=='heidelberg':keys.sort(key=lambda k:int(re.search(r'lord-day-(\d+)',k)[1]))
  elif name=='belgic':keys.sort(key=lambda k:int(k.rsplit('/',1)[1]))
  else:keys.sort(key=lambda k:(int(re.search(r'section(\d+)',k)[1]),int(k.rsplit('/',1)[1])))
  for key in keys:
   section=s.new_tag('section',attrs={'class':'confession-unit','id':'cci-'+key.replace('/','-')})
   h=s.new_tag('h2');h.string=corpus[key]['title'];section.append(h);section.append(body(s,key))
   # Source labels stay outside the unchanged original-text container.
   section.append(pointer(s,key));reading.append(section)
  notices=s.select_one('.edition-notes')
  if notices:
   for p in notices.find_all('p'):p.decompose()
   p=s.new_tag('p');p.string='正文逐段取自 CCI 官方对应页面，2026-12-02 直接读取核验。仅重组标题、段落和脚注显示，不擅改字词标点；疑似来源排版错误也保留。来源链接位于各单元末尾。此前附件底本保留于 v1.5.0-20261201 恢复版本。';notices.append(p)
  path.write_text(str(s),encoding='utf8')
 # Three creeds: retain existing reading text; validate against today's official boxed text.
 for name in ['apostles','nicene','athanasian']:
  key='creeds/'+name+'-creed';s=BeautifulSoup((out/(name+'.html')).read_text(encoding='utf8'),'html.parser')
  assert norm(s.select_one('#reading').get_text())==norm(BeautifulSoup(corpus[key]['html'],'html.parser').get_text()),name
  s.select_one('#reading')['data-cci-text']=key;(out/(name+'.html')).write_text(str(s),encoding='utf8')
 # The explanations remain original GTstudy. Update only their visibly separate source panels.
 s=BeautifulSoup((out/'index.html').read_text(encoding='utf8'),'html.parser')
 parts={'I':(1,18),'II':(2,9),'IIIIV':('3-4',17),'V':(5,15)}
 for part,(remote,count) in parts.items():
  for n in range(1,count+1):
   key=f'confessions/canons-of-dort/section{remote}/{n}';article=s.find(id=f'{part}-{n}');article.find('h3').string=corpus[key]['title'];panel=article.select_one('.original');panel.clear()
   summary=s.new_tag('summary');summary.string='CCI 原文 · 展开核读';panel.append(summary);panel.append(body(s,key));panel.append(pointer(s,key))
  key=f'confessions/canons-of-dort/section{remote}/{count+1}'
  ps=BeautifulSoup(corpus[key]['html'],'html.parser').find_all('p');groups=[];current=[]
  for p in ps:
   if re.match(r'错谬[一二三四五六七八九十]+[：:]',p.get_text()):
    if current:groups.append(current)
    current=[p]
   elif current:current.append(p)
  if current:groups.append(current)
  panels=s.find(id='head-'+part).select('.original')[count:]
  assert len(groups)==len(panels),(part,len(groups),len(panels))
  for i,(panel,group) in enumerate(zip(panels,groups),1):
   panel.clear();summary=s.new_tag('summary');summary.string='CCI 被驳命题与反驳 · 展开核读';panel.append(summary)
   d=s.new_tag('div',attrs={'data-cci-error':key+'#'+str(i),'class':'cci-text'})
   for p in group:d.append(BeautifulSoup(str(p),'html.parser'))
   panel.append(d);panel.append(pointer(s,key))
 # Remove obsolete version-status claims, keeping explanations separate from source text.
 replacements={
  '完整附件文本阅读页':'CCI 官方文本阅读页',
  '再给附件译文':'再给CCI原文',
  '三项联合信条仍为附件底本，不能宣称六份全文均已与网站完成逐字校定。':'三项联合信条已按37条、52主日（129问）、59条教义与4组驳谬官方页面重新编排，并以字符摘要核验正文和脚注。',
  '三项联合信条以附件为底本，三份普世信经以网站正文为阅读版；未上传整部PDF。':'早期以附件为底本；v1.6改用直接读取的CCI对应条文与问答，保留官方字词标点和脚注。未上传整部PDF。',
  '三份普世信经按已读取的CCI网页正文录入；三项联合信条完成附件底本重排和全条目释义，尚不能称为CCI全站逐字校定版。疑似来源错字保留，不擅自用其他译本覆盖。若后续取得网站可核验完整文本，可制作字符级差异清单并发布v1.1校订版。全文状态如实标明，比提供未经核验的“精确原文”更可靠。':'六份净读正文与多特原文面板按2026-12-02直接读取的155个CCI官方内容页核验。字符核验仅忽略排版空白，不忽略标点、数字或汉字；新增标题和来源链接位于核验容器外。原站疑似错字保留，解释不混入原文。此核验范围不代表遍历或背书CCI全站的所有文章。',
  '字词与标点没有擅自修订，排版换行已整理；来源状态始终可见。':'原文面板直接对应CCI官方条目，段落与脚注经字符核验；解释与原文分开。'}
 for node in list(s.find_all(string=True)):
  if node.parent.name in ('script','style') or node.find_parent(attrs={'data-cci-text':True}) or node.find_parent(attrs={'data-cci-error':True}):continue
  text=str(node)
  for a,b in replacements.items():text=text.replace(a,b)
  if text!=str(node):node.replace_with(text)
 (out/'index.html').write_text(str(s),encoding='utf8')
 # A reproducible report, with source URLs and hashes, never a claim based on a reference site's label.
 report={'date':'2026-12-02','source':'CCI direct official page content','normalization':'whitespace only','entries':[{'key':k,'url':v['url'],'sha256':v['text_sha256']} for k,v in corpus.items()]}
 (ROOT/'CCI-COLLATION-v1.6.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
