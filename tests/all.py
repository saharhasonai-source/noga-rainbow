"""Checks the data itself: clips, pictures, strokes, and that each letter card matches its word."""
import asyncio,sys
from playwright.async_api import async_playwright
JS=r"""
paint();window.BAD=(()=>{const L=[];
 const say=[...SAY.map(x=>x[1]),...W.map(w=>w.t),...SENT.map(x=>x.t),...SENT.flatMap(x=>x.n.map((_,i)=>x.t+'#'+i)),...Object.values(SAYS),...Object.entries(EX).flatMap(([k,x])=>[snd(k),x[2]]),'כל הכבוד','טוב מאוד','יפה מאוד','עולם חדש','מתנה!','שלום'];
 for(const t of say)if(!ownKey(t))L.push('no clip: '+t);
 for(const x of SENT){if(TIMES[x.t]?.length!==x.n.length)L.push('bad timing: '+x.t);if(!SCENE[x.b]||!PIC[x.a])L.push('no scene: '+x.t)}
 for(const w of W){if(!PIC[w.p])L.push('no picture: '+w.n);for(const c of w.c)if(!LET[c[0]]?.[3]?.length)L.push('no strokes: '+w.n+' '+c)}
 for(const w of W)for(const c of w.c){const k=keyOf(c);if(k&&!OWN[k])L.push('no syllable clip: '+w.n+' '+c)}
 // a word uses only letters and vowels its world has taught
 for(const w of W){for(const c of w.c)if(LET[c[0]][2]>w.l)L.push('letter too early: '+w.n+' '+c);if(/\u05b4/.test(w.n)&&w.l<6)L.push('hiriq too early: '+w.n);if(/[\u05b0-\u05b3\u05b5\u05b6\u05b9\u05bb]/.test(w.n))L.push('unknown vowel: '+w.n);
  if(W.some(x=>x!==w&&(x.p===w.p||x.t===w.t)))L.push('used twice: '+w.n)}
 // pictures that look alike never meet
 S.stars=99;S.level=WORLD.length;S.at=0;for(const w of W)for(let i=0;i<20;i++){const o=near(w,2);if(o.length<2||o.some(x=>clash(x,w)))L.push('bad options for '+w.n)}
 for(let i=0;i<150;i++){game='memo';memo();const P=[...document.querySelectorAll('#cards svg')].map(x=>W.find(w=>PIC[w.p]&&x.innerHTML===(()=>{const d=document.createElement('div');d.innerHTML=pic(w.p);return d.firstChild.innerHTML})()));if(P.length!==3||P.some((a,i)=>P.some((b,j)=>j>i&&clash(a,b))))L.push('bad memory set '+P.map(x=>x?.n))}
 const cards=WORLD.flatMap((_,i)=>keysOf(i+1));
 for(const k of cards)if(!EX[k])L.push('no card: '+k);
 for(const[k,[n,p,t]]of Object.entries(EX)){
  if(!PIC[p])L.push('no picture: '+n);
  if(n.replace(/[\u0591-\u05c7]/g,'')!==t)L.push('clip name is another word: '+n+' '+t);
  if(n[0]!==k[0]||keyOf(n.match(/^.[\u0591-\u05c7]*/)[0])!==k)L.push('card '+k+' has a word with another sound: '+n)}
 // the card as the child sees it: the big letter carries the marks of the word under it
 S.stars=0;S.level=WORLD.length;game='learn';learn();
 document.querySelectorAll('.chips button').forEach(b=>{b.click();const big=$('card').querySelector('b').textContent.normalize('NFD'),cut=$('card').querySelector('i').textContent.normalize('NFD');
  if(!big.startsWith(cut))L.push('card shows '+big+' over '+cut)});
 return L})()}</script>"""
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium');pg=await b.new_page();s=open('../index.html',encoding='utf8').read();end='\npaint();\n}</script>'
  assert s.count(end)==1
  await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());await pg.set_content(s.replace(end,JS));bad=await pg.evaluate('BAD');await b.close()
  print('data problems:',len(bad));[print('FAIL',x) for x in bad]
  if bad:sys.exit(1)
asyncio.run(main())
