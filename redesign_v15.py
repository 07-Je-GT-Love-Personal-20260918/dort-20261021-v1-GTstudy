from bs4 import BeautifulSoup, Doctype

STAGES = [
 ('01', '看全局', ['vision','covenant'], '先认识三一神在整本圣经中的救恩工作，再理解多特所回答的局部争议。'),
 ('02', '进历史', ['history','geography','story'], '时间说明争端怎样形成，地图说明人怎样相遇，故事说明双方究竟在争什么。'),
 ('03', '读多特', ['architecture','head-I','head-II','head-IIIIV','head-V','conclusion'], '沿着源头、成就、施行与保守逐条读；正面陈述与驳谬必须相互参照。'),
 ('04', '辨难点', ['difficulties','compare','library'], '分清容易混淆的命题，再把多特放回三项联合信条与普世信经之中。'),
 ('05', '记忆与实践', ['memory','practice'], '先闭卷复述，再回到经文与条文；以敬拜、悔改、信靠和爱检验学习的果效。')]

def redesign(out):
 for page in out.glob('*.html'):
  soup=BeautifulSoup(page.read_text(encoding='utf8'),'html.parser')
  soup.body['class']=soup.body.get('class',[])+['edition-v15']
  # Do not repeat the teaching before readers have read it. Tools follow the argument.
  for box in list(soup.select('.gt-map')):
   section=box.find_parent('section')
   panel=soup.new_tag('details',attrs={'class':'recall-panel'})
   summary=soup.new_tag('summary');summary.string='复习本节 · 图谱 / 流程 / 对照 / 速记 / 回忆'
   panel.append(summary);box.extract();panel.append(box)
   if section:section.append(panel)
  if page.name=='index.html':
   hero=soup.select_one('.hero')
   if hero:
    h=hero.find('h1');h.clear();h.append('恩典的全景');sub=soup.new_tag('span');sub.string='多特信经 · 从圣经全局到真实生活';h.append(sub)
    art=hero.select_one('.hero-art')
    if art:
     art.clear();art['class']=['hero-art','core-thread']
     title=soup.new_tag('p',attrs={'class':'thread-label'});title.string='一个救恩 · 四个追问';art.append(title)
     for n,t,q in [('01','父的旨意','救恩从哪里开始？'),('02','子的救赎','十架实际成就什么？'),('03','灵的更新','罪人怎样真正相信？'),('04','神的保守','软弱者怎样走到终点？')]:
      a=soup.new_tag('a',href='#'+['head-I','head-II','head-IIIIV','head-V'][int(n)-1]);a.append(n+' / '+t);small=soup.new_tag('small');small.string=q;a.append(small);art.append(a)
   main=soup.select_one('main');path=soup.new_tag('nav',attrs={'class':'learning-path','aria-label':'五段研读路径'})
   for n,title,ids,desc in STAGES:
    a=soup.new_tag('a',href='#'+ids[0]);num=soup.new_tag('small');num.string=n;a.append(num);a.append(title);path.append(a)
    sec=soup.find(id=ids[0]);intro=soup.new_tag('div',attrs={'class':'stage-intro'});k=soup.new_tag('span');k.string=n+' / '+title;intro.append(k);p=soup.new_tag('p');p.string=desc;intro.append(p)
    if sec:sec.insert_before(intro)
   if hero:hero.insert_after(path)
   # All editorial provenance is available at the end, separate from the argument.
   source=soup.find(id='sources')
   for sel in ['#architecture > .note','#library > .notice','#conclusion > .source']:
    for node in list(soup.select(sel)):
     if source:source.append(node.extract())
   for node in soup.find_all(string=True):
    if not isinstance(node,Doctype) and node.parent.name not in ('script','style'):
     node.replace_with(str(node).replace('v1.4','v1.5'))
  # Keep creed text and user-note anchors intact; only heading decoration is normalized.
  for heading in soup.select('h2,h3,h4,.tools a'):
   if heading.find_parent(id='reading'):continue
   for text in list(heading.find_all(string=True,recursive=False)):
    clean=''.join(c for c in str(text) if not (0x1F000<=ord(c)<=0x1FFFF or ord(c) in (0xFE0F,0x2726,0x271D,0x26EA,0x2693,0x2696)))
    text.replace_with(clean.strip())
  soup.head.append(soup.new_tag('link',attrs={'rel':'stylesheet','href':'design-v15.css?v=20261201.5'}))
  soup.body.append(soup.new_tag('script',attrs={'src':'design-v15.js?v=20261201.5','defer':''}))
  page.write_text(str(soup),encoding='utf8')
