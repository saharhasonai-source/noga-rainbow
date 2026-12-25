"""Offline play, updates and backup, on a server of its own that can go down and change version."""
import asyncio,functools,http.server,json,os,re,shutil,sys,tempfile,threading
from playwright.async_api import async_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
import release
res=[]
def chk(n,v):res.append(bool(v));print('PASS' if v else 'FAIL',n)
T=tempfile.mkdtemp()
for f in('index.html','sw.js','manifest.webmanifest'):shutil.copy(R+'/'+f,T)
shutil.copytree(R+'/icons',T+'/icons')
down=False
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if down:self.close_connection=True;return
  super().do_GET()
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=T));threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://localhost:{srv.server_port}/'
KEYS="caches.keys().then(k=>k.join())"
async def main():
 global down
 chk('sw.js matches the game (else run tools/release.py)',release.current())
 m=json.load(open(R+'/manifest.webmanifest',encoding='utf8'));F=re.findall(r"'([^']+)'",re.search(r'const FILES=\[(.*?)\]',open(R+'/sw.js').read())[1])
 chk('all icons exist and are kept offline',all(os.path.exists(R+'/'+i['src']) and i['src'] in F for i in m['icons']))
 async with async_playwright() as p:
  b=await p.chromium.launch(channel='chromium',args=['--autoplay-policy=document-user-activation-required']);E=[];out=[]
  async def ctx():
   c=await b.new_context(viewport={'width':390,'height':700},has_touch=True,permissions=['clipboard-read','clipboard-write']);g=await c.new_page();g.on('pageerror',lambda e:E.append(str(e)[:200]));g.on('request',lambda r:out.append(r.url) if not r.url.startswith((U,'data:','blob:')) else 0);await g.goto(U);return c,g
  c,g=await ctx();await g.evaluate("navigator.serviceWorker.ready.then(()=>new Promise(r=>navigator.serviceWorker.controller?r():navigator.serviceWorker.oncontrollerchange=r))");old=await g.evaluate(KEYS);chk('one cache, '+old,old.startswith('noga-') and ',' not in old)
  sess=await c.new_cdp_session(g);bad=(await sess.send('Page.getInstallabilityErrors'))['installabilityErrors'];chk(f'can be installed {bad}',not [x for x in bad if x['errorId']!='in-incognito'])
  # the server is gone: open again and play a round to the end, with sound
  down=True;await g.close();g=await c.new_page();g.on('pageerror',lambda e:E.append(str(e)[:200]));await g.goto(U);chk('opens offline',await g.is_visible('#home'))
  chk('font offline',await g.evaluate("document.fonts.load('700 20px \"Noto Sans Hebrew\"','אָ').then(f=>f.length>0)"))
  await g.evaluate("()=>{window.plays=0;const P=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){this.addEventListener('playing',()=>plays++,{once:true});return P.call(this)}}")
  await g.click('[data-g=learn]')
  for i in range(4):await g.wait_for_timeout(700);await g.click('#nxt')
  await g.wait_for_timeout(300);chk('voice plays offline',await g.evaluate('plays')>1);await g.wait_for_selector('.tale',timeout=15000);await g.click('#back');await g.wait_for_selector('#home:not([hidden])',timeout=15000)
  await g.click('[data-g=memo]')
  for i in range(6):
   for j in range(i+1,6):
    a=g.locator(f'[data-i="{i}"]:not(.open)');z=g.locator(f'[data-i="{j}"]:not(.open)')
    if await a.count() and await z.count():await a.click();await z.click();await g.wait_for_timeout(1700)
  await g.wait_for_selector('#win:not([hidden])',timeout=15000);chk('a whole game offline, star saved',(await g.evaluate("JSON.parse(localStorage.noga1).stars"))==1)
  # a new release: a running game is left alone, the next opening has it, progress stays
  down=False;s=open(T+'/index.html',encoding='utf8').read().replace('<title>','<title>חדש ',1);open(T+'/index.html','w',encoding='utf8').write(s)
  sw=open(T+'/sw.js').read();new=release.write(T);good=open(T+'/sw.js').read()
  # first the bad case: new sw.js, old page still at the server
  open(T+'/index.html','w',encoding='utf8').write(s.replace('חדש ','ישן ',1));await g.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update()).catch(()=>{})");await g.wait_for_timeout(1500);chk('half-released version is refused',await g.evaluate(KEYS)==old)
  open(T+'/index.html','w',encoding='utf8').write(s);await g.evaluate("window.same=1;navigator.serviceWorker.getRegistration().then(r=>r.update())");
  for _ in range(60):
   if await g.evaluate(KEYS)=='noga-'+new:break
   await g.wait_for_timeout(200)
  chk('running game not reloaded',await g.evaluate("same===1&&!document.title.startsWith('חדש')"));await g.reload();chk('next opening is the new version',(await g.title()).startswith('חדש'));chk('progress kept over the update',(await g.evaluate("JSON.parse(localStorage.noga1).stars"))==1)
  # backup to a second device: code, then file with a recording
  same=lambda s:all(s[k]==v for k,v in full.items()) and s['own']==['flower','scarf','wings','crown','glasses','fly','boots','shine','tie'] and s['base']==6
  full=dict(stars=23,level=0,mane=2,on=['scarf','crown'],miss={'דa':2,'לi':1},hint=True,got=['fish','dad','camel'],at=3,met=6,music=False,v6=1)
  await g.evaluate("s=>localStorage.noga1=JSON.stringify(s)",full);await g.evaluate("""new Promise(r=>{const o=indexedDB.open('noga',1);o.onsuccess=()=>{const t=o.result.transaction('clips','readwrite');t.objectStore('clips').put(new Blob([new Uint8Array([1,2,3,4])],{type:'audio/webm'}),'דג');t.oncomplete=()=>{o.result.close();r()}}})""")
  await g.reload();await g.wait_for_timeout(300);await g.click('#parents');await g.click('#bcode');code=await g.evaluate('navigator.clipboard.readText()');chk('code is short enough to send: '+str(len(code)),code.startswith('NOGA1.') and len(code)<4000)
  async with g.expect_download() as d:await g.click('#bfile')
  f=T+'/b.json';await (await d.value).save_as(f);st="JSON.parse(localStorage.noga1)"
  c2,h=await ctx();await h.click('#parents')
  for x in('שלום','NOGA1.abc',code[:200],'NOGA1.'+__import__('base64').b64encode(json.dumps({'app':'noga','s':{'stars':-3,'got':[]}}).encode()).decode()):
   await h.click('#rcode');await h.fill('#rtext',x);await h.click('#rread');chk('bad code refused','לא גיבוי תקין' in await h.text_content('#bout') and not await h.is_visible('#rgo') and await h.evaluate("!localStorage.noga1"))
  await h.fill('#rtext',code[:30]+'\n '+code[30:]);await h.click('#rread');t=await h.text_content('#bout');chk('shows what is inside: '+t,'23' in t and '3 מילים' in t);chk('nothing changes before the second tap',await h.evaluate("!localStorage.noga1"))
  await h.screenshot(path=R+'/tests/pwa1.png');await h.click('#rgo');chk('code restores everything',same(await h.evaluate(st)));chk('map and unicorn redrawn','3' in await h.text_content('#world'))
  open(T+'/x.json','w').write('{"app":"noga","s":{"stars":"many"}}');await h.set_input_files('#rpick',T+'/x.json');await h.wait_for_timeout(200);chk('bad file refused, progress safe','לא גיבוי' in await h.text_content('#bout') and same(await h.evaluate(st)))
  evil={'app':'noga','v':1,'s':{**full,'on':['<img>','crown'],'got':['fish','nope'],'miss':{'zz':1,'דa':2},'level':99}};open(T+'/y.json','w').write(json.dumps(evil));await h.set_input_files('#rpick',T+'/y.json');await h.wait_for_timeout(200);await h.click('#rgo');z=await h.evaluate(st);chk('unknown values dropped',z['on']==['crown'] and z['got']==['fish'] and z['miss']=={'דa':2} and z['level']==0)
  await h.set_input_files('#rpick',f);await h.wait_for_timeout(200);chk('file mentions the recording','1 הקלטות' in await h.text_content('#bout'));await h.click('#rgo');await h.wait_for_timeout(300);chk('file restores everything',same(await h.evaluate(st)))
  chk('recording restored',(await h.evaluate("""new Promise(r=>{const o=indexedDB.open('noga',1);o.onsuccess=()=>{const q=o.result.transaction('clips').objectStore('clips').get('דג');q.onsuccess=()=>r(q.result?q.result.size:0)}})"""))==4)
  for w,hh in((320,568),(390,844),(844,390)):
   await h.set_viewport_size({'width':w,'height':hh});await h.wait_for_timeout(100);chk(f'parents panel fits {w}',await h.evaluate("(()=>{const d=document.querySelector('#grown>div');return d.scrollWidth<=d.clientWidth})()"))
  chk(f'nothing asked from other sites {out[:2]}',not out);chk(f'no errors {E[:2]}',not E);await b.close()
try:asyncio.run(main())
finally:srv.shutdown();shutil.rmtree(T)
print(sum(res),'/',len(res));sys.exit(0 if all(res) else 1)
