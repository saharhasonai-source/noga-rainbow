import asyncio,base64,glob
from playwright.async_api import async_playwright
f=(glob.glob('node_modules/@fontsource-variable/noto-sans-hebrew/files/*hebrew-wght-normal.woff2')+[None])[0]
css="" if not f else "@font-face{font-family:'Noto Sans Hebrew';font-weight:100 900;src:url(data:font/woff2;base64,%s)}"%base64.b64encode(open(f,'rb').read()).decode()
U='http://localhost:8123/index.html'
import os,sys
# every page draws the same "random" numbers for a given SEED, so a failure can be repeated
RAND="{let a=%d;Math.random=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};"%int(os.environ.get('SEED','1'))
VOICE=RAND+"""window.said=[];const pl=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){const m=this.src.split('base64,')[1];const O=JSON.parse(document.getElementById('ownvoice').textContent);const k=Object.keys(O).find(k=>O[k]===m);if(k)said.push(k);return pl.call(this)}"""
QUIET="!document.querySelector('#say').classList.contains('talk')&&window.said.length"
import json,re
SRC=open(os.path.dirname(os.path.abspath(__file__))+'/../index.html',encoding='utf8').read()
# the words as the game has them: written word -> picture, clip -> tiles; and sentence -> its answer
WL=[(c.split(' '),p,t) for c,p,t in re.findall(r"\['([^']+)','(\w+)',\d+,'([^']+)'\]",SRC[SRC.index('const W=['):SRC.index('const WORLD=')])];assert len(WL)>100
WORD={''.join(c):p for c,p,t in WL};TILES={t:c for c,p,t in WL}
SENTS={n:a+b for n,a,b in re.findall(r"\['([^']+)','(\w+)','(\w+)',\d+\]",SRC[SRC.index('const SENT=['):SRC.index('const put=')])};assert len(SENTS)>40
LIKE={'ע':'א','ה':'א','ט':'ת','ק':'כ','V':'ו','X':'ח'};like=lambda k:LIKE.get(k[0],k[0])+k[1]
TOP=dict(stars=40,base=0) # everything open
def st(**k): return "localStorage.setItem('noga1',%r)"%json.dumps(dict(dict(stars=0,level=0,mane=0,on=[],miss={},hint=False,got=[]),**k))
ok=[]
def chk(n,v): ok.append(v); print('PASS' if v else 'FAIL',n)
async def trace(pg,rev=False):
  for k in range(60):
   if not await pg.is_visible('#play'): return
   if not await pg.query_selector('#guide'): await pg.wait_for_timeout(300); continue
   pts=await pg.evaluate("()=>{const g=document.getElementById('guide'),m=g.getScreenCTM(),L=g.getTotalLength();return Array.from({length:14},(_,i)=>{const q=g.getPointAtLength(L*i/13).matrixTransform(m);return[q.x,q.y]})}")
   if rev and k%2: pts=pts[::-1]
   await pg.mouse.move(*pts[0]); await pg.mouse.down()
   for x in pts: await pg.mouse.move(*x)
   await pg.mouse.up()
# run one part with its name, for example: python3 q.py write
PART=sys.argv[1] if len(sys.argv)>1 and __name__=='__main__' else ''
on=lambda n:PART in('',n)
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium',args=['--autoplay-policy=document-user-activation-required','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']); errs=[]
  async def ctx(w=390,h=700,state=None,voice=True,noaudio=False):
   c=await b.new_context(viewport={'width':w,'height':h},has_touch=True); pg=await c.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
   await pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body=css,content_type='text/css'))
   await pg.add_init_script(VOICE if voice else RAND)
   if noaudio: await pg.add_init_script("HTMLMediaElement.prototype.play=()=>Promise.reject(new DOMException('x','NotAllowedError'));AudioContext.prototype.decodeAudioData=()=>Promise.reject(new Error('x'))")
   await pg.goto(U)
   if state: await pg.evaluate(state); await pg.reload()
   await pg.wait_for_timeout(300); return pg
  A=dict(TOP,got=['fish','cow','boat','elephant','banana'])
  if on('games'):
   pg=await ctx(state=st(**A)); W=None
   # feed, many questions: sound always matches the accepted answer, options have distinct sounds
   good=True;hi=True
   for r in range(3):
    await pg.click('[data-g=feed]')
    for i in range(5):
     await pg.wait_for_timeout(700); await pg.wait_for_function(QUIET)
     t=await pg.evaluate("said.at(-1)"); o=await pg.evaluate("[...document.querySelectorAll('.cookie')].map(x=>x.dataset.o)")
     key=next((x for x in o if like(x)==like(t)),t)
     good&= key in o
     if key not in o: print('MISS',t,o)
     hi&= 2<=len(o)<=4 and len(o)==len({like(x) for x in o})
     if r==0 and i==0: await pg.screenshot(path='a1.png')
     if i==1:
       w=[x for x in o if x!=key][0]; await pg.click(f'[data-o="{w}"]')
     await pg.dblclick(f'[data-o="{key}"]',force=True)
     if r==0 and i==0: await pg.wait_for_timeout(560); await pg.screenshot(path='a2.png')
     await pg.wait_for_timeout(2500)
    good&=await pg.is_visible('#win'); await pg.click('#gohome')
   chk('feed: spoken=answer',good); chk('feed: no same-sounding options',hi)
   S=await pg.evaluate("JSON.parse(localStorage.noga1)"); chk('stars +3, double tap safe',S['stars']==43); chk('answers kept for review',len(S['box'])>5 and all(1<=v[0]<=5 for v in S['box'].values()))
   # read
   await pg.click('[data-g=read]'); seen=[]
   for i in range(4):
    await pg.wait_for_timeout(200); w=await pg.text_content('.word'); seen.append(w)
    if i==0:
      await pg.click('[data-c="0"]'); await pg.click('#say'); await pg.screenshot(path='a3.png')
    await pg.click(f'[data-o={WORD[w]}]'); await pg.wait_for_timeout(3100)
   chk('read wins, no repeats '+' '.join(seen), await pg.is_visible('#win') and len(set(seen))==4)
   await pg.click('#gohome')
   # build
   await pg.click('[data-g=build]')
   for i in range(2):
    await pg.wait_for_timeout(500); await pg.wait_for_function(QUIET); t=await pg.evaluate("said.at(-1)")
    if i==0: 
      await pg.evaluate("""()=>0"""); 
    wtiles=None
    for ch in TILES[t]:
      els=await pg.query_selector_all('[data-t]:not(.used)'); done=False
      n=len(await pg.query_selector_all('.gap.on'))
      for e in els:
       if (await e.get_attribute('data-t'))==ch:
        await e.click(); 
        if len(await pg.query_selector_all('.gap.on'))>n: break
      if i==0 and n==1: await pg.screenshot(path='a4.png')
    await pg.wait_for_timeout(2500)
   chk('build wins',await pg.is_visible('#win')); await pg.click('#gohome')
   # memory
   await pg.click('[data-g=memo]'); await pg.wait_for_timeout(200)
   cards=await pg.evaluate("[...document.querySelectorAll('#cards button')].map(b=>b.innerHTML)")
   words=[(i,re.sub('<.*?>','',c)) for i,c in enumerate(cards) if c.startswith('<span')]
   bad=False
   await pg.click(f'[data-i="{words[0][0]}"]');await pg.click(f'[data-i="{words[1][0]}"]');await pg.screenshot(path='a5.png');await pg.wait_for_timeout(1700)
   chk('memo mismatch closes',await pg.locator('#cards .open').count()==0)
   pics=[i for i,c in enumerate(cards) if not c.startswith('<span')]
   for i,w in words:
    for j in pics:
     if await pg.locator(f'#cards [data-i="{i}"].done').count(): break
     if await pg.locator(f'#cards [data-i="{j}"].done').count(): continue
     await pg.click(f'[data-i="{i}"]');await pg.click(f'[data-i="{j}"]');await pg.wait_for_timeout(1700)
   await pg.wait_for_timeout(1000); chk('memo wins',await pg.is_visible('#win')); await pg.click('#gohome')
  if on('write'):
   pg=await ctx(state=st(**A))
   # write; every word
   await pg.click('[data-g=write]'); await pg.wait_for_timeout(5000); chk('ghost demo shows',await pg.locator('#ghost').count()==1); await pg.screenshot(path='a6.png')
   await trace(pg,True); chk('write wins',await pg.is_visible('#win')); 
   for i in range(7): await pg.click('#again'); await trace(pg,i%2==1); assert await pg.is_visible('#win')
   chk('write x8 (both directions)',True); await pg.click('#gohome')
   # leave mid game
   await pg.click('[data-g=write]'); await pg.click('#back'); await pg.click('[data-g=feed]'); await pg.click('#back'); await pg.wait_for_timeout(2500); chk('leaving mid-round is clean',await pg.is_visible('#home') and not await pg.is_visible('#win'))
   await pg.click('[data-g=album]'); await pg.screenshot(path='a7.png'); await pg.locator('#alb button:not(:disabled)').first.click(); await pg.click('#back')
   # closet, recording
   await pg.click('#dress'); 
   for e in await pg.query_selector_all('#wear button'): pass
   for k in ['flower','scarf','wings','crown','glasses','fly','boots','shine']: await pg.click(f'[data-w={k}]')
   await pg.screenshot(path='a8.png'); await pg.click('#closet [data-close]'); await pg.screenshot(path='a9.png')
   await pg.click('#parents'); await pg.click('#voice'); await pg.wait_for_timeout(2500); print(await pg.text_content('#voiceout'))
   await pg.click('#recgo'); await pg.wait_for_timeout(700); await pg.click('#recgo'); await pg.wait_for_timeout(500); chk('recording made',await pg.is_enabled('#recplay')); await pg.screenshot(path='a10.png')
   await pg.reload(); await pg.wait_for_timeout(500); await pg.click('#parents'); chk('recording survives reload',await pg.is_enabled('#recplay'))
   await pg.click('#reset'); chk('reset asks first',(await pg.evaluate("JSON.parse(localStorage.noga1).stars"))>0); await pg.click('#reset'); chk('reset works',(await pg.evaluate("JSON.parse(localStorage.noga1).stars"))==0)
  if on('novoice'):
   # no voice -> hint; old saved data; level-up
   pg=await ctx(voice=False,noaudio=True,state="localStorage.setItem('noga1','{\"stars\":2,\"level\":0,\"miss\":{\"ג\":2}}')"); await pg.click('[data-g=feed]'); await pg.wait_for_timeout(600); chk('no voice shows hint',await pg.is_visible('#hint')); 
   LA={'':'א','b':'ב','g':'ג','d':'ד'}
   for i in range(5):
    h=(await pg.text_content('#hint')).split()[-1]; await pg.click(f'[data-o="{LA[h[:-1]]}a"]'); await pg.wait_for_timeout(2900)
   chk('world 2 unlocks: '+await pg.text_content('#wintext'),'חָדָשׁ' in await pg.text_content('#wintext'))
  if on('layout'):
   n=11
   # layouts
   n=11
   for w,h in [(320,568),(768,1024),(740,360)]:
    pg=await ctx(w,h,st(**A))
    await pg.screenshot(path=f'a{n}.png'); n+=1
    for g in ['feed','read','build','memo','write','album']:
     await pg.click(f'[data-g={g}]'); await pg.wait_for_timeout(300)
     o=await pg.evaluate("[...document.querySelectorAll('#play button,#pad,.word,.big,.slots,#ask')].filter(e=>!e.closest('#alb')&&e.offsetParent!==null||e.id=='pad').map(e=>[e.id||e.className||e.dataset.t,e.getBoundingClientRect()]).filter(([,r])=>r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1).map(x=>x[0])")
     ov=await pg.evaluate("(()=>{const k=[...document.querySelector('#board').children].map(e=>e.getBoundingClientRect()),a=document.querySelector('#ask').getBoundingClientRect();const x=(p,q)=>p.left<q.right-2&&q.left<p.right-2&&p.top<q.bottom-2&&q.top<p.bottom-2;return k.some((p,i)=>k.some((q,j)=>j>i&&x(p,q)))||k.some(p=>x(p,a))})()")
     chk(f'layout {w}x{h} {g} {o} overlap={ov}',not o and not ov)
     if g in('build','feed','memo') : await pg.screenshot(path=f'b{w}{g}.png')
     await pg.click('#back')
  print('errors',errs, sum(ok),'/',len(ok)); await b.close()
  if errs or not all(ok): sys.exit(1)
if __name__=="__main__":asyncio.run(main())
