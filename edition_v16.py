"""GTstudy's own study architecture. Reference sites inform patterns, not copied prose."""
from pathlib import Path
from bs4 import BeautifulSoup, Doctype
from html import escape
import json,re

ROOT=Path(__file__).parent
CHAPTERS=[
 ('I','拣选与弃绝','源头','#b27a21',[(1,6,'共同罪境与白白施恩'),(7,11,'拣选的性质与根基'),(12,18,'确据、教导与敬畏')],
  '神为什么拯救罪人？','起点是共同的罪责，中心是在基督里的拣选，落点是谦卑的确据。',
  '拣选产生信心；它不是神对人预先表现的奖赏。','不要从隐藏旨意推测某个人被弃绝。忧伤寻求者应当转向公开的福音应许。','弗1:3–14；罗9:10–24','比利时16条；海德堡1、54问'),
 ('II','基督之死与救赎','成就','#bc5961',[(1,4,'公义要求与无限价值'),(5,7,'普世宣讲与不同回应'),(8,9,'有效救赎与圣约成全')],
  '十字架实际成就了什么？','先辨赎罪的必要与价值，再辨福音宣讲的范围，最后辨救赎的确定果效。',
  '祭物价值无限，福音向万民传扬；神藉基督确实救赎属他的人。','不能把救赎的特定果效说成基督的血不够；也不能把普遍邀请说成人人已经称义。','约10:11–30；来9:11–15','比利时20–23条；海德堡37、40、60问'),
 ('IIIIV','败坏与归正','施行','#397c9c',[(1,5,'受造、堕落与自救无能'),(6,10,'福音呼召与恩典的区别'),(11,16,'重生、信心与意志更新'),(17,17,'圣灵藉途径施行恩典')],
  '死人怎样真正相信？','人的问题深入意志与心；圣灵更新人，使人甘心信靠基督，并使用圣道召聚教会。',
  '信心由神所赐，却是人自己真实的信靠；恩典更新行动者，没有替代行动者。','不要把人说成没有选择的木石，也不要把重生缩成知识、情绪或外在行为的改善。','结36:25–27；弗2:1–10；腓2:12–13','比利时14、22、24条；海德堡8、21、65问'),
 ('V','圣徒恒忍','终局','#3b8a73',[(1,3,'仍有残罪，需要保守'),(4,8,'严重跌倒与真实恢复'),(9,13,'确据的根据、强弱与果效'),(14,15,'蒙恩途径与最终颂赞')],
  '软弱者怎样走到终点？','先承认争战和跌倒，再看神如何恢复，最后理解确据与蒙恩途径的关系。',
  '神的保守产生人的坚忍，也包括使跌倒者悔改归回。','不能用一次经历担保持续的不信；也不能把一时缺乏强烈确据直接等同于没有救恩。','约10:27–30；罗8:31–39；彼前1:3–9','比利时24条；海德堡1、54、64问')]

ICONS={
 'book':'M4 4h7l1 2 1-2h7v16h-7l-1 1-1-1H4zM12 6v15M7 8h2M15 8h2M7 12h2M15 12h2',
 'compass':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM16 8l-3 5-5 3 3-5z',
 'map':'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2zM9 3v16M15 5v16',
 'layers':'M3 7l9-5 9 5-9 5zM3 12l9 5 9-5M3 17l9 5 9-5',
 'leaf':'M20 3C9 3 3 8 5 15s14 3 15-12zM4 21L16 9',
 'time':'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v6l4 2',
 'cross':'M10 3h4v6h6v4h-6v8h-4v-8H4V9h6z',
 'shield':'M12 2l8 4v6c0 5-8 10-8 10S4 17 4 12V6zM8 12l3 3 5-6',
 'tree':'M12 3v18M12 7H5V3M12 7h7V3M12 15H5v6M12 15h7v6',
 'note':'M5 3h14v18H5zM8 7h8M8 11h8M8 15h5'}
def icon(name):return '<svg class="study-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="'+ICONS[name]+'"/></svg>'
def fragment(s):return BeautifulSoup(s,'html.parser')
def source_link(url,label='CCI 原文 ↗'):return '<a class="source-link" href="'+url+'" target="_blank" rel="noopener">'+label+'</a>'
def intro(ch):
 key,title,word,color,groups,q,overview,claim,caution,refs,connections=ch
 ranges=''.join(f'<a href="#{key}-{a}"><small>{a}'+(f'–{b}' if a!=b else '')+f'条</small>{escape(t)}</a>' for a,b,t in groups)
 return f'''<div class="chapter-overview" style="--chapter:{color}"><div class="chapter-question">{icon('compass')}<div><small>本篇追问</small><strong>{q}</strong></div></div><p>{overview}</p><div class="argument-steps">{ranges}</div><div class="core-distinction"><p><span class="meaning-label">核心</span><strong>{claim}</strong></p><p><span class="meaning-label warning">边界</span>{caution}</p></div><p class="chapter-links">经文：{refs}<br>认信对照：{connections}</p></div>'''

def article_atlas(soup):
 out=['<section id="article-atlas" class="article-atlas"><div class="section-heading"><span class="eyebrow">THE DOCTRINE AT A GLANCE</span><h2>59 条文，一眼找到位置</h2><p>按论证顺序读，也可点编号直接进入。颜色分别标记源头、成就、施行与终局。</p></div><div class="atlas-chapters">']
 for ch in CHAPTERS:
  key,title,word,color,groups,*_=ch
  out.append(f'<div class="atlas-chapter" style="--chapter:{color}"><h3><span>{key.replace("IIIIV","III / IV")}</span>{title}<small>{word}</small></h3>')
  for start,end,label in groups:
   out.append(f'<div class="atlas-range"><p>{label}</p><div class="article-tiles">')
   for n in range(start,end+1):
    art=soup.find(id=f'{key}-{n}');h=art.find('h3').get_text(' ',strip=True);short=re.sub(r'^第[一二三四五六七八九十]+条\s*','',h)
    out.append(f'<a href="#{key}-{n}" title="{escape(h)}"><b>{n:02}</b><span>{escape(short)}</span></a>')
   out.append('</div></div>')
  out.append('</div>')
 out.append('</div><p class="atlas-foot">四篇合计 59 条正面教义，另有 34 项驳谬。完整理解须同时读两面，不能只背五个标签。</p></section>')
 return ''.join(out)

def tree(soup,page):
 if page=='index.html':
  phases=[('圣经全局',['vision','covenant']),('历史与文化',['history','geography','story']),('多特逐条',['article-atlas','architecture','head-I','head-II','head-IIIIV','head-V','conclusion']),('辨析与对读',['difficulties','compare','library']),('记忆与生活',['memory','practice']),('来源与校勘',['sources'])]
 else:phases=[('本页研读',[s.get('id') for s in soup.select('main section[id]')])]
 html=[]
 for label,ids in phases:
  rows=[]
  for sid in ids:
   sec=soup.find(id=sid)
   if not sec:continue
   h=sec.find(['h2','h1']);title=h.get_text(' ',strip=True) if h else sid
   children=[]
   for i,sub in enumerate(sec.select('h3,h4')):
    if sub.find_parent(class_=['gt-map','recall-panel','chapter-overview','atlas-chapter']):continue
    target=sub.find_parent(class_='doctrine') or sub
    if not target.get('id'):target['id']=f'guide-{sid}-{i}'
    children.append(f'<a class="guide-leaf" href="#{target["id"]}">{escape(sub.get_text(" ",strip=True))}</a>')
   if children:
    rows.append(f'<details class="guide-section" data-depth="3"><summary><a href="#{sid}">{escape(title)}</a></summary><div>{"".join(children)}</div></details>')
   else:rows.append(f'<a class="guide-section-link" href="#{sid}">{escape(title)}</a>')
  if rows:html.append(f'<details class="guide-phase" open data-depth="2"><summary>{escape(label)}</summary><div>{"".join(rows)}</div></details>')
 if not html:
  reading=soup.select_one('#reading')
  if reading:
   # Real paragraphs remain intact; give long original-text readers their own paragraph headings.
   for i,p in enumerate(reading.select('h2,h3,h4')):
    if not p.get('id'):p['id']='original-'+str(i)
    html.append(f'<a class="guide-leaf" href="#{p["id"]}">{escape(p.get_text(" ",strip=True))}</a>')
   if not html:html=['<a href="#reading">正文 · 净读与背诵</a>']
 return '<aside id="study-guide" aria-label="分级研读目录"><div class="guide-heading"><strong>'+icon('tree')+'研读目录</strong><button id="guide-close" aria-label="隐藏研读目录">×</button></div><div class="guide-controls" aria-label="目录展开层级"><button data-depth="1">一级</button><button data-depth="2" aria-pressed="true">二级</button><button data-depth="3">全部</button></div><label class="guide-search"><span>筛选目录</span><input type="search" id="guide-query" placeholder="输入标题或条文关键词"></label><nav>'+''.join(html)+'</nav><a class="guide-next" href="essentials.html">'+icon('compass')+'读懂多特的六个关键</a></aside><div id="guide-shade" hidden></div>'

ESSENTIALS='''<div class="essentials-hero"><span class="eyebrow">READ THE RELATIONSHIPS · NOT JUST THE LABELS</span><h1>读懂多特的六个关键</h1><p>先把关系连起来，再让条文落到真实的人身上。</p><div class="three-keys"><p><b>一个中心</b>在基督里白白施恩</p><p><b>四个环节</b>源头 · 成就 · 施行 · 保守</p><p><b>一个目的</b>神得荣耀，教会得安慰</p></div></div>
<section id="whole-story"><span class="eyebrow">01 / THE WHOLE STORY</span><h2>先看整本圣经，多特才有位置</h2><p class="lead">救恩不是神临时修补一个失败的工程。创造的美善、人的背约、神的应许、基督的成全与万有的更新，共同说明：<strong class="key-definition">恩典使罪人归回创造主，并在基督里成为圣洁的子民。</strong></p><div class="salvation-ribbon"><a href="#bible-creation">创造与背约</a><a href="#bible-promise">应许与预备</a><a href="#bible-christ">基督成全</a><a href="#bible-spirit">圣灵施行</a><a href="#bible-glory">新创造</a></div><div class="tablewrap"><table><thead><tr><th>救赎历史位置</th><th>圣经推进了什么</th><th>怎样帮助读多特</th></tr></thead><tbody><tr id="bible-creation"><th>创造 → 堕落<br>伊甸 · 创1–3；罗5:12–21</th><td>人受造美善，却在亚当里犯罪；死亡既有罪责，也有败坏。</td><td>I.1 与 III/IV.1–3：恩典首先面对真实罪人，不从人的中立能力起步。</td></tr><tr id="bible-promise"><th>应许 → 以色列<br>迦南、埃及、西奈 · 创12；出12；耶31:31–34</th><td>神召聚一族，预备后裔、中保、祭物与新心的应许；旧约信徒也靠将来的基督得救。</td><td>I.8 与 II.9：旧新约的蒙恩者同在基督里，不是两套得救方法。</td></tr><tr id="bible-christ"><th>道成肉身 → 十架复活<br>犹太与加利利 · 约1:14；路22:20；来9:11–15</th><td>圣子真实取了人性；中保一次献上自己，满足公义并坚立新约。</td><td>II.3–4、8：代赎的无限价值来自救主是谁，救赎的有效性来自他实际做成什么。</td></tr><tr id="bible-spirit"><th>五旬节 → 万国教会<br>耶路撒冷直到地极 · 徒2；弗2:1–22</th><td>复活的主赐圣灵，藉福音使人活，并把原来隔绝的人连成一个身体。</td><td>III/IV.6、11–17：圣灵更新与福音传讲同属神的工作，不能把主权恩典变成停止宣教的理由。</td></tr><tr id="bible-glory"><th>坚忍 → 新创造<br>列国与新耶路撒冷 · 彼前1:3–9；启21–22</th><td>信徒在试炼中蒙保守，盼望复活、审判与神永远同住。</td><td>V.3、8、14–15：终点不是抽象的安全感，而是在敬拜与圣洁中抵达荣耀。</td></tr></tbody></table></div><p class="key-takeaway">记忆：<b>创造给目标，堕落显困境，应许指中保，基督成救赎，圣灵赐生命，荣耀是终局。</b></p></section>
<section id="three-contexts"><span class="eyebrow">02 / THREE CONTEXTS</span><h2>同一段教义，要放进三个上下文</h2><div class="context-switch" role="group" aria-label="选择解读角度"><button aria-pressed="true" data-context="scripture">经文上下文</button><button aria-pressed="false" data-context="history">历史争端</button><button aria-pressed="false" data-context="pastoral">牧养对象</button></div><div class="context-panel" data-context-panel="scripture"><h3>先问经文在说什么，再问它支持什么命题</h3><p>罗9 不能从罗9–11 的以色列与外邦人问题中拔出；弗1 的拣选，要连着弗2 的新生命与新人类读。文学体裁、段落论证和救赎历史位置，使经文不沦为附在口号后的号码。</p><p><b>操练：</b>读弗1:3–14，分别找出父的定旨、子的救赎、圣灵的印记，最后圈出反复出现的颂赞目的。</p></div><div class="context-panel" data-context-panel="history" hidden><h3>1610 年的五点争端，为何需要 1618–1619 年的裁决？</h3><p>问题在于神的恩典与人的信心之间的因果：神是否因预见信而拣选？十架是否只提供可能性？更新是否最终取决于人自己？真正的信徒会否最终灭亡？多特以正面陈述和驳谬逐项回答。</p><p><b>辨别：</b>1610 年第五点仍保留进一步研究的表述。不可把后续争论中的每种主张都倒写为阿米念本人或最初五点的原话。</p></div><div class="context-panel" data-context-panel="pastoral" hidden><h3>同一句“神保守”，怎样对不同的人说？</h3><p>对忧伤、寻求基督的人，应把他带回福音应许；对以恩典为犯罪借口的人，要发出悔改的警告；对跌倒而认罪的人，要同时说明罪的严重与中保的代求。I.16 与 V.4–7 不能互相替代。</p><p><b>检验：</b>正确教义应当使人更敬虔、谦卑和爱人，而不是更善于揣测他人的永恒结局。</p></div></section>
<section id="covenant-logic"><span class="eyebrow">03 / COVENANT & FAITH</span><h2>根基、工具与果子，不能换位置</h2><p>圣约说明神怎样在历史里与子民相交。恩典不是取消真实的应许、命令和警告；恩典使人领受基督，并真实回应神。<span class="key-definition">信心不是代替好行为的新功德，顺服也不是购买救恩的价钱。</span></p><div class="logic-triad"><article><small>根基</small><h3>基督的义与代赎</h3><p>称义的根据在中保的工作，不在我信得够好或感觉够强。</p><a href="belgic.html">比利时22–23条 ↗</a></article><article><small>工具</small><h3>圣灵所赐的信心</h3><p>信心领受基督；神赐信心，信徒也是真实相信的人。</p><a href="index.html#IIIIV-14">多特 III/IV.14 ↗</a></article><article><small>果子</small><h3>感恩的顺服</h3><p>真信心不会长期毫无果子；善行见证新生命，却不成为称义资本。</p><a href="heidelberg.html">海德堡60–64问 ↗</a></article></div><div class="core-distinction"><p><span class="meaning-label">同一救恩</span>旧约与新约同靠基督；II.8 说明他的血坚立新约，I.8 说明蒙选者同在一个救恩旨意之下。</p><p><span class="meaning-label warning">必要边界</span>受洗与在约的历史施行中，不自动等于每个人已经重生。I.17 安慰敬虔父母关于早逝儿女，不能无限扩大为所有人的得救宣告。</p></div><p>欧陆改革宗各宗派共享三项联合信条，对圣约成员、应许与拣选的关系仍有表述差异。学习先抓共同认信；谈到后续争论，应说明具体宗派与论证，避免把一种解释冒称所有欧陆教会的唯一声音。</p></section>
<section id="history-logic"><span class="eyebrow">04 / HISTORY, GEOGRAPHY & CULTURE</span><h2>地点解释处境，圣经检验教义</h2><div class="history-chain"><article><small>1561 · 尼德兰南部</small><h3>受逼迫者公开认信</h3><p>《比利时信条》向社会说明教会相信什么，也说明改革宗信徒并非任意破坏秩序的群体。</p></article><article><small>1563 · 海德堡</small><h3>领邦教会持续教导</h3><p>家庭、学校与讲台需要可传承的教理；安慰、罪、拯救、感恩因此形成学习的顺序。</p></article><article><small>1603–1610 · 莱顿</small><h3>大学争论进入教会</h3><p>关于预定与恩典的争议，经教授、牧者、印刷和抗辩文扩散；问题开始要求共同裁断。</p></article><article><small>1618–1619 · 多德雷赫特</small><h3>跨国代表逐项审理</h3><p>河港、会所和拉丁语支持国际议事；政治与教会制度相互交织，但教义仍须由圣经论证。</p></article></div><div class="tablewrap"><table><thead><tr><th>区域特征</th><th>它帮助解释什么</th><th>它不能证明什么</th></tr></thead><tbody><tr><th>尼德兰河港与贸易网络</th><td>流亡者、书籍与代表怎样跨城流动；当地教会为何需要接待与认信证明。</td><td>交通便利不等于某教义必定为真。</td></tr><tr><th>德意志领邦、学校与教理教育</th><td>为何需要全年可教、家庭可学的问答形式。</td><td>君主支持不构成教义权威。</td></tr><tr><th>大学、印刷与公开辩论</th><td>学术争议如何成为牧养和教会治理问题。</td><td>不能把每位抗辩派成员压成相同的命题。</td></tr><tr><th>休战年代的共和国政治</th><td>宗教分歧为何与省权、军事权及结盟相互牵连。</td><td>1619 年海牙的政治处决不是多特大会下达的刑事命令。</td></tr></tbody></table></div><a class="button" href="atlas.html">进入地点、地图与史料 →</a></section>
<section id="six-documents"><span class="eyebrow">05 / ONE FAITH, DIFFERENT TASKS</span><h2>六份文本为什么不能互相替代？</h2><p>三大普世信经辨认我们所信的神与基督；三项联合信条把这信仰展开为共同告白、长期教导与特定争端的裁决。<b>体裁不同，任务不同；共同服从圣经。</b></p><div class="tablewrap"><table><thead><tr><th>文本</th><th>历史位置与主要问题</th><th>教会怎样使用</th></tr></thead><tbody><tr><th><a href="apostles.html">使徒信经</a></th><td>由早期洗礼认信逐渐形成；围绕父、子、圣灵概述救恩事实。</td><td>入门认信与背诵骨架。并非十二使徒各写一句的史实。</td></tr><tr><th><a href="nicene.html">尼西亚信经</a></th><td>325 年尼西亚与381 年君士坦丁堡的教义背景；守护子的真神性与三一信仰。</td><td>辨认所敬拜的救主。现用西方文本的“和子”不可倒写为325 年原文。</td></tr><tr><th><a href="athanasian.html">亚他那修信经</a></th><td>西方拉丁传统，约第五至第六世纪形成，作者不详；阐明三一与基督二性。</td><td>学习“不混淆位格、不分割本质”与一位基督的神人二性，不冒称亚他那修亲笔。</td></tr><tr><th><a href="belgic.html">比利时信条</a></th><td>1561 年，尼德兰南部的逼迫处境；完整说明共同信仰与教会生活。</td><td>全面告白：启示、神、人、基督、救恩、教会、圣礼与末世。</td></tr><tr><th><a href="heidelberg.html">海德堡要理问答</a></th><td>1563 年，海德堡的教理教育；罪与愁苦、拯救、感恩围绕唯一安慰展开。</td><td>129 问、52 主日的教会与家庭长期教导。</td></tr><tr><th><a href="dort.html">多特信经</a></th><td>1618–1619 年，多德雷赫特；回应五项教义争端。</td><td>59 条教义与34 项驳谬，精确辨明恩典的来源、成就、施行和保守。</td></tr></tbody></table></div><p class="key-takeaway">记忆：<b>普世信经定语法，比利时作告白，海德堡来教导，多特把争点辨清。</b></p></section>
<section id="pastoral-practice"><span class="eyebrow">06 / UNDERSTAND, RECALL, LIVE</span><h2>从会背，走向会分辨、会安慰</h2><div class="pastoral-case"><h3>情境：一位认罪的信徒因软弱而惧怕</h3><p>他说：“我又跌倒了，是否证明神已经弃绝我？”先选回应，再看理由。</p><div class="case-options"><button data-answer="false">先从他的情绪判断永恒结局</button><button data-answer="true">严肃对待罪，带他归向基督与悔改</button><button data-answer="false">既有保守，便不必再谈罪</button></div><p id="case-feedback" role="status" aria-live="polite">选择后会显示对应条文。</p></div><div class="recall-three"><article><h3>60 秒复述</h3><p>不看正文，解释“为何信心是拣选的果子，而不是拣选的功德条件”。</p><details><summary>核对思路</summary><p>回到 I.7–9：神在基督里拣选人，并赐下信心、圣洁与通向荣耀的道路。人因信领受基督，信心却不是神欠他拯救的理由。</p></details></article><article><h3>一段经文</h3><p>读弗2:1–10，找出“从前”“然而”“本乎”“为要”之间的论证。</p><details><summary>核对思路</summary><p>从前死在罪中；然而神使人与基督同活；救恩本乎恩、藉着信；为要行神所预备的善行。根基、工具、果子各有位置。</p></details></article><article><h3>一个行动</h3><p>为一个尚未信主的人祷告，并清楚地向他介绍基督。</p><details><summary>为何与多特相连</summary><p>I.3、II.5、III/IV.17 把主权恩典与宣讲途径连在一起。预定的教义应推动宣教、听道与代求。</p></details></article></div></section>'''

def enhance(out):
 from cci_collation import apply as apply_cci
 apply_cci(out)
 base=BeautifulSoup((out/'index.html').read_text(encoding='utf8'),'html.parser')
 new=BeautifulSoup('<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>读懂多特的六个关键 · GTstudy</title></head><body class="edition-v15 essentials-page"><main id="top">'+ESSENTIALS+'<footer><details class="edition-notes"><summary>来源、方法与版本说明</summary><p>本页为原创解释，不是信条原文。经文为阅读出处，点击可查看和合本修订版章节。条文关系按三项联合信条组织；历史节点与文化区分参照原图谱所列史料。三大普世信经的历史形成须区别于现用文本形态。</p><p><a href="https://canrc.org/canons-of-dort">CanRC 多特全文</a> · <a href="https://ccifellowship.org/books/book-of-praise">CCI 敬拜手册</a> · <a href="atlas.html">历史史料与地图</a> · <a href="index.html#sources">全站来源说明</a></p><p>2026-12-02 · 多特信经-v1.6-GTstudy。参考站用于研究信息架构与阅读工具，本文没有复制其神学正文。</p></details></footer></main></body></html>','html.parser')
 for link in base.head.select('link[rel=stylesheet]'):new.head.append(fragment(str(link)))
 new.body.insert(0,fragment(str(base.select_one('.topbar'))))
 for script in ['scripture.js','study.js','reading-v14.js','design-v15.js']:
  node=new.new_tag('script',src=script+'?v=20261202.1',defer='');new.body.append(node)
 (out/'essentials.html').write_text(str(new),encoding='utf8')
 for page in out.glob('*.html'):
  s=BeautifulSoup(page.read_text(encoding='utf8'),'html.parser')
  if page.name=='index.html':
   arch=s.find(id='architecture');arch.insert_before(fragment(article_atlas(s)))
   for ch in CHAPTERS:
    sec=s.find(id='head-'+ch[0]);h=sec.find('h2');h.insert_after(fragment(intro(ch)))
    for start,end,label in ch[4]:
     art=s.find(id=f'{ch[0]}-{start}');art.insert_before(fragment(f'<div class="argument-divider"><span>{ch[0].replace("IIIIV","III / IV")}.{start}'+(f'–{end}' if end!=start else '')+f'</span><h3>{label}</h3></div>'))
   path=s.select_one('.learning-path')
   if path:path.insert_before(fragment('<div class="start-options"><a href="essentials.html">'+icon('compass')+'初读：六个关键</a><a href="#article-atlas">'+icon('layers')+'查阅：59 条文图谱</a><a href="atlas.html">'+icon('map')+'背景：历史与文化</a><a href="#memory">'+icon('leaf')+'复习：记忆与应用</a></div>'))
  if page.name=='index.html':
   sources=s.find(id='sources')
   for node in list(s.select('#library .note,#library .notice,#architecture>p,#conclusion>p')):
    text=node.get_text(' ',strip=True)
    if text.startswith(('版本校勘说明','下面各条','附件的多特部分')) and sources:sources.append(node.extract())
  main=s.select_one('main')
  if main:
   main.append(fragment('<div class="release-footer">多特信经 · GTstudy v1.6 · 2026-12-02 <a href="essentials.html">六个关键</a> · <a href="index.html#sources">来源与版本</a></div>'))
  # Text edits affect only edition labels, never creed and confession bodies.
  for node in list(s.find_all(string=True)):
   if isinstance(node,Doctype) or node.parent.name in ('script','style') or node.find_parent(id='reading'):continue
   node.replace_with(str(node).replace('2026-12-01','2026-12-02').replace('2026.12.01','2026.12.02').replace('20261201 · v1.5','20261202 · v1.6').replace('20261201-v1.5','20261202-v1.6').replace('v1.5','v1.6'))
  s.body['class']=s.body.get('class',[])+['edition-v16','with-guide']
  header=s.select_one('.topbar')
  if not header:
   header=fragment('<header class="topbar"><a class="brand" href="index.html">恩典的全景<small>多特信经 · GTstudy</small></a><div class="tools"></div></header>').header;s.body.insert(0,header)
  menu=s.find(id='menu')
  if not menu:
   menu=s.new_tag('button',id='guide-toggle',type='button');menu.string='目录';header.insert(0,menu)
  else:menu['aria-controls']='study-guide'
  if page.name!='index.html':
   for a in header.select('a[href^="#"]'):
    a['href']='index.html'+a['href']
  nav='''<nav class="site-navigation" aria-label="全站导航"><a href="index.html">'''+icon('book')+'''完整研读</a><a href="essentials.html">'''+icon('compass')+'''六个关键</a><a href="atlas.html">'''+icon('map')+'''历史文化</a><a href="lab.html">'''+icon('layers')+'''深读实验室</a><details class="reader-menu"><summary>'''+icon('note')+'''原文净读</summary><div>'''+''.join(f'<a href="{name}.html">{label}</a>' for name,label in [('apostles','使徒信经'),('nicene','尼西亚信经'),('athanasian','亚他那修信经'),('belgic','比利时信条'),('heidelberg','海德堡要理问答'),('dort','多特信经')])+'''</div></details><button id="reading-settings" aria-expanded="false" aria-controls="reading-panel">阅读设置</button></nav>'''
  header.insert_after(fragment(nav))
  s.body.append(fragment(tree(s,page.name)))
  s.body.append(fragment('''<aside id="reading-panel" aria-label="阅读设置" hidden><strong>阅读设置</strong><button id="reading-panel-close" aria-label="关闭阅读设置">×</button><fieldset><legend>主题色</legend><button data-palette="blue" aria-pressed="true">靛蓝</button><button data-palette="warm">暖纸</button><button data-palette="sage">青绿</button></fieldset><fieldset><legend>正文大小</legend><button data-font="normal" aria-pressed="true">标准</button><button data-font="large">大字</button></fieldset><label><input type="checkbox" id="clean-reading"> 简洁阅读：隐藏辅助卡片</label><p>正文标记和笔记仍由右下角工具保存。主题与字号只存于本机。</p></aside>'''))
  s.head.append(s.new_tag('link',rel='stylesheet',href='edition-v16.css?v=20261202.2'))
  s.body.append(s.new_tag('script',src='edition-v16.js?v=20261202.1',defer=''))
  # New prose is linked with the same official scripture card as the established pages.
  from scripture_linker import Linker
  text=''.join(Linker(str(s)).parts)
  if 'src="scripture.js' not in text:text=text.replace('</head>','<script src="scripture.js?v=20261202.1" defer></script><link rel="stylesheet" href="scripture.css?v=20261202.1"></head>')
  page.write_text(text,encoding='utf8')
