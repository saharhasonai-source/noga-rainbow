import asyncio,sys
from playwright.async_api import async_playwright
from q import st,VOICE,TOP
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium',args=['--autoplay-policy=document-user-activation-required']);c=await b.new_context();pg=await c.new_page();await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());await pg.add_init_script(VOICE);await pg.goto('http://localhost:8123/index.html');await pg.evaluate(st(**TOP,music=False));await pg.reload()
  await pg.click('[data-g=album]');await pg.click('#back');await pg.click('[data-g=learn]');worst=0
  for gap in(0,5,20,60,120,250,400,700):
   for k in range(4):
    await pg.click('#card');await pg.wait_for_timeout(gap);await pg.click(f'[data-k="{k+2}"]')
    r=await pg.evaluate("""()=>new Promise(r=>{const t=performance.now();const i=setInterval(()=>{if(!document.querySelector('#say').classList.contains('talk')){clearInterval(i);r(performance.now()-t)}},20)})""");worst=max(worst,r)
  print('interrupted clips always finish; longest wait',int(worst),'ms','PASS' if worst<2600 else 'FAIL');await b.close()
  if worst>=2600:sys.exit(1)
asyncio.run(main())
