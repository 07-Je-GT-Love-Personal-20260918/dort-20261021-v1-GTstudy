"""Guard a structural rewrite against losing content or existing functions."""
from pathlib import Path
from bs4 import BeautifulSoup
import subprocess,re,json
root=Path(__file__).parent
old=BeautifulSoup(subprocess.check_output(['git','show','v1.6.0-20261202:dist/index.html'],cwd=root).decode('utf8'),'html.parser')
new={p.stem:BeautifulSoup(p.read_text(encoding='utf8'),'html.parser') for p in (root/'dist').glob('*.html')}
norm=lambda s:re.sub(r'\s','',s)
routes=json.loads((root/'CONTENT-PRESERVATION-v2.json').read_text(encoding='utf8'))['section_routes']
preserved=0
for page,sections in routes.items():
 for id in sections:
  before=old.find(id=id);after=new[page].find(id=id)
  assert after is not None,('missing topic',id)
  for n in before.select('p,td,li'):
   if n.find_parent(class_=lambda c:c and any(x in c.split() for x in ['recall-panel','chapter-core'])):continue
   text=norm(n.get_text())
   if text:assert text in norm(new[page].get_text()),('lost prose',id,text[:60]);preserved+=1
positive=sum(len(s.select('.doctrine')) for s in new.values())
errors=sum(len(s.select('article.error')) for s in new.values())
assert positive==59 and errors==34,(positive,errors)
for name,s in new.items():
 assert len(s.select('h1'))==1,(name,'duplicate main headings')
 assert s.select_one('#menu').get_text().strip()=='',(name,'menu must be icon only')
 assert s.select_one('#toc[inert]'),name
 assert not any(re.search(r'(?:design-v15|reading-v14|edition-v16|app\.js)',x.get('src','')) for x in s.find_all('script')),name
for name in ['apostles','nicene','athanasian','belgic','heidelberg','dort']:
 assert all(new[name].find(id=id) is not None for id in ['reading','mask','size','speak']),name
for name in ['election','redemption','conversion','perseverance']:
 assert len(new[name].select('[data-memory-mode]'))==5,name
 assert len(new[name].select('.deep-dive article'))>=5,name
flash=json.loads(new['practice'].select_one('#legacy-flashcards').get_text())
assert len(flash)==12
print(json.dumps({'preserved_prose_nodes':preserved,'articles':positive,'rejections':errors,'pages':len(new),'memory_views_per_chapter':5,'legacy_flashcards':len(flash),'reader_controls':'pass','legacy_presentation_removed':'pass'},ensure_ascii=False))
