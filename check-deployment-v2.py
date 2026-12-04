"""Anonymous public deployment verification; never reads credentials."""
from pathlib import Path
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,sys
root=Path(__file__).parent
bases={
 'GitHub Pages':'https://07-je-gt-love-personal-20260918.github.io/dort-20261021-v1-GTstudy/',
 'Surge':'https://dort-20261204-v2-0-gtstudy.surge.sh/',
 'Vercel':'https://dort-20261204-v2-0-gtstudy.vercel.app/'}
files=sorted(p.name for p in (root/'dist').glob('*.html'))+['site-v2.css','site-v2.js','study-v2.js','study.css','scripture.css','scripture.js','maps.js','reader.js','dort-film.mp4']
def digest(b,name):
 if not name.endswith('.mp4'):b=b.replace(b'\r\n',b'\n')
 return hashlib.sha256(b).hexdigest()
def check(task):
 platform,base,name=task
 try:
  with urlopen(Request(base+name,headers={'User-Agent':'GTstudy-deployment-check/2.0'}),timeout=30) as r:
   content=r.read();status=r.status
  expected=digest((root/'dist'/name).read_bytes(),name);actual=digest(content,name)
  return {'platform':platform,'file':name,'status':status,'matches':expected==actual,'sha256':actual}
 except Exception as e:return {'platform':platform,'file':name,'error':str(e),'matches':False}
previous=root/'DEPLOYMENT-CHECK-v2.0.json'
if '--retry-failed' in sys.argv and previous.exists():
 rows=json.loads(previous.read_text(encoding='utf8'))['results']
 for i,row in enumerate(rows):
  if not row['matches']:rows[i]=check((row['platform'],bases[row['platform']],row['file']))
else:
 with ThreadPoolExecutor(max_workers=8) as pool:rows=list(pool.map(check,[(p,b,f) for p,b in bases.items() for f in files]))
report={'version':'2.0.0','date':'2026-12-04','authentication':'none','line_endings':'CRLF normalized to LF; no other normalization','checks':len(rows),'passed':sum(r['matches'] for r in rows),'sites':bases,'results':rows}
(root/'DEPLOYMENT-CHECK-v2.0.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'checks':len(rows),'passed':report['passed'],'failures':[r for r in rows if not r['matches']]},ensure_ascii=False))
raise SystemExit(0 if report['checks']==report['passed'] else 1)
