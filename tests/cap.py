import asyncio,sys
from playwright.async_api import async_playwright
from q import st,RAND,TOP
JS="""window.out=[];const pl=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){const m=this.src.split('base64,')[1],O=JSON.parse(document.getElementById('ownvoice').textContent),k=Object.keys(O).find(k=>O[k]===m);
if(k){const r={k,peak:0,ms:0};out.push(r);const t0=performance.now();this.addEventListener('playing',()=>{r.start=Math.round(performance.now()-t0);try{const s=this.captureStream(),c=window.__c??=new AudioContext(),a=c.createAnalyser();c.createMediaStreamSource(s).connect(a);const d=new Float32Array(2048);const i=setInterval(()=>{a.getFloatTimeDomainData(d);r.peak=Math.max(r.peak,...d.map(Math.abs));r.ms=Math.round(performance.now()-t0);if(this.ended||this.paused)clearInterval(i)},20)}catch(e){r.e=''+e}},{once:true})}
return pl.call(this)}"""
IDLE="!document.querySelector('#say').classList.contains('talk')"
async def main():
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium',args=['--autoplay-policy=document-user-activation-required']);c=await b.new_context(viewport={'width':390,'height':700});pg=await c.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e)))
  await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort());await pg.add_init_script(RAND+JS);await pg.goto('http://localhost:8123/index.html');await pg.evaluate(st(**TOP,music=False));await pg.reload()
  for g in['feed','read','build','memo','write','sent','learn']:
   await pg.click(f'[data-g={g}]');await pg.wait_for_timeout(600);await pg.wait_for_function(IDLE,timeout=12000);await pg.click('#say');await pg.wait_for_timeout(200);await pg.wait_for_function(IDLE,timeout=12000);await pg.click('#back')
  await pg.click('#parents');await pg.click('#voice');await pg.wait_for_timeout(500);await pg.wait_for_function(IDLE,timeout=12000)
  o=await pg.evaluate('out')
  for r in o:print(r['k'],'start',r.get('start'),'ms peak',round(r['peak'],2),r.get('e',''))
  print('silent:',[r['k'] for r in o if r['peak']<.1],'of',len(o),'|',await pg.text_content('#voiceout'),E);await b.close()
  if E or not o or any(r['peak']<.1 for r in o):sys.exit(1)
asyncio.run(main())
