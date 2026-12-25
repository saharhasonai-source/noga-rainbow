"""Builds review/index.html in the current folder: every clip embedded in the game, to hear and mark.
With an older index.html as argument, the clips it lacks come first, in a group of their own."""
import json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__))
s=open(HERE+'/../../index.html',encoding='utf8').read();h=open(HERE+'/page.html',encoding='utf8').read()
O=json.loads(re.search(r'id="ownvoice">(.*?)</script>',s,re.S)[1]);T=json.loads(re.search(r',TIMES=(\{.*?\});\n',s,re.S)[1])
DAG='בגדתפ'
def show(k):
    if len(k)==2 and k[1] in'ai':return k[0]+('\u05bc' if k[0] in DAG else '\u05c1' if k[0]=='ש' else '')+('\u05b4י' if k[1]=='i' else '\u05b8')
    return k
G=[['הברות',[k for k in O if len(k)==2 and k[1] in'ai']],['מילים',[]],['משפטים',list(T)],['מה שארייה אומרת',[]]]
say=re.search(r"const SAYS=\{(.*?)\}",s)[1];say=set(re.findall("'([^']+)'",say))|{'כל הכבוד','טוב מאוד','יפה מאוד','עולם חדש','מתנה!','שלום'}
for k in O:
    if k not in G[0][1] and k not in T:G[3 if k in say else 1][1].append(k)
if sys.argv[1:]:
    was=json.loads(re.search(r'id="ownvoice">(.*?)</script>',open(sys.argv[1],encoding='utf8').read(),re.S)[1]);new=[k for k in O if k not in was]
    G=[['חדש',new]]+[[t,[k for k in L if k not in new]] for t,L in G]
css=h[h.index('<style>'):h.index('</style>')]+'''.items button{position:relative}.items .bad{background:#a3123f;color:#fff}.mode{display:grid;grid-template-columns:1fr 1fr;gap:8px;position:sticky;top:0;background:var(--bg);padding-block:12px;z-index:2}.mode button{min-height:52px;border-radius:16px;background:var(--soft);font-weight:700}.mode [aria-pressed=true]{background:var(--pink);color:#fff}</style>'''
page='''<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>בדיקת הקול של ארייה</title>
<meta name="claude:search" content="Hebrew listening checklist for the voice clips of a children's reading game: syllables, words, sentences and short phrases. The listener taps to hear each clip, marks the ones that sound wrong and copies a list. Bright page in pink and teal.">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Hebrew:wght@500;700;800&display=swap">
'''+css+'''</head><body><header><h1>כל מה שארייה אומרת</h1><p>לחיצה משמיעה. כשמשהו נשמע לא נכון, עוברים ל"לסמן בעיה" ולוחצים עליו. בסוף מעתיקים את הרשימה.</p></header>
<main><div class="mode"><button id="m0" aria-pressed="true">להקשיב</button><button id="m1" aria-pressed="false">לסמן בעיה</button></div><div id="list"></div>
<h2>מה סומן</h2><textarea id="sum" readonly aria-label="סיכום"></textarea><button class="go" id="copy">להעתיק סיכום</button></main>
<script>{const O=/*O*/,G=/*G*/;
const $=i=>document.getElementById(i),au=new Audio();let bad=new Set(),mode=0,run=0;try{bad=new Set(JSON.parse(localStorage.getItem('voicebad'))||[])}catch{}
$('list').innerHTML=G.map(([t,L],g)=>`<h2>${t}</h2><button class="go" data-g="${g}">להשמיע ברצף</button><div class="items" style="margin-top:12px">${L.map(([k,s])=>`<button data-k="${k}">${s}</button>`).join('')}</div>`).join('');
const N=Object.fromEntries(G.flatMap(x=>x[1])),B=k=>[...document.querySelectorAll('[data-k]')].find(b=>b.dataset.k===k);
const draw=()=>{document.querySelectorAll('[data-k]').forEach(b=>b.classList.toggle('bad',bad.has(b.dataset.k)));$('sum').value=bad.size?'לתקן: '+[...bad].map(k=>N[k]).join(', '):'הכול נשמע טוב';[0,1].forEach(i=>$('m'+i).setAttribute('aria-pressed',i===mode))};
const play=k=>new Promise(r=>{document.querySelectorAll('.on').forEach(x=>x.classList.remove('on'));const b=B(k),end=()=>{b.classList.remove('on');r()};b.classList.add('on');au.onended=au.onerror=end;au.src='data:audio/mpeg;base64,'+O[k];au.play().catch(end)});
document.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset,id=++run;
 if(b.id==='m0'||b.id==='m1'){mode=+b.id[1];draw()}
 else if(d.k){if(mode){bad.has(d.k)?bad.delete(d.k):bad.add(d.k);try{localStorage.setItem('voicebad',JSON.stringify([...bad]))}catch{}$('copy').textContent='להעתיק סיכום';draw()}play(d.k)}
 else if(d.g){for(const[k]of G[d.g][1]){await play(k);if(id!==run)return;await new Promise(r=>setTimeout(r,350));if(id!==run)return}}
 else if(b.id==='copy'){const sel=()=>{$('sum').focus();$('sum').select();b.textContent='הטקסט מסומן, אפשר להעתיק'};navigator.clipboard?.writeText($('sum').value).then(()=>b.textContent='הועתק',sel)??sel()}});
draw()}</script></body></html>'''
os.makedirs('review',exist_ok=True);open('review/index.html','w',encoding='utf8').write(page.replace('/*O*/',json.dumps(O,ensure_ascii=False)).replace('/*G*/',json.dumps([[t,[[k,show(k)] for k in L]] for t,L in G],ensure_ascii=False)))
print([(t,len(L)) for t,L in G])
