"""First sound, the room, touching Arya, gifts, play time, the parents' report."""
import asyncio,re,sys
from playwright.async_api import async_playwright
from q import VOICE,QUIET,st,TOP,like,WL,trace
U='http://localhost:8123/index.html';IDLE="!document.querySelector('#say').classList.contains('talk')";res=[]
def chk(n,v):res.append(bool(v));print('PASS' if v else 'FAIL',n)
BOX="(q=>[...document.querySelectorAll(q)].filter(e=>e.offsetParent).filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1}).length)"
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium',args=['--autoplay-policy=document-user-activation-required']);E=[]
  async def ctx(w=390,h=700,clock=False,**k):
   c=await b.new_context(viewport={'width':w,'height':h},has_touch=True);g=await c.new_page();g.on('pageerror',lambda e:E.append(str(getattr(e,'stack',e))[:300]))
   if clock:await g.clock.install()
   await g.add_init_script(VOICE);await g.goto(U);await g.evaluate(st(**{**TOP,'music':False,**k}));await g.reload();await g.wait_for_timeout(300);return g
  async def first():
   # the word is spoken, the right first sound wins, a wrong one says only itself
   g=await ctx();T={t:c for c,q,t in WL};ok=own=True
   for r in range(2):
    await g.click('[data-g=first]')
    for i in range(4):
     await g.wait_for_timeout(700);await g.wait_for_function(QUIET);t=await g.evaluate('said.at(-1)');O=await g.evaluate("[...document.querySelectorAll('[data-o]')].map(x=>[x.dataset.o,x.textContent])")
     right=[o for o,x in O if x==T[t][0]];ok&=len(right)==1 and len({like(o) for o,_ in O})==len(O)
     if i==0:
      w=[o for o,_ in O if o!=right[0]][0];n=await g.evaluate('said.length');await g.click(f'[data-o="{w}"]');await g.wait_for_timeout(300);await g.wait_for_function(IDLE);s=await g.evaluate(f'said.slice({n})');own&=len(s)==1 and like(s[0])==like(w)
     await g.click(f'[data-o="{right[0]}"]');await g.wait_for_timeout(700);await g.wait_for_function(IDLE);await g.wait_for_timeout(1900)
    ok&=await g.is_visible('#win');await g.click('#gohome')
   chk('first sound: one right answer, sounds differ',ok);chk('first sound: a wrong tile says only itself',own)
  async def room():
   g=await ctx(stars=9,base=0);await g.click('[data-g=room]');chk('nine stars open four things',await g.locator('#shelf button:not(:disabled)').count()==4)
   n=await g.locator('#den svg').first.evaluate('e=>e.innerHTML.length');await g.click('#shelf [data-i="1"]');await g.click('#den .mini');chk('a thing goes into the room',await g.locator('#den svg').first.evaluate('e=>e.innerHTML.length')>n);await g.reload();chk('and stays',await g.evaluate("JSON.parse(localStorage.noga1).room.join()")=='ball')
   # story again from the map
   await g.click('#world');await g.click('#tale');chk('story again from the map',await g.is_visible('.tale'));await g.click('#back')
   # touch
   await g.click('#pet');await g.wait_for_timeout(1500);r=await g.locator('#pet').bounding_box()
   for x,y,c in((.25,.4,'glad'),(.55,.4,'hop'),(.6,.75,'giggle')):
    await g.mouse.click(r['x']+r['width']*x,r['y']+r['height']*y);chk('touch: '+c,c in await g.locator('#pet>svg').get_attribute('class'));await g.wait_for_timeout(1600)
  async def gifts():
   N="JSON.parse(localStorage.noga1)"
   g=await ctx(stars=1,base=0,tale=0,grew=0,own=[]);chk('no gift while there is nobody to dress',not await g.is_visible('#gift'));chk('starts as an egg',await g.locator('#pet .rock.r2').count()==1);await g.click('#pet');await g.wait_for_timeout(900);chk('the egg answers a touch',(await g.evaluate('said'))[-1]=='מי שם בתוך הביצה?')
   await g.click('[data-g=first]')
   for i in range(4):
    await g.wait_for_timeout(700);await g.wait_for_function(QUIET);t=await g.evaluate('said.at(-1)');k=[o for o,x in await g.evaluate("[...document.querySelectorAll('[data-o]')].map(x=>[x.dataset.o,x.textContent])") if x=={t:c for c,q,t in WL}[t][0]][0]
    await g.click(f'[data-o="{k}"]');await g.wait_for_timeout(700);await g.wait_for_function(IDLE);await g.wait_for_timeout(1900)
   chk('the egg opens after two rounds',await g.locator('#winpet.morph,#winpet .shells').count() or await g.wait_for_selector('#winpet .shells') is not None);await g.wait_for_selector('#wingift [data-gift]');chk('and says so','הביצה בקעה!' in await g.evaluate('said'))
   K=await g.evaluate("[...document.querySelectorAll('#wingift [data-gift]')].map(x=>x.dataset.gift)");chk(f'a round brings two gifts {K}',len(set(K))==2);await g.dblclick(f'#wingift [data-gift={K[1]}]')
   s=await g.evaluate(N);chk('one is chosen and worn',s['own']==[K[1]] and s['on']==[K[1]] and not await g.locator('#wingift [data-gift]').count());await g.click('#gohome');chk('the gift from the egg days waits',await g.text_content('#gift b')=='1')
   # an old save keeps its things, and the other stars turn into gifts
   g=await ctx(stars=9,base=0,on=['flower','crown','wings'])
   chk('old save: '+await g.text_content('#gift b'),await g.text_content('#gift b')=='5');await g.click('#gift');A=[]
   for i in range(5):
    await g.wait_for_selector('#presentbox [data-gift]');b=g.locator('#presentbox [data-gift]').first;A.append(await b.get_attribute('data-gift'));await b.click();await g.wait_for_timeout(300)
   await g.wait_for_timeout(2200);s=await g.evaluate(N);chk(f'all opened {A}',len(set(s['own']))==9 and {'flower','scarf','wings','crown'}<=set(s['own']) and not await g.locator('#presentbox [data-gift]').count())
   await g.click('#present [data-close]');chk('gift button gone',not await g.is_visible('#gift'))
   await g.click('#dress');chk('closet: nine open, friends closed',await g.locator('#wear button:not(:disabled)').count()==9 and await g.locator('#pals button:not(:disabled)').count()==0)
   for k in('flower','crown'):
    if await g.get_attribute(f'[data-w={k}]','aria-pressed')=='false':await g.click(f'[data-w={k}]')
   chk('one hat at a time',await g.get_attribute('[data-w=flower]','aria-pressed')=='false' and await g.get_attribute('[data-w=crown]','aria-pressed')=='true');await g.click('#closet [data-close]')
   await g.click('#world');await g.click('#tale');await g.click('#nxt');await g.wait_for_timeout(300)
   await g.click('#back');await g.reload();await g.wait_for_timeout(300);await g.click('#dress');chk('friends of the story open up',await g.locator('#pals button:not(:disabled)').count()>=1)
  async def write(g):
   await g.click('[data-g=write]');await trace(g,True);await g.wait_for_selector('#win:not([hidden])')
  async def grow():
   # the egg cracks with right answers, keeps its cracks, and each age is bigger than the last
   g=await ctx(stars=0,base=0,tale=0,grew=0);await g.click('[data-g=feed]')
   for i in range(3):
    await g.wait_for_timeout(700);await g.wait_for_function(QUIET);k=await g.evaluate('said.at(-1)');await g.click(f'[data-o="{k}"]');await g.wait_for_timeout(2600)
   await g.click('#back');chk('three answers, a crack',await g.locator('#pet .r1').count()==1 and await g.locator('#meter .on').count()==1);await g.reload();chk('cracks stay',await g.locator('#pet .r1').count()==1)
   H=[]
   for n,k,a in((2,0,1),(7,0,1),(8,0,2),(18,0,3),(28,0,4),(38,0,5),(42,1,0),(45,1,1),(63,1,3),(200,6,3)):
    await g.evaluate(st(**{**TOP,'stars':n,'grew':0,'music':False}));await g.reload();await g.wait_for_timeout(250);r=await g.locator('#pet .head').bounding_box() if a else None;H.append(round(-r['y']) if r else 0);await g.click('#meter')
    chk(f'{n} stars: animal {k}, age {a}',await g.locator('#ages button:not(:disabled)').count()==a+1 and await g.locator('#kin button:not(:disabled)').count()==k+1);await g.click('#ages [data-a="0"]');chk('looking back at the egg',await g.locator('#grownup .rock').count()==1)
    if n==45:
     await g.click('#kin [data-k="0"]');chk('Arya can come back home',await g.text_content('#kinname')=='אַרְיָה');await g.click('#growth [data-close]');await g.reload();chk('and stays there',await g.locator('#pet .rock').count()==0 and await g.evaluate("JSON.parse(localStorage.noga1).pal")==0)
   chk(f'she only grows {H}',abs(H[1]-H[0])<5 and H[0]<H[2]-5 and H[2]<H[3]-5 and H[3]<H[4]-5)
   g=await ctx(stars=7,base=0,grew=0,own=['flower','scarf','wings','crown','glasses','party','boots']);await write(g);await g.wait_for_selector('#winpet.morph');await g.wait_for_selector('#wingift [data-gift]');chk('eight stars: she grows','יַלְדָּה' in await g.text_content('#wintext') and 'ארייה גדלה!' in await g.evaluate('said'))
   # a new egg, then a new animal
   g=await ctx(stars=41,base=0,grew=0,own=['flower']);await write(g);chk('a new egg','בֵּיצָה חֲדָשָׁה' in await g.text_content('#wintext'));await g.wait_for_selector('#winpet .rock');await g.wait_for_selector('#wingift [data-gift]');await g.locator('#wingift [data-gift]').first.click();chk('a gift is shown on somebody who can wear it',await g.locator('#winpet .head').count()==1);await g.click('#gohome');chk('the egg is at home',await g.locator('#pet .rock').count()==1)
   g=await ctx(stars=44,base=0,grew=0,own=['flower']);await write(g);await g.wait_for_selector('#winpet .shells');await g.wait_for_selector('#wingift [data-gift]');await g.wait_for_timeout(1500);chk('the dragon says hello','שלום, אני דני!' in await g.evaluate('said'))
   # a child who played before growing was slowed down
   g=await ctx(stars=15,base=0);chk('an old save does not shrink',await g.evaluate("document.querySelectorAll('#meter .on').length")==0);await g.click('#meter');chk('still a teen',await g.locator('#ages button:not(:disabled)').count()==4)
  async def get():
   # the way to put the game on a phone
   for name,o in(('ios','iPhone 13'),('android','Pixel 5'),('',None)):
    c=await b.new_context(**(p.devices[o] if o else dict(viewport={'width':1000,'height':700})));g=await c.new_page();g.on('pageerror',lambda e:E.append(str(e)[:300]));await g.goto(U);await g.evaluate(st(**{**TOP,'music':False}));await g.reload();await g.wait_for_timeout(300)
    chk('download button '+(name or 'computer'),await g.is_visible('#get') and not await g.evaluate(BOX+"('#get')"));await g.click('#get');chk('right steps',await g.is_visible('#'+(name or 'ios')+' li') and await g.is_visible('#qr')==(not name) and await g.is_visible('#carry')==(name=='ios'))
    other='android' if name!='android' else 'ios';await g.click(f'[data-os={other}]');chk('other phone too',await g.is_visible(f'#{other} li') and not await g.is_visible('#carry'))
    if name=='android':
     await g.click('[data-os=android]');await g.evaluate("()=>{const e=new Event('beforeinstallprompt');e.prompt=async()=>{window.asked=1};dispatchEvent(e)}");await g.click('#instgo');chk('Android installs in one tap',await g.evaluate('window.asked')==1);await g.evaluate("dispatchEvent(new Event('appinstalled'))");chk('gone after installing',not await g.is_visible('#get') and not await g.is_visible('#getit'))
   c=await b.new_context(**p.devices['iPhone 13']);g=await c.new_page();await g.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true})");await g.goto(U);chk('no button inside the app',not await g.is_visible('#get'));await g.click('#parents');chk('nor in the panel',not await g.is_visible('#inst'))
  async def nap():
   g=await ctx(clock=True);await g.clock.run_for(35000);chk('left alone, she sleeps',await g.locator('#pet.sleep').count());await g.click('#pet');chk('a touch wakes her',not await g.locator('#pet.sleep').count())
  async def limit():
   g=await ctx(clock=True,limit=10,days={});K="Object.values(JSON.parse(localStorage.noga1).days)[0]||0"
   for i in range(12):await g.mouse.click(195,5);await g.clock.run_for(45000)
   t=await g.evaluate(K);chk(f'time is counted: {t}s',520<=t<=545);await g.clock.run_for(300000);t2=await g.evaluate(K);chk(f'not when nobody plays: {t2}s',t2<=t+25);chk('a word before the end',await g.is_visible('#soon'))
   await g.click('[data-g=memo]');await g.mouse.click(195,5);await g.clock.run_for(50000);await g.mouse.click(195,5);await g.clock.run_for(50000);chk('a round is not cut',await g.is_visible('#play') and not await g.is_visible('#night'));await g.click('#back');await g.clock.run_for(1000);chk('then she goes to sleep',await g.is_visible('#night'));await g.screenshot(path='m1.png')
   chk('fits',not await g.evaluate(BOX+"('#night *')"));await g.reload();await g.clock.run_for(1500);chk('closing the game does not help',await g.is_visible('#night'))
   async def answer(right):
    a,z=map(int,re.findall(r'\d+',await g.text_content('#gateq')));A=[int(x) for x in await g.locator('#gatea button').all_inner_texts()];await g.click(f'#gatea [data-x="{a*z if right else [x for x in A if x!=a*z][0]}"]');return len(A)==4 and len(set(A))==4 and a*z in A
   await g.click('#five');v=await answer(False);chk('wrong answer: still asleep',v and await g.is_visible('#night'));await g.click('#five');await answer(True);chk('five more minutes',await g.is_visible('#home'))
   await g.click('#parents');chk('parents behind the question',await g.is_visible('#gate') and not await g.is_visible('#grown'));await answer(True);chk('parents in',await g.is_visible('#grown'));await g.click('#limits [data-l="0"]');await g.click('#grown [data-close]');await g.click('#parents');chk('no limit, no question',await g.is_visible('#grown'))
  async def report():
   g=await ctx(clock=True,box={'דa':[4,1,5],'cat':[5,1,3],'מo':[1,1,3],'dog':[2,1,1]},miss={'מo':3});await g.click('#parents');t=await g.text_content('#rep');chk('report: '+t[:60],'חָתוּל' in t and 'מוֹ' in t and 'צליל אחד' in t and '%' not in t)
  async def sizes():
   for w,h in((320,568),(360,740),(768,1024),(740,360)):
    g=await ctx(w,h);bad=[]
    for i in range(3):
     await g.click('[data-g=first]');await g.wait_for_timeout(300);bad.append(await g.evaluate(BOX+"('#play button')"));await g.click('#back')
    await g.screenshot(path=f'm{w}.png');await g.click('[data-g=room]');bad.append(await g.evaluate(BOX+"('#den,#back')"));await g.click('#back')
    await g.click('#world');await g.click('#tale')
    for k in range(2):await g.wait_for_timeout(200);bad.append(await g.evaluate(BOX+"('#play button,.tale')"));await g.click('#nxt') if k==0 else 0
    await g.click('[data-o=dog]');await g.wait_for_selector('#arc',timeout=9000);bad.append(await g.evaluate(BOX+"('#play button,.tale')"));
    await g.click('#nxt');await g.evaluate(st(**{**TOP,'music':False}));await g.reload();await g.wait_for_timeout(300);bad.append(await g.evaluate(BOX+"('#gift')"));await g.click('[data-g=write]');await trace(g,True);await g.wait_for_timeout(300);bad.append(await g.evaluate(BOX+"('#win>*,#win button')"));await g.screenshot(path=f'mw{w}.png');
    await g.evaluate(st(**{**TOP,'stars':17,'grew':0,'base':0,'music':False,'own':['flower']}));await g.reload();await g.wait_for_timeout(300);await g.click('[data-g=write]');await trace(g,True);await g.wait_for_selector('#wingift [data-gift]',timeout=12000);await g.wait_for_timeout(300);bad.append(await g.evaluate(BOX+"('#win>*,#win button')"));await g.screenshot(path=f'me{w}.png');chk(f'fits {w}x{h} {bad}',not any(bad))
  await asyncio.gather(first(),room(),gifts(),grow(),get(),nap(),limit(),report(),sizes())
  chk(f'no errors {E[:2]}',not E);await b.close()
if __name__=='__main__':asyncio.run(main());print(sum(res),'/',len(res));sys.exit(0 if all(res) else 1)
