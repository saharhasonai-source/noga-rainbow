import asyncio,sys
from playwright.async_api import async_playwright
from q import st,VOICE,css,TOP
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium');bad=0;E=[]
  for w,h in[(320,568),(375,667),(360,740),(390,700)]:
   c=await b.new_context(viewport={'width':w,'height':h});pg=await c.new_page();pg.on('pageerror',lambda e:E.append(str(e)));await pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body=css,content_type='text/css'));await pg.add_init_script(VOICE);await pg.goto('http://localhost:8123/index.html');await pg.evaluate(st(**TOP,music=False));await pg.reload();await pg.wait_for_timeout(200)
   for g in['build','learn','sent','feed','read','memo']:
    for i in range(14 if g=='build' else 5):
     await pg.click(f'[data-g={g}]');await pg.wait_for_timeout(420 if g!='build' else 60);o=await pg.evaluate("[...document.querySelectorAll('#play button,.gap')].filter(e=>e.offsetParent).filter(e=>{const r=e.getBoundingClientRect();return r.left<-1||r.top<-1||r.right>innerWidth+1||r.bottom>innerHeight+1}).length")
     if o:bad+=1;print(w,h,g,o)
     if g=='build' and i==3 and w==320:await pg.screenshot(path='bb.png')
     await pg.click('#back')
  print('overflow cases',bad,E);await b.close()
  if bad or E:sys.exit(1)
asyncio.run(main())
