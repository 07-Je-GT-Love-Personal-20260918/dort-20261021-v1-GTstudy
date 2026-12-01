(()=>{'use strict';
const phases=[['看全局','vision'],['进历史','history'],['读多特','architecture'],['辨难点','difficulties'],['记忆与实践','memory']];
const toc=document.querySelector('#toc');if(toc){for(const [label,id] of phases){const link=toc.querySelector('summary a[href="#'+id+'"]');if(link){const h=document.createElement('p');h.className='toc-phase';h.textContent=label;link.closest('details').before(h)}}toc.addEventListener('click',e=>{if(e.target.closest('a'))document.querySelector('#closeMenu')?.click()})}
const paths=['M4 6h16M4 12h12M4 18h9','M12 3v18M3 12h18','M4 5h16v14H4zM8 9h8M8 13h6','M5 12l4 4L19 6'];
function polish(root){root.querySelectorAll('.gt-node b').forEach((b,i)=>{if(b.querySelector('svg'))return;const text=b.textContent.replace(/^[\s\u{1F000}-\u{1FFFF}\uFE0F]+/u,'');b.textContent='';const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('class','gt-icon');svg.setAttribute('aria-hidden','true');const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',paths[i%paths.length]);svg.append(path);b.append(svg,document.createTextNode(text))})}
// Five-mode cards are rendered only when the reader asks to review the section.
document.querySelectorAll('.recall-panel').forEach(panel=>{panel.addEventListener('toggle',()=>{if(panel.open)polish(panel)});panel.addEventListener('click',e=>{if(e.target.closest('[data-gt-mode]'))queueMicrotask(()=>polish(panel))})});
})();
