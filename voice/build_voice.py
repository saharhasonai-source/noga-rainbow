"""Builds the game voice from words/ (needs ffmpeg with rubberband; pip install pyworld soundfile numpy).
Next step: python3 embed.py"""
import json,unicodedata,subprocess,numpy as np,soundfile as sf
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
H='';NF=lambda w:unicodedata.normalize('NFD',w)
have=json.load(open(H+'have.json'));BY={}
for i,w in have.items():BY.setdefault(w,i)
os.makedirs('build',exist_ok=True)
def L(w):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',H+f'words/{BY[NF(w)]}.mp3','-ar','24000','-ac','1','build/_c.wav']);return sf.read('build/_c.wav')[0]
import re,base64,os,sys
import pyworld as pw
S=24000
def cut(w,a=0,b=None,fi=.004,fo=.012):
    x=L(w)[int(a*S):int(b*S) if b else None].copy();n,m=int(fi*S),int(fo*S)
    if a:x[:n]*=np.linspace(0,1,n)
    if b:x[-m:]*=np.linspace(1,0,m)
    return x
def join(*P,xf=.012):
    y=P[0]
    for p in P[1:]:
        n=int(xf*S);w=np.linspace(0,1,n);y=np.r_[y[:-n],y[-n:]*(1-w)+p[:n]*w,p[n:]]
    return y
def raw(w,a,b=None):return L(w)[int(a*S):int(b*S) if b else None]
def shape(x,seg):
    # seg: (end time, stretch, pitch) for each part, through the WORLD vocoder
    x=x.astype(np.float64);f,t=pw.harvest(x,S,f0_floor=80,f0_ceil=350);sp=pw.cheaptrick(x,f,t,S);ap=pw.d4c(x,f,t,S)
    idx=[];fs=[];a=0
    for e,k,p in seg:
        b=min(len(f),int(e*200));m=max(1,int((b-a)*k));idx+=list(np.linspace(a,b-1,m));fs+=[p]*m;a=b
    idx=np.array(idx);fs=np.convolve(np.pad(np.array(fs,float),8,'edge'),np.ones(17)/17,'valid');n=np.round(idx).astype(int)
    lo=np.floor(idx).astype(int);hi=np.minimum(lo+1,len(f)-1);r=(idx-lo)[:,None]
    return pw.synthesize(f[n]*fs,np.ascontiguousarray(np.exp((1-r)*np.log(sp[lo])+r*np.log(sp[hi]))),np.ascontiguousarray((1-r)*ap[lo]+r*ap[hi]),S)
def slow(x,k):
    if k==1:return x
    sf.write('build/_a.wav',x,S);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','build/_a.wav','-af',FIL.format(k),'build/_b.wav'],check=True);return sf.read('build/_b.wav')[0]
FIL='rubberband=tempo={}:transients=crisp:pitchq=quality' if 'rubberband' in subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout else 'atempo={}'
ABA=shape(raw('רַבָּה',.055),[(.075,1.7,1.12),(.175,.9,1.0),(9,.85,.85)])
SABA=shape(join(raw('סַבָּל',0,.275),raw('רַבָּה',.18)),[(.15,1,1),(.225,1.6,1.1),(.325,.85,1),(9,.85,.86)])
BANANA=shape(join(raw('בָּנָה',0,.255),raw('רְנָנָה',.205)),[(.08,1,1),(.2,.75,.97),(.30,.9,1.02),(.365,2.1,1.12),(.475,.85,1),(9,.7,.86)])
ha=lambda:cut('הַ',0,.15);ba=lambda:cut('בַּ',0,.215)
pre=lambda p,x:join(p,x,xf=.014)
SY={'אa':L('אָע'),'בa':L('בָּהּ'),'גa':L('גַּע'),'דa':L('דַּע'),'לa':L('לָהּ'),'מa':L('מָה'),'יa':L('יָהּ'),'סa':cut('חָסָה',.185),'שa':cut('קָשָׁה',.125),'תa':L('תָּא'),'נa':L('נָא'),'הa':L('הָהּ'),'רa':L('רָע'),'פa':cut('צִפָּה',.31),
'אi':L('אִי'),'בi':L('בִּי'),'גi':cut('חַגִּי',.25),'דi':L('דִּי'),'לi':L('לִי'),'מi':L('מִי'),'סi':cut('סוּסִי',.268),'שi':cut('אִישִׁי',.085),'תi':cut('אִתִּי',.205),'נi':cut('אֲנִי',.068),'הi':L('הִי'),'רi':L('רִי'),'פi':L('פִּי')}
N={'דג':L('דָּג'),'גג':L('גַּג'),'אבא':ABA,'גל':L('גַּל'),'גמל':L('גָּמָל'),'יד':L('יָד'),'סל':L('סַל'),'סבא':SABA,'שבת':L('שַׁבָּת'),'בת':L('בַּת'),'בננה':BANANA,'מתנה':L('מַתָּנָה'),'פרה':L('פָּרָה'),'הר':L('הַר'),'סיר':L('סִיר'),'פיל':cut('הַפִּיל',.172),'סירה':L('סִּרָה'),'שיר':L('שִׁיר'),'לב':L('לֵב'),'לילה':L('לַיְלָה'),'תפוח':L('תַּפּוּחַ'),'נחש':L('נָחָשׁ'),'רגלים':L('רַגְלַיִם')}
G={**N,'בא':L('בָּא'),'שר':L('שָׁר'),'בסל':pre(ba(),L('סַל')),'בהר':pre(ba(),L('הַר')),'בסירה':pre(ba(),L('סִּרָה')),'הפיל':L('הַפִּיל')}
for w in('בננה','מתנה','בת','דג','פרה','גמל'):G['ה'+w]=pre(ha(),N[w])
SENT=[a for a,_ in json.load(open('sent.json'))['sent']]
SAY={'שמעו':[L('שִׁמְעוּ')],'מה זה?':[L('מַה'),L('זֶה')],'בנו':[L('בְּנוּ')],'זכרו':[L('זִכְרוּ')],'כתבו':[L('כִּתְבוּ')],'קראו':[L('קִרְאוּ')],'אות חדשה':[L('אֹות'),L('חֲדָשָׁה')],'כל הכבוד':[L('כָּל'),pre(ha(),L('כָּבֹוד'))],'טוב מאוד':[L('טֹוב'),L('מְאֹד')],'יפה מאוד':[L('יָפֶה'),L('מְאֹד')],'עולם חדש':[L('עֹולָם'),L('חָדָשׁ')],'מתנה!':[L('מַתָּנָה')],'שלום':[L('שָׁלֹום')]}
def edge(x):
    e=np.abs(x);q=np.where(e>.006*e.max())[0];x=x[max(0,q[0]-120):q[-1]+240].copy();x[:96]*=np.linspace(0,1,96);x[-480:]*=np.linspace(1,0,480)
    f=np.array([np.sqrt(np.mean(x[i:i+480]**2)) for i in range(0,max(1,len(x)-480),240)]);a=f[f>.15*f.max()];return x*.15/np.sqrt(np.mean(a**2))
def lim(x):return np.tanh(x*1.05)/1.05
OUT={};TM={}
Z=lambda t:np.zeros(int(t*S))
for k,x in SY.items():OUT[k]=lim(np.r_[Z(.04),edge(slow(x,.78)),Z(.08)])
for k,x in N.items():OUT[k]=lim(np.r_[Z(.04),edge(slow(x,.84)),Z(.08)])
def seq(P,k,gap):
    y=[Z(.04)];t=.04;T=[]
    for p in P:
        p=edge(slow(p,k));T.append(round(t,2));y+=[p,Z(gap)];t+=len(p)/S+gap
    return lim(np.concatenate(y)),T
for s in SENT:OUT[s],TM[s]=seq([G[w] for w in s.split()],.86,.1)
for s,P in SAY.items():OUT[s],_=seq(P,.92,.05)
if __name__=='__main__':
    os.makedirs('build',exist_ok=True);D={}
    for i,(k,x) in enumerate(OUT.items()):
        f=f'build/{i}';sf.write(f+'.wav',x,S);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.wav','-b:a','64k',f+'.mp3'],check=True);D[k]=base64.b64encode(open(f+'.mp3','rb').read()).decode()
    json.dump(D,open('build/voice.json','w'),ensure_ascii=False);json.dump(TM,open('build/times.json','w'),ensure_ascii=False);json.dump(list(OUT),open('build/keys.json','w'),ensure_ascii=False)
    print(FIL,len(D),sum(map(len,D.values()))//1024,'KB','peak',max(np.abs(x).max() for x in OUT.values()));print({k:round(len(x)/S,2) for k,x in OUT.items() if len(k)==2})
