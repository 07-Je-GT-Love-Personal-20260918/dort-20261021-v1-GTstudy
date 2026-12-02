from pathlib import Path
from bs4 import BeautifulSoup
import json,re,hashlib
root=Path(__file__).parent
corpus=json.loads((root/'cci-source-texts.json').read_text(encoding='utf8'))
def canonical(text):return re.sub(r'\s','',text)
def digest(text):return hashlib.sha256(canonical(text).encode()).hexdigest()
seen=set();copies=0;errors=0
for page in (root/'dist').glob('*.html'):
 soup=BeautifulSoup(page.read_text(encoding='utf8'),'html.parser')
 for node in soup.select('[data-cci-text]'):
  key=node['data-cci-text'];assert key in corpus,(page.name,key)
  assert digest(node.get_text())==corpus[key]['text_sha256'],('CCI text drift',page.name,key)
  seen.add(key);copies+=1
 for node in soup.select('[data-cci-error]'):
  key,index=node['data-cci-error'].rsplit('#',1)
  ps=BeautifulSoup(corpus[key]['html'],'html.parser').find_all('p');groups=[];current=[]
  for p in ps:
   if re.match(r'错谬[一二三四五六七八九十]+[：:]',p.get_text()):
    if current:groups.append(current)
    current=[p]
   elif current:current.append(p)
  if current:groups.append(current)
  expected=''.join(p.get_text() for p in groups[int(index)-1])
  assert canonical(node.get_text())==canonical(expected),('CCI rejection drift',key,index)
  errors+=1
assert seen==set(corpus),('Missing source entries',set(corpus)-seen)
assert len(seen)==155 and errors==34
pages={n:BeautifulSoup((root/'dist'/n).read_text(encoding='utf8'),'html.parser') for n in ['index.html','belgic.html','heidelberg.html','dort.html']}
assert len(pages['index.html'].select('.article-tiles a'))==59
assert len(pages['belgic.html'].select('[data-cci-text]'))==37
assert len(pages['heidelberg.html'].select('[data-cci-text]'))==52
assert len(pages['heidelberg.html'].select('.cci-text h4'))==129
assert len(pages['dort.html'].select('[data-cci-text]'))==63
print(json.dumps({'official_source_entries':len(seen),'matching_containers':copies,'matching_rejection_panels':errors,'article_atlas':59,'catechism_questions':129,'normalization':'whitespace only'},ensure_ascii=False))
