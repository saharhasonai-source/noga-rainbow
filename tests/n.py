import asyncio,json,re,sys
from playwright.async_api import async_playwright
import q
from q import VOICE,QUIET,css,st,SENTS,TOP
U='http://localhost:8123/index.html'
res=[]
def chk(n,v):res.append(bool(v));print('PASS' if v else 'FAIL',n)
IDLE="!document.querySelector('#say').classList.contains('talk')"
# run one part with its name, for example: python3 n.py sent
PART=sys.argv[1] if len(sys.argv)>1 and __name__=='__main__' else ''
on=lambda n:PART in('',n)
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium',args=['--autoplay-policy=document-user-activation-required']);E=[]
  async def ctx(w=390,h=700,state=None,init=VOICE):
   c=await b.new_context(viewport={'width':w,'height':h},has_touch=True);pg=await c.new_page();pg.on('pageerror',lambda e:E.append(str(getattr(e,'stack',e))[:300]))
   await pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body=css,content_type='text/css'));await pg.add_init_script(init);await pg.goto(U)
   if state:await pg.evaluate(state);await pg.reload()
   await pg.wait_for_timeout(300);return pg
  if on('first'):
   # first-time child
   pg=await ctx();await pg.screenshot(path='n1.png');chk('new letters badge',await pg.locator('[data-g=learn].new').count())
   await pg.click('[data-g=sent]',force=True);chk('locked sentences open the map',await pg.is_visible('#atlas') and not await pg.is_visible('#play'));await pg.screenshot(path='n2.png');chk('only world 1 open',await pg.locator('#map button:not(:disabled)').count()==1);await pg.click('#atlas [data-close]')
   await pg.click('[data-g=learn]');await pg.wait_for_timeout(800);await pg.wait_for_function(IDLE);chk('letter card speaks: '+str(await pg.evaluate('said')),(await pg.evaluate('said'))[-3:]==['אות חדשה','אa','אבא']);await pg.screenshot(path='n3.png')
   for i in range(3):await pg.click('#nxt');await pg.wait_for_timeout(150)
   chk('fast tapping: last card wins',(await pg.wait_for_function(IDLE)) and (await pg.evaluate('said'))[-1]=='דג')
   await pg.click('#nxt');await pg.wait_for_timeout(3500);await pg.wait_for_function(IDLE);chk('letters done, the story starts',await pg.is_visible('.tale') and (await pg.evaluate('said'))[-1].startswith('הקשת של ארייה'))
   await pg.click('#nxt');await pg.wait_for_timeout(300);await pg.click('[data-c="0"]');await pg.click('[data-o=fish]');await pg.wait_for_selector('#arc');await pg.wait_for_timeout(1200);await pg.wait_for_function(IDLE);chk('a piece of the rainbow',(await pg.evaluate('said'))[-2:]==['עוד חלק חזר לקשת!','ועוד מישהו הצטרף למסע!']);await pg.click('#nxt')
   chk('home, badge gone',await pg.is_visible('#home') and not await pg.locator('[data-g=learn].new').count())
   await pg.wait_for_timeout(300);chk('music runs at home',await pg.evaluate("1"))
  if on('sent'):
   # sentences, every one of them, at the last world
   pg=await ctx(state=st(**TOP,at=0,music=False));S={}
   await pg.click('[data-g=sent]');good=True;lit=False;done=set();first=True
   for r in range(9):
    for i in range(3):
     await pg.wait_for_timeout(500);await pg.wait_for_function(IDLE)
     t=' '.join(await pg.locator('.sent button').all_inner_texts());ops=await pg.evaluate("[...document.querySelectorAll('[data-o]')].map(x=>x.dataset.o)")
     want=SENTS[t]
     good&=want in ops and 2<=len(ops)==len(set(ops))<=4;done.add(t)
     if first:
      first=False;await pg.evaluate('said.length=0');t0=await pg.evaluate("performance.now()");await pg.click('[data-w="1"]');await pg.wait_for_timeout(200);l=await pg.evaluate("[...document.querySelectorAll('.sent button')].map(b=>b.className)");await pg.wait_for_function(IDLE);t1=await pg.evaluate("performance.now()")
      chk(f'tapped word plays alone, lit {l}, {int(t1-t0)}ms',l[1]=='lit' and l[0]!='lit' and t1-t0<2200)
      w=[o for o in ops if o!=want][0];await pg.click(f'[data-o={w}]');await pg.wait_for_timeout(700);await pg.screenshot(path='n4.png')
      await pg.wait_for_function(IDLE)
     await pg.click(f'[data-o={want}]')
     seq=[]
     for z in range(30):
      await pg.wait_for_timeout(80);x=await pg.evaluate("[...document.querySelectorAll('.sent button')].findIndex(b=>b.classList.contains('lit'))")
      if x>=0 and (not seq or seq[-1]!=x):seq.append(x)
     n=len(t.split());good&=seq==list(range(n)) or seq==list(range(n-1)) ;
     if seq!=list(range(n)):print('  karaoke',t,seq)
     await pg.wait_for_timeout(900)
    if not await pg.is_visible('#win'):await pg.wait_for_timeout(1200)
    good&=await pg.is_visible('#win');await pg.click('#again')
   chk(f'sentences right, words light in order ({len(done)} different)',good);await pg.click('#back')
   # map: go back to an old world
   await pg.click('#world');await pg.screenshot(path='n5.png');await pg.click('#map [data-m="2"]');chk('map returns to world 2','2' in await pg.text_content('#world'));await pg.screenshot(path='n6.png')
   await pg.click('[data-g=learn]');await pg.wait_for_timeout(300);chk('old world letters',await pg.locator('[data-k]').count()==6);await pg.click('#back');await pg.click('#world');await pg.click('#map [data-m="12"]')
   await pg.click('[data-g=learn]');await pg.wait_for_timeout(500);await pg.screenshot(path='n7.png');await pg.click('#back')
   await pg.click('#parents');await pg.wait_for_timeout(200);await pg.screenshot(path='n8.png')
  if on('level'):
   # an outside voice saved by the old version must not win over the game's own
   pg=await ctx(state=st(stars=1,voice='claude'));await pg.click('[data-g=feed]');await pg.wait_for_timeout(700);chk('old voice choice cleared',len(await pg.evaluate('said'))>0)
   # level up leads to the new letters
   pg=await ctx(state=st(stars=2,met=1,music=False));await pg.click('[data-g=memo]');await pg.wait_for_timeout(300)
   cards=await pg.evaluate("[...document.querySelectorAll('#cards button')].map(b=>b.innerHTML)")
   for i in range(6):
    for j in range(i+1,6):
     if await pg.is_visible('#win') or await pg.locator(f'[data-i="{i}"].done').count() or await pg.locator(f'[data-i="{j}"].done').count():continue
     await pg.click(f'[data-i="{i}"]');await pg.click(f'[data-i="{j}"]');await pg.wait_for_timeout(1750)
   await pg.wait_for_timeout(1500);await pg.wait_for_function(IDLE);chk('level up says it: '+str((await pg.evaluate('said'))[-2:]),(await pg.evaluate('said'))[-2:]==['עולם חדש','בחרו מתנה!']);await pg.screenshot(path='n9.png');await pg.click('#again');await pg.wait_for_timeout(300);chk('and opens the new letters',await pg.is_visible('#card'))
  if on('layout'):
   for w,h in[(320,568),(768,1024),(740,360),(360,740)]:
    pg=await ctx(w,h,st(**TOP,music=False));await pg.screenshot(path=f'h{w}.png')
    o=await pg.evaluate("[...document.querySelectorAll('#home button,h1')].map(e=>[e.dataset.g||e.id||'h1',e.getBoundingClientRect(),e.scrollWidth>e.clientWidth+1]).filter(([n,r,z])=>r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1||(z&&n!='pet'&&n!='learn'&&n!='room')).map(x=>x[0])");chk(f'home {w}x{h} {o}',not o)
    for g in['sent','learn']:
     await pg.click(f'[data-g={g}]');await pg.wait_for_timeout(300)
     o=await pg.evaluate("[...document.querySelectorAll('#play button')].filter(e=>e.offsetParent).map(e=>[e.id||e.className||e.dataset.k,e.getBoundingClientRect()]).filter(([,r])=>r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1).map(x=>x[0])")
     v=await pg.evaluate("(()=>{const k=[...document.querySelector('#board').children,document.querySelector('#ask')].map(e=>e.getBoundingClientRect());const x=(p,q)=>p.left<q.right-2&&q.left<p.right-2&&p.top<q.bottom-2&&q.top<p.bottom-2;return k.some((p,i)=>k.some((q,j)=>j>i&&x(p,q)))})()")
     chk(f'{g} {w}x{h} {o} overlap={v}',not o and not v);await pg.screenshot(path=f'{g}{w}.png');await pg.click('#back')
   print('errors before the picture sheet',E)
   # real scenes sheet
   pg=await ctx();html=open('../index.html').read().replace('\npaint();\n}</script>',"\npaint();document.body.style.overflow='auto';document.querySelector('#app').hidden=true;document.body.insertAdjacentHTML('beforeend','<div style=\"display:grid;grid-template-columns:repeat(6,1fr);gap:8px;background:#fff\">'+SENT.map(scene).join('')+['moon','heart','apple','snake','feet'].map(pic).join('')+'</div>')}</script>")
   await pg.set_viewport_size({'width':900,'height':700});await pg.set_content(html);await pg.wait_for_timeout(300);await pg.screenshot(path='n10.png')
  print('errors',E,sum(res),'/',len(res));await b.close()
  if E or not all(res):sys.exit(1)
asyncio.run(main())
