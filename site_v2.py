"""Rebuild the GTstudy presentation around the Canons, preserving canonical text."""
from pathlib import Path
from bs4 import BeautifulSoup
from html import escape
import json, re, ast

ROOT = Path(__file__).parent
PAGES = [
 ('index','多特信经','home'), ('election','Ⅰ 拣选与弃绝','sun'),
 ('redemption','Ⅱ 基督的救赎','cross'), ('conversion','Ⅲ/Ⅳ 败坏与归正','leaf'),
 ('perseverance','Ⅴ 圣徒恒忍','shield'), ('foundations','圣经与圣约','book'),
 ('history','历史与争端','time'), ('atlas','地图与文化','map'),
 ('discernment','难点与认信对读','layers'), ('practice','记忆与实践','note'),
 ('lab','图解实验室','play'), ('essentials','核心速读','compass')]
READERS=[('apostles','使徒信经'),('nicene','尼西亚信经'),('athanasian','亚他那修信经'),('belgic','比利时信条'),('heidelberg','海德堡要理问答'),('dort','多特信经原文')]
PATHS={
 'home':'M3 11l9-8 9 8M5 10v11h5v-7h4v7h5V10',
 'sun':'M12 5v-3M12 22v-3M5 12H2M22 12h-3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8',
 'cross':'M10 3h4v6h6v4h-6v8h-4v-8H4V9h6z',
 'leaf':'M20 3C9 3 3 8 5 15s14 3 15-12zM4 21L16 9',
 'shield':'M12 2l8 4v6c0 5-8 10-8 10S4 17 4 12V6zM8 12l3 3 5-6',
 'book':'M3 4h6l3 2 3-2h6v16h-6l-3 2-3-2H3zM12 6v16',
 'time':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v6l4 2',
 'map':'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16M15 5v16',
 'layers':'M3 7l9-5 9 5-9 5zM3 12l9 5 9-5M3 17l9 5 9-5',
 'note':'M5 3h14v18H5zM8 7h8M8 11h8M8 15h5',
 'play':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM10 8l7 4-7 4z',
 'compass':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM16 8l-3 5-5 3 3-5z',
 'menu':'M4 6h16M4 12h12M4 18h16'}
def icon(n): return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+PATHS[n]+'"/></svg>'
def fragment(s):return BeautifulSoup(s,'html.parser')

def rebuild(out):
 old={p.stem:BeautifulSoup(p.read_text(encoding='utf8'),'html.parser') for p in out.glob('*.html')}
 source=old['index']
 destinations={}
 groups={
  'foundations':['vision','covenant'], 'history':['history','story'],
  'election':['head-I'], 'redemption':['head-II'],
  'conversion':['head-IIIIV'], 'perseverance':['head-V','conclusion'],
  'discernment':['architecture','difficulties','compare','library'],
  'practice':['memory','practice']}
 for slug,ids in groups.items():
  for id in ids:
   node=source.find(id=id)
   for el in [node,*node.select('[id]')]:destinations[el['id']]=slug+'.html'
 # Keep paragraph identifiers from the previous long page for local annotations.
 counts={}
 for el in source.select('main p,main li'):
  if el.select_one('p') or el.find_parent(class_=lambda c:c and any(x in c.split() for x in ['live-panel','source','notebook-list'])) or len(el.get_text().strip())<8:continue
  h=2166136261
  encoded=el.get_text().encode('utf-16-le')
  for i in range(0,len(encoded),2):
   unit=encoded[i]+(encoded[i+1]<<8)
   h=((h^unit)*16777619)&0xffffffff
  chars='0123456789abcdefghijklmnopqrstuvwxyz';n=h;value=''
  while n:value=chars[n%36]+value;n//=36
  value=value or '0';number=counts.get(value,0);counts[value]=number+1
  el['data-legacy-block']=f'read-{value}-{number}'
  section=el.find_parent('section',id=True)
  if section and section['id'] in destinations:destinations[el['data-legacy-block']]=destinations[section['id']]
 preservation={}
 def extract(ids):
  nodes=[]
  for id in ids:
   n=source.find(id=id)
   preservation[id]=len(n.select('[data-cci-text], [data-cci-error]'))
   # Repeated generated summaries are presentation, not source material.
   for duplicate in n.select('.recall-panel,.chapter-core,.eyebrow'):duplicate.decompose()
   for h in n.select('h2,h3'):
    if not h.find_parent(attrs={'data-cci-text':True}) and not h.find_parent(attrs={'data-cci-error':True}):
     h.insert(0,fragment(icon('book' if id.startswith('head-') else 'compass')))
   nodes.append(str(n))
  return ''.join(nodes)
 bodies={slug:extract(ids) for slug,ids in groups.items()}
 from dort_core_v2 import study_aid
 for slug in ['election','redemption','conversion','perseverance']:
  bodies[slug]=study_aid(slug)+bodies[slug]
 bodies['history']=HISTORY+ bodies['history']
 bodies['foundations']=FOUNDATIONS+bodies['foundations']
 bodies['discernment']=DISTINCTIONS+bodies['discernment']
 for slug in ['atlas','lab','essentials']+[x[0] for x in READERS]:
  main=old[slug].find('main')
  for n in main.select('.hero,.release-footer,.reader-menu,.stage-intro,.recall-panel'):n.decompose()
  bodies[slug]=''.join(str(n) for n in main.contents)
 # The original map workbench stays intact in its own chapter, not duplicated.
 geo=source.find(id='geography')
 if not old['atlas'].select_one('#live-map'):
  bodies['atlas']=str(geo)+bodies['atlas']
 bodies['index']=portal(source)
 flash=re.search(r'const flash=(\[.*?\]);let fi=',(out/'app.js').read_text(encoding='utf8'),re.S)
 if flash:bodies['practice']+='<script type="application/json" id="legacy-flashcards">'+json.dumps(ast.literal_eval(flash[1]),ensure_ascii=False)+'</script>'
 source_notes=str(source.find(id='sources'))
 allpages=PAGES+[(s,t,'book') for s,t in READERS]
 for slug,title,kind in allpages:
  from scripture_linker import Linker
  soup=fragment(''.join(Linker(bodies[slug]).parts))
  # Correct links formerly pointing into the monolithic index.
  for a in soup.select('a[href]'):
   href=a['href'];m=re.fullmatch(r'(?:index\.html)?#(.+)',href)
   if m and m[1] in destinations:a['href']=destinations[m[1]]+'#'+m[1]
  # Provenance belongs after the reading, not before it.
  notes=[]
  for n in soup.select('.colophon,.source-notes,.source-credit,.edition-note,.reading-note,.source'):
   if n.parent:notes.append(str(n.extract()))
  for h in soup.select('h1'):h.name='h2'
  headings=[]
  for i,h in enumerate(soup.select('h2,h3')):
   if h.find_parent(attrs={'data-cci-text':True}) or h.find_parent(attrs={'data-cci-error':True}):continue
   if not h.get('id'):h['id']=f'section-{i}'
   headings.append((h.name,h['id'],h.get_text(' ',strip=True)))
  toc='<details open><summary>本页目录</summary>';group_open=False
  for tag,id,t in headings:
   if tag=='h2':
    if group_open:toc+='</details>'
    toc+=f'<details class="toc-branch"><summary>{escape(t)}</summary><a href="#{escape(id)}">进入本节 →</a>';group_open=True
   else:toc+=f'<a class="toc-{tag}" href="#{escape(id)}">{escape(t)}</a>'
  if group_open:toc+='</details>'
  toc+='</details>'
  globalnav='<details open><summary>多特研读</summary>'+''.join(f'<a href="{s}.html"'+(' aria-current="page"' if s==slug else '')+'>'+icon(k)+t+'</a>' for s,t,k in PAGES)+'</details><details><summary>认信净读</summary>'+''.join(f'<a href="{s}.html">{t}</a>' for s,t in READERS)+'</details>'
  extras=[]
  if slug in ['atlas','lab']:
   for script in old[slug].find_all('script'):
    if not script.get('src') and not soup.find('script',id=script.get('id')):extras.append(str(script))
   extras.append('<script src="maps.js" defer></script>')
  if slug in dict(READERS):
   extras.append('<script src="reader.js" defer></script>')
   toolbar=fragment('<div class="reader-tools"><button id="mask">遮罩背诵</button><button id="size">调整字号</button><button id="speak">朗读 / 暂停</button><button onclick="print()">打印净读</button></div>')
   soup.insert(0,toolbar)
  if slug=='index':extras.append('<script type="application/json" id="legacy-routes">'+json.dumps(destinations,ensure_ascii=False)+'</script>')
  legacy=slug in groups
  # Exact text containers are untouched: these scripts only add interaction.
  html='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#f4f5f0"><title>'''+title+''' · 多特信经深度研读</title><link rel="stylesheet" href="study.css"><link rel="stylesheet" href="scripture.css"><link rel="stylesheet" href="site-v2.css"></head><body'''+(' data-annotation-page="index.html"' if legacy else '')+'''><div id="progress"></div><header class="site-header"><button id="menu" class="menu-icon" aria-label="打开目录" aria-controls="toc" aria-expanded="false">'''+icon('menu')+'''</button><nav aria-label="主要研读路线"><a href="index.html">总览</a><a href="election.html">拣选</a><a href="redemption.html">救赎</a><a href="conversion.html">归正</a><a href="perseverance.html">恒忍</a><a href="history.html">背景</a><a href="dort.html">原文</a></nav><button id="theme" aria-label="切换深浅主题">◐</button></header><button id="shade" aria-label="关闭目录" hidden></button><aside id="toc" inert><div class="toc-tools"><button id="closeMenu" aria-label="关闭目录">×</button><button data-toc-expand>全部展开</button><button data-toc-collapse>全部折叠</button></div><input id="toc-search" type="search" placeholder="查找目录" aria-label="查找目录">'''+globalnav+toc+'''</aside><main id="top"><div class="page-heading"><span class="page-symbol">'''+icon(kind)+'''</span><div><small>CANONS OF DORT / GTstudy</small><h1>'''+title+'''</h1></div></div>'''+str(soup)+'''<footer id="page-bottom"><nav><a href="index.html">研读主页</a><a href="dort.html">多特原文</a><a href="practice.html">我的学习与笔记</a></nav><details><summary>出处、版本与阅读说明</summary>'''+''.join(notes)+(source_notes if slug=='index' else '<p>解读属本站编写；六份认信文本采用 CCI 来源快照。<a href="index.html#sources">完整出处与校勘说明</a>。</p>')+'''<p>多特信经 · 20261204 · v2.0 · GTstudy。保留 v1.6 恢复版本。</p></details></footer></main><script src="site-v2.js" defer></script><script src="study-v2.js" defer></script><script src="scripture.js" defer></script>'''+''.join(extras)+'''</body></html>'''
  (out/(slug+'.html')).write_text(html,encoding='utf8')
 # Adapt the existing tested notes engine without changing its storage format.
 study=(out/'study.js').read_text(encoding='utf8').replace("page=location.pathname.split('/').pop()||'index.html'", "page=body.dataset.annotationPage||(location.pathname.split('/').pop()||'index.html')")
 study=study.replace('const id=`read-${h}-${occurrence}`','const id=el.dataset.legacyBlock||`read-${h}-${occurrence}`')
 study=study.replace('旧版自由笔记仍保留于主页','旧版自由笔记仍保留于记忆与实践页')
 (out/'study-v2.js').write_text(study,encoding='utf8')
 for name in ['site-v2.css','site-v2.js']:(out/name).write_text((ROOT/name).read_text(encoding='utf8'),encoding='utf8')
 # These earlier presentation bundles are not loaded by the new HTML shell.
 for name in ['style.css','app.js','reading-v14.css','reading-v14.js','design-v15.css','design-v15.js','edition-v16.css','edition-v16.js']:
  p=out/name
  if p.exists():p.unlink()
 (ROOT/'CONTENT-PRESERVATION-v2.json').write_text(json.dumps({'source':'v1.6.0-20261202','primary_subject':'多特信经','section_routes':groups,'canonical_panels_by_section':preservation,'pages':len(allpages)},ensure_ascii=False,indent=2),encoding='utf8')

def portal(source):
 cards=[('election','sun','01','拣选与弃绝','恩典从何而来？','18 条 · 9 项驳谬','拣选产生信心；信心不是被选的原因。'),('redemption','cross','02','基督的救赎','十架成就什么？','9 条 · 7 项驳谬','无限价值、普遍宣讲、确定果效，必须同时理解。'),('conversion','leaf','03 / 04','败坏与归正','罪人怎样相信？','17 条 · 9 项驳谬','圣灵更新人的心，使人真实、甘心地相信。'),('perseverance','shield','05','圣徒恒忍','软弱者如何到底？','15 条 · 9 项驳谬','神保守信徒，也藉悔改与蒙恩途径使他坚忍。')]
 result='<section class="opening"><div><p class="kicker">一场争端，四篇答复，一条恩典主线</p><h2>救恩从神而来，<br>使人真实地相信与生活。</h2><p>先抓住论证，再进入条文。父在基督里拣选，子成就救赎，圣灵施行更新；神保守属他的人，走向荣耀。</p><div class="opening-actions"><a class="primary" href="election.html">从第一项开始 →</a><a href="essentials.html">先读核心速读</a></div></div><div class="grace-chain" aria-label="多特四篇论证"><span>罪中的人</span><b>父的拣选</b><b>子的救赎</b><b>灵的更新</b><b>神的保守</b><span>感恩与荣耀</span></div></section><section class="study-chapters" aria-label="多特信经四大教义篇">'
 for slug,ic,num,title,q,count,core in cards:
  result+=f'<a class="chapter-card tone-{slug}" href="{slug}.html"><span class="chapter-icon">{icon(ic)}</span><small>{num} / {count}</small><h2>{title}</h2><strong>{q}</strong><p>{core}</p><span class="enter">进入逐条研读 ↗</span></a>'
 result+='</section><section class="orientation"><h2>'+icon('compass')+'怎样读，才不会失去重点？</h2><div class="three-columns"><article><span class="number">1</span><h3>先问问题</h3><p>不是先背五个标签，而是追问：罪人为何得救？十架是否实际救赎？信心从何而来？信徒怎样到底？</p></article><article><span class="number">2</span><h3>再循论证</h3><p>每篇按“处境 → 圣经根据 → 教义区分 → 牧养落点”推进；59条正面陈述与34项驳谬互相说明。</p></article><article><span class="number">3</span><h3>最后回应</h3><p>确据引向敬拜，恩典生出顺服。拒绝猜测隐藏名册，也拒绝用保守的应许纵容不信与懒惰。</p></article></div></section><section><h2>'+icon('layers')+'围绕多特展开，不让背景淹没正文</h2><div class="topic-grid">'
 for slug,title,ic,desc in [('foundations','圣经与圣约','book','从亚当到基督，分清救恩根基、领受工具与生命果子。'),('history','1618—1619 的真实争端','time','从1610年抗辩书到多特会议，区分神学争论与政治裁决。'),('atlas','地图与文化','map','河港、大学、印刷与流亡网络；概念地图与多源地理地图。'),('discernment','难点与认信对读','layers','拣选与福音、赎罪与呼召、保守与责任，逐一辨清。'),('practice','记忆与实践','note','五词记忆、七日路线、牧养情境与本地笔记。'),('lab','图解实验室','play','图解、对照与本地影片，让复杂关系一眼可见。')]:
  result+=f'<a class="topic-card" href="{slug}.html">{icon(ic)}<div><h3>{title}</h3><p>{desc}</p></div><span>↗</span></a>'
 result+='</div></section>'+str(source.find(id='article-atlas'))
 result+='<section><h2>'+icon('book')+'原文净读</h2><div class="reading-links">'+''.join(f'<a href="{s}.html">{t}<span>↗</span></a>' for s,t in READERS)+'</div></section>'
 return result

FOUNDATIONS='''<section class="core-essay"><h2>承重的三个区分</h2><div class="three-columns"><article><h3>✝ 根基：基督的义</h3><p>神接纳罪人，凭的是基督的顺服与代赎，不凭信心本身的价值，也不凭后来成圣的程度。把信心变成较轻的功德，只是换了一种自救。</p></article><article><h3>🫱 工具：领受的信心</h3><p>信心不替基督完成救赎，而是领受基督。神赐信心，人自己真实地信；恩典与人的信靠不在同一层次争夺功劳。</p></article><article><h3>🌿 果子：感恩的顺服</h3><p>善行不能补足称义，却是与基督联合所结的生命果子。多特拒绝靠行为赚取救恩，也拒绝把持续不悔改包装成确据。</p></article></div><div class="logic-ribbon"><b>在基督里的恩典</b><span>→</span><b>圣灵所赐的信心</b><span>→</span><b>真实的悔改与顺服</b></div><p>这里的箭头是恩典与回应的关系，不把所有救恩恩惠排成可分离的时间片。称义与成圣必须区分，却不可拆开。</p><h3>圣约与拣选：彼此关联，不能直接画等号</h3><p>永恒拣选说明救恩为何最终归于神；圣约的历史施行说明神如何藉应许、圣道和圣礼对待他的百姓。不能从外在领受圣礼直接推出重生，也不能用隐藏旨意抵消向听道者发出的真实呼召。教会按启示的应许牧养人，不按不可见的名册分配福音。</p><p>欧陆改革宗教会对圣约成员、应许与拣选的关系有进一步的表述差异；《多特信经》的共同边界是：救恩唯独出于恩典，福音呼召真实，神使用途径，人有责任相信悔改。</p></section>'''
HISTORY='''<section class="core-essay"><h2>为什么一份救恩文件，会成为全国会议的判词？</h2><div class="logic-ribbon"><b>1610 抗辩五条</b><span>→</span><b>教会与省权争执</b><span>→</span><b>1618—1619 国际会议</b><span>→</span><b>四篇教义答复</b></div><p>争点不是“人应不应该相信”，双方都使用信心与恩典的语言；关键是：神的拣选是否以预见信心为条件，基督之死怎样确定拯救，圣灵的工作如何使罪人相信，真实信徒能否最终失落。词汇相同，不等于因果关系相同。</p><div class="three-columns"><article><h3>🏛 教会层面</h3><p>讲坛与教导需要共同尺度。若同一告白之下对救恩根基有相反解释，教会必须公开说明何种解释符合圣经，而非仅以双方都谈“恩典”结束争论。</p></article><article><h3>⚓ 共和国层面</h3><p>荷兰各省的权力、城市治理与联省秩序，使神学争论进入公共政治。不能将会议简化为政治工具，也不能假装政治力量从未影响人员、程序和后果。</p></article><article><h3>🌍 跨地域层面</h3><p>来自若干改革宗地区的代表使讨论超越地方争议；但并非所有受邀教会都能出席。会议具有国际改革宗性质，不能等同于古代普世大公会议。</p></article></div><p><strong>必须分开：</strong>信经的教义判断要由圣经检验；奥尔登巴内费尔特在1619年被处决属于国家司法与政治事件，不能写成会议直接判他死刑。</p></section>'''
DISTINCTIONS='''<section class="core-essay"><h2>四组关系，决定有没有真正读懂多特</h2><div class="tablewrap"><table><thead><tr><th>必须一起说</th><th>为什么不能拆开</th><th>条文路径</th></tr></thead><tbody><tr><td>无条件拣选 / 真实福音呼召</td><td>永恒旨意不取消公开的应许；讲道者呼召所有听众相信，不先筛出选民。</td><td><a href="election.html#I-3">I.3</a>；<a href="conversion.html#IIIIV-8">III/IV.8</a></td></tr><tr><td>无限赎价 / 特定救赎果效</td><td>代赎的内在价值与神所定的救赎目的不是同一个问题。普遍宣讲不等于普救论。</td><td><a href="redemption.html#II-3">II.3–8</a></td></tr><tr><td>有效恩典 / 甘心相信</td><td>圣灵不是越过人的心，而是更新人的心；意志被医治，人因此真实行动。</td><td><a href="conversion.html#IIIIV-12">III/IV.12、16</a></td></tr><tr><td>神必保守 / 人须警醒</td><td>神保守的方式包括圣道、劝勉、祷告与悔改；途径属于应许的实现。</td><td><a href="perseverance.html#V-14">V.14</a></td></tr></tbody></table></div><p>读驳谬时，要准确识别其所否定的具体命题。不要把17世纪文件对某一主张的判断，未经辨别地套在每一位今天使用相似词汇的人身上。</p></section>'''
