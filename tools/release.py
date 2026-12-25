"""Writes the version of the game into sw.js, so installed copies pick it up. Run after any change to index.html, the manifest or the icons:
python3 tools/release.py"""
import hashlib,os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def lines(root=R):
    rd=lambda f:open(os.path.join(root,f),'rb').read();s=rd('sw.js').decode()
    F=[f for f in re.findall(r"'([^']+)'",re.search(r'const FILES=\[(.*?)\]',s)[1]) if f!='./'];page=rd('index.html')
    rest=re.sub(r"const (VERSION|PAGE)='[^']*'",'',s).encode()
    return s,hashlib.sha256(page+rest+b''.join(rd(f) for f in F)).hexdigest()[:12],hashlib.sha256(page).hexdigest()
def write(root=R):
    s,v,p=lines(root);s=re.sub(r"const VERSION='[^']*'",f"const VERSION='{v}'",s);s=re.sub(r"const PAGE='[^']*'",f"const PAGE='{p}'",s)
    open(os.path.join(root,'sw.js'),'w',encoding='utf8',newline='').write(s);return v
def current(root=R):
    s,v,p=lines(root);return f"VERSION='{v}'" in s and f"PAGE='{p}'" in s
if __name__=='__main__':print('version',write())
