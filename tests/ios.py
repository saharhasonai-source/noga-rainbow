# iPhone Safari: the address bar lies over the page, which is taller (L) than what is seen (h). Nothing may hide under it
import asyncio,sys
from playwright.async_api import async_playwright
from q import st,VOICE,TOP
OUT="""h=>[...document.querySelectorAll('#app .screen:not([hidden]) :is(button,.gap,.pic,.big,.card,.word,.sent,.mini,#pad,#den,.tale,.chips,.tiles)')].filter(e=>e.offsetParent&&!e.closest('#alb,#shelf')).map(e=>[e.id||e.className||e.textContent.slice(0,8),e.getBoundingClientRect()]).filter(([n,r])=>r.top<-1||r.bottom>h+1||r.left<-1||r.right>innerWidth+1).map(([n,r])=>n+' '+Math.round(r.top)+'-'+Math.round(r.bottom)).slice(0,3)"""
SIZES=((375,548,667),(375,628,741),(390,664,797),(402,680,840),(430,740,893),(320,454,568),(667,331,375),(844,340,390))
async def main():
 bad=[]
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium')
  async def size(w,h,L):
   c=await b.new_context(viewport={'width':w,'height':L});g=await c.new_page();g.on('pageerror',lambda e:bad.append(str(e)[:200]))
   await g.add_init_script(VOICE);await g.add_init_script(f"Object.defineProperty(visualViewport,'height',{{get:()=>window.FREE||{h}}})");await g.goto('http://localhost:8123/index.html')
   async def look(*n):
    r=await g.evaluate(OUT,h)
    if r:bad.append((w,h,*n,r))
   for s in(0,20,60):
    await g.evaluate(st(**{**TOP,'stars':s,'base':0,'music':False}));await g.reload();await g.wait_for_timeout(200);await look(s,'home')
    for q in('learn','feed','read','build','memo','write','sent','first','room'):
     for i in range(4 if q in('build','read','sent')else 2):
      await g.evaluate(f"document.querySelector('[data-g={q}]').click()");await g.wait_for_timeout(450);await look(s,q)
      await g.evaluate("()=>{document.querySelector('.sheet:not([hidden]) [data-close]')?.click();const b=document.querySelector('#back');if(b.offsetParent)b.click()}")
   # the bar goes away, and the game takes the space
   await g.evaluate(f"window.FREE={L};dispatchEvent(new Event('resize'))")
   if await g.evaluate("document.querySelector('#app').offsetHeight")!=L:bad.append((w,h,'does not grow back'))
  await asyncio.gather(*[size(*x) for x in SIZES]);await b.close()
 print('hidden under the bar:',len(bad))
 for x in bad:print(x)
 if bad:sys.exit(1)
asyncio.run(main())
