"""Runs every test at once and exits 1 if any fails. python3 tests/run.py, or SEED=7 python3 tests/run.py, or only some: python3 tests/run.py all cut"""
import functools,http.server,os,subprocess,sys,threading,time
here=os.path.dirname(os.path.abspath(__file__));T=['all','q games','q write','q novoice','q layout','n first','n sent','n level','n layout','b','ios','cap','cut','pwa','more']
if sys.argv[1:]:T=[t for t in T if t.split()[0] in sys.argv[1:]]
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
try:srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(H,directory=os.path.dirname(here)))
except OSError:sys.exit('port 8123 is taken: stop the other server first, it may be serving another copy of the game')
threading.Thread(target=srv.serve_forever,daemon=True).start()
t0=time.time();P={t:subprocess.Popen([sys.executable,t.split()[0]+'.py',*t.split()[1:]],cwd=here,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',env={**os.environ,'PYTHONIOENCODING':'utf8'}) for t in T}
R={};S={}
def wait(t):R[t]=P[t].communicate()[0];S[t]=time.time()-t0
W=[threading.Thread(target=wait,args=(t,)) for t in T]
for w in W:w.start()
for w in W:w.join(max(1,400-(time.time()-t0)))
for t in T:
 if P[t].poll() is None:P[t].kill()
for w in W:w.join()
bad=[t for t in T if P[t].returncode]
for t in T:
 print('FAIL' if t in bad else 'PASS',t,f'{S[t]:.0f}s')
 if t in bad:print('   '+'\n   '.join(R[t].strip().splitlines()[-40:]))
print(f"seed {os.environ.get('SEED','1')}, {time.time()-t0:.0f}s,",'FAILED: '+', '.join(bad) if bad else 'all passed');sys.exit(bool(bad))
