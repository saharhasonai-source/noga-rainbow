"""Checks the data itself: clips, pictures, strokes, and that each letter card matches its word."""
import asyncio,sys
from playwright.async_api import async_playwright
JS=r"""
paint();const plainText=t=>t.replace(/[\u0591-\u05c7]/g,'');window.BAD=(()=>{const L=[];
 const say=[...SAY.map(x=>x[1]),...W.map(w=>w.t),...SENT.map(x=>x.t),...SENT.flatMap(x=>x.n.map((_,i)=>x.t+'#'+i)),...Object.values(SAYS),...sylls(99).map(snd),...Object.entries(EX).map(([k,x])=>x[2]),'כל הכבוד','טוב מאוד','יפה מאוד','עולם חדש','מתנה!','שלום'];
 for(const t of say)if(!ownKey(t))L.push('no clip: '+t);
 for(const x of SENT){if(TIMES[x.t]?.length!==x.n.length)L.push('bad timing: '+x.t);if(!SCENE[x.b]||!PIC[x.a])L.push('no scene: '+x.t)}
 for(const w of W){if(!PIC[w.p])L.push('no picture: '+w.n);for(const c of w.c)for(const x of c.match(/[א-ת]/g))if(!INK(x)?.length)L.push('no strokes: '+w.n+' '+c)}
 for(const w of W)for(const c of w.c){const k=keyOf(c);if(k&&!ownKey(snd(k)))L.push('no syllable clip: '+w.n+' '+c)}
 // a word uses only letters and vowels its world has taught
 for(const w of W){for(const c of w.c){if(since(c)>w.l)L.push('letter too early: '+w.n+' '+c);const k=keyOf(c);if(k&&VOW[k[1]]>w.l)L.push('vowel too early: '+w.n);if(/[א-ת][^א-ת]*[א-ת]/.test(c)&&!/^[א-ת][^א-ת]*ו[\u05b9\u05bc]$/.test(c))L.push('two letters in a tile: '+w.n+' '+c);if(/[ךםןףץ]/.test(c)&&c!==w.c.at(-1))L.push('final letter inside: '+w.n)}
  if(/[\u05b1-\u05b3\u05bb]|\u05b0(?<!ך\u05b0)/.test(w.n))L.push('unknown vowel: '+w.n);if(/[כמנפצ]$/.test(plainText(w.n))||/^[ךםןףץ]/.test(w.n))L.push('needs a final letter: '+w.n);
  if(W.some(x=>x!==w&&(x.p===w.p||x.t===w.t)))L.push('used twice: '+w.n)}
 // pictures that look alike never meet
 S.stars=99;S.level=WORLD.length;S.at=0;for(const w of W)for(let i=0;i<20;i++){const o=near(w,2);if(o.length<2||o.some(x=>clash(x,w)))L.push('bad options for '+w.n)}
 for(let i=0;i<150;i++){game='memo';memo();const P=[...document.querySelectorAll('#cards svg')].map(x=>W.find(w=>PIC[w.p]&&x.innerHTML===(()=>{const d=document.createElement('div');d.innerHTML=pic(w.p);return d.firstChild.innerHTML})()));if(P.length!==3||P.some((a,i)=>P.some((b,j)=>j>i&&clash(a,b))))L.push('bad memory set '+P.map(x=>x?.n))}
 const cards=WORLD.flatMap((_,i)=>keysOf(i+1));
 for(const k of cards)if(!EX[k])L.push('no card: '+k);
 for(const[k,[n,p,t]]of Object.entries(EX)){
  if(!PIC[p])L.push('no picture: '+n);
  if(!W.some(w=>w.n===n&&w.t===t)&&plainText(n)!==t)L.push('clip name is another word: '+n+' '+t);
  const C=n.match(/[א-ת][\u0591-\u05c7]*(?:ו[\u05b9\u05bc])?/g);if(k[1]==='-'?!C.some(c=>ID(c)===k[0]):keyOf(C[0])!==k)L.push('card '+k+' has a word with another sound: '+n);
  const w=W.find(w=>w.p===p);if(w&&(w.n!==n||w.t!==t))L.push('card and word differ: '+n);}
 // every letter and final letter has a card, in the world that brings it
 for(const l of[...Object.keys(LET),...Object.keys(FIN)])if(!cards.some(k=>k[0]===l))L.push('letter without a card: '+l);
 // a listening question never holds two answers that sound the same, on any level or world
 for(let w=1;w<=WORLD.length;w++){S.level=w;for(let v=1;v<4;v++)for(let i=0;i<60;i++){S.lv.feed=[v,0,0];q=null;game='feed';feed();const o=[...document.querySelectorAll('.cookie')].map(b=>b.dataset.o);if(o.length!==Math.min(v+1,4)||new Set(o.map(soft)).size!==o.length)L.push('bad cookies in world '+w+': '+o)}}
 for(const k of sylls(99))if(keyOf(marks(k))!==k)L.push('tile reads differently: '+k+' '+marks(k));
 // the card as the child sees it: the big letter carries the marks of the word under it
 // review and difficulty, with a clock of our own: a child who is always right, one always wrong, one who struggles with a single sound
 {const real=Date.now;let t=real();Date.now=()=>t;const P=sylls(5);game='feed';S.at=0;S.level=5;const play=(days,ok)=>{S.box={};S.miss={};S.lv={};const seen={};for(let d=0;d<days;d++){t+=864e5;for(let i=0;i<20;i++){asked=0;const k=draw(P,x=>x,()=>false);seen[k]=(seen[k]||0)+1;result(k,ok(k))}}return seen};
  play(25,()=>true);if(hard('feed')!==3)L.push('always right does not reach the hard level');if(P.some(k=>(S.box[k]||[0])[0]<3))L.push('always right: sounds left behind '+P.filter(k=>(S.box[k]||[0])[0]<3));
  play(3,()=>false);if(hard('feed')!==1)L.push('always wrong does not reach the easy level');if(Object.values(S.box).some(b=>b[0]!==1))L.push('always wrong: a sound counts as known');
  const n=play(25,k=>k!=='מa'),avg=500/P.length;if(n['מa']<avg*1.5)L.push('a hard sound does not come back more: '+n['מa']+' of '+avg);if(S.box['מa'][0]!==1)L.push('hard sound left box 1');
  S.lv={};asked=0;for(let i=0;i<5;i++)result('דa',true);if(hard('feed')!==3)L.push('five right do not go up');asked=t-100;const was=JSON.stringify(S.box);result('דa',false);if(JSON.stringify(S.box)!==was)L.push('a tap too fast to be an answer was counted');Date.now=real;S.box={};S.miss={};S.lv={}}
 // an old save: the new worlds open one at a time
 {const o=clean({stars:40,got:[]});Object.assign(S,{stars:40,base:o.base,level:0,at:0});if(open()!==6)L.push('old save opens world '+open());S.stars++;if(open()!==7)L.push('next star does not open world 7');S.base=0;S.stars=33;if(open()!==12)L.push('33 stars should open world 12')}
 for(const[k]of ROOM)if(!PIC[k])L.push('no picture for the room: '+k);if(TALE.length!==WORLD.length)L.push('chapters and worlds differ');TALE.forEach(([n,t,p],i)=>{if(!ownKey(t))L.push('no clip: '+t);const w=W.find(x=>x.p===p);if(!w||w.l>i+1)L.push('chapter '+(i+1)+' word too early')});
 for(const t of['מי מצא חלק מהקשת?','עוד חלק חזר לקשת!','הקשת שלמה! כל הכבוד לכם!','לילה טוב'])if(!ownKey(t))L.push('no clip: '+t);
 for(const[k,n,b]of WEAR){if(!CROP[b])L.push('no place for '+k);if(b==='mane'?!MGIFT[k]:!ART[k])L.push('no drawing: '+k);if(!uni([k]).includes('</svg>')||/undefined|NaN/.test(uni([k])))L.push('bad drawing: '+k)}
 {const c=n=>new Set(n).size;if(c(WEAR.map(x=>x[0]))!==WEAR.length||c(WEAR.map(x=>x[1]))<WEAR.length-1)L.push('gift twice');if(WEAR.length<33)L.push('fewer gifts than stars to the last world');
  S.own=[];S.stars=99;while(S.own.length<WEAR.length){const P=pair();if(!P.length||P.length<2&&S.own.length<WEAR.length-1){L.push('no choice after '+S.own.length);break}S.own.push(P[P.length-1][0])}
  const z=clean({stars:3,got:[],own:['crown','cape','zz','fly','kite'],on:['crown','<b>','wizard','f2'],tale:1});if(z.own.join()!=='crown,cape,fly'||z.on.join()!=='crown')L.push('backup: gifts not checked '+JSON.stringify([z.own,z.on]))}
 KIND.forEach((K,k)=>K.ages.forEach((_,a)=>{for(const on of[[],WEAR.map(x=>x[0]),['bouquet','f3']])if(/undefined|NaN|"[AB]"/.test(uni(on,undefined,a,k)))L.push('bad drawing: '+K.n+' at age '+a)}));
 {const was=[S.stars,S.base,S.grew,S.crack];S.base=0;S.grew=0;S.crack=0;let m=0,w=0;for(S.stars=0;S.stars<230;S.stars++){const k=who(),a=ageOf(k);if(k!==w){if(k!==w+1||a)L.push('a new animal must start as an egg: '+S.stars);w=k}else if(a<m||a>m+1)L.push('growth jumps at '+S.stars);m=a;
   for(let i=0;i<k;i++)if(ageOf(i)!==KIND[i].ages.length-1)L.push('left before it was grown: '+i);const M=x=>(meter(x).match(/<i /g)||[]).length,O=x=>(meter(x).match(/class="on"/g)||[]).length;if(M()<2&&a||O()>M())L.push('meter wrong at '+S.stars)}
  if(who()!==KIND.length-1||!ageOf(who()))L.push('the last animal never comes');
  // growing is slower now, but nobody who played before may shrink or lose Arya
  for(let n=0;n<60;n++){const b=Math.max(0,n-17);for(const base of[0,b]){const o=clean({stars:n,got:[],base}),old=n?Math.max(1,[0,1,6,15,24,33].findLastIndex(x=>n-base>=x)):0;Object.assign(S,{stars:n,base,grew:o.grew});if(ageOf(0)<old)L.push('an old save shrank: '+n)}}
  for(const n of[2,8,18])if(clean({stars:n,got:[],base:0,grew:0}).grew!==0)L.push('a new save skips ages');
  [S.stars,S.base,S.grew,S.crack]=was}
 for(const K of KIND.slice(1))for(const t of[`שלום, אני ${K.t}!`,`${K.t} ${K.f?'גדלה':'גדל'}!`])if(!ownKey(t))L.push('no clip: '+t);
 for(const t of['ביצה חדשה! מי יצא ממנה?','ארייה גדלה!','הביצה בקעה!','מי שם בתוך הביצה?','בחרו מתנה!','איזה יופי!','ועוד מישהו הצטרף למסע!'])if(!ownKey(t))L.push('no clip: '+t);
 if(new RegExp('נו'+'גה|נוֹ'+'גָה').test(document.documentElement.innerHTML))L.push('the old name is still there');
 S.stars=0;S.level=WORLD.length;game='learn';learn();
 for(let w=1;w<=WORLD.length;w++){S.level=w;game='learn';learn();document.querySelectorAll('.chips button').forEach(b=>{b.click();const big=$('card').querySelector('b').textContent.normalize('NFD'),cut=$('card').querySelector('i').textContent.normalize('NFD');
  if(!big.startsWith(cut)&&!/^[א-ת]$/.test(big))L.push('card shows '+big+' over '+cut)})}
 return L})()}</script>"""
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium');pg=await b.new_page();s=open('../index.html',encoding='utf8').read();end='\npaint();\n}</script>'
  assert s.count(end)==1
  await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());await pg.set_content(s.replace(end,JS));bad=await pg.evaluate('BAD');await b.close()
  print('data problems:',len(bad));[print('FAIL',x) for x in bad]
  if bad:sys.exit(1)
asyncio.run(main())
