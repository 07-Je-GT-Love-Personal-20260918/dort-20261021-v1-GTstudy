from pathlib import Path
from bs4 import BeautifulSoup
import json
def improve(out):
 for page in out.glob('*.html'):
  soup=BeautifulSoup(page.read_text(encoding='utf8'),'html.parser');main=soup.select_one('main')
  if not main:continue
  if not soup.head:
   head=soup.new_tag('head');soup.html.insert(0,head)
  footer=main.find('footer')
  if not footer:footer=soup.new_tag('footer');main.append(footer)
  moved=soup.select('.notice')
  if moved:
   d=soup.new_tag('details',attrs={'class':'edition-notes'});sm=soup.new_tag('summary');sm.string='来源与版本说明';d.append(sm)
   for n in moved:d.append(n.extract())
   footer.insert(0,d)
  # Build from this GTstudy page's own teaching, never another project's text.
  for i,sec in enumerate(list(main.select('section'))):
   if sec.get('id') in ('sources','library'):continue
   candidates=sec.select('article.doctrine,article.culture-card,.cause-grid article,.memory-hooks article')
   if not candidates:candidates=sec.select('h3')
   cards=[]
   for node in candidates[:7]:
    h=node.find(['h3','h4']) if node.name!='h3' else node
    if not h:continue
    para=node.select_one('.interpretation p') or node.find('p')
    if not para and node.name=='h3':
     nxt=node.find_next_sibling()
     if nxt:para=nxt if nxt.name=='p' else nxt.find('p')
    if not para:continue
    title=h.get_text(' ',strip=True);text=para.get_text(' ',strip=True)
    if len(text)<12:continue
    if not node.get('id'):node['id']='gt-memory-'+str(i)+'-'+str(len(cards))
    cards.append({'title':title,'text':text[:165],'target':node['id']})
   if len(cards)<2:continue
   box=soup.new_tag('div',attrs={'class':'gt-map'})
   h=soup.new_tag('h3');h.string='✦ 本节记忆地图';box.append(h)
   nav=soup.new_tag('div',attrs={'class':'gt-modes','aria-label':'记忆地图显示模式'})
   for key,label in [('map','◉ 图谱'),('flow','→ 流程'),('table','▤ 对照'),('compact','✦ 速记'),('quiz','？回忆')]:
    b=soup.new_tag('button',attrs={'type':'button','data-gt-mode':key,'aria-pressed':'false'});b.string=label;nav.append(b)
   box.append(nav);box.append(soup.new_tag('div',attrs={'class':'gt-nodes'}))
   data=soup.new_tag('script',attrs={'type':'application/json'});data.string=json.dumps(cards,ensure_ascii=False).replace('</',r'<\/');box.append(data)
   heading=sec.find(['h2','h1'],recursive=False)
   if heading:heading.insert_after(box)
  soup.head.append(soup.new_tag('link',attrs={'rel':'stylesheet','href':'reading-v14.css?v=20261202.2'}))
  soup.body.append(soup.new_tag('script',attrs={'src':'reading-v14.js?v=20261202.2','defer':''}))
  page.write_text(str(soup),encoding='utf8')
