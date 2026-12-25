"""The game's voice: BlueTTS, voice "maya" (chosen by the owner). Three steps, run from a folder outside the repo
that holds the weights (see gen.py):
  build.py make    several takes of every clip -> takes/
  build.py pick    transcribes the takes, keeps the best one -> picks.json (saved here, next to this file)
  build.py final   writes voice/build/voice.json and times.json from picks.json. Then: python3 voice/embed.py
Clips already in picks.json are kept as they are, and only new ones are transcribed.
A clip that sounds wrong: change its phonemes, or set its take in picks.json by hand. To choose again, delete its entry
there and its files in takes/. Then run the steps again."""
import base64,json,os,re,subprocess,sys,numpy as np,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);S=44100;TAKES=range(1,6)
C=dict(zip('אבגדלמיסשתנהרפ','ʔ b ɡ d l m j s ʃ t n h ʁ p'.split()))
# worlds 7 to 12. F is the soft פ. ט ע ק, and the soft ב and כ, sound like ת א כ ו ח and share their clips (SAME in index.html)
C2=dict(zip('וחזכצF','v χ z k ts f'.split()))
SY={**{k+v:c+'ˈ'+v for v in'ai' for k,c in C.items()},**{k+v:c+'ˈ'+v for v in'oeu' for k,c in C.items()},**{k+v:c+'ˈ'+v for v in'aioeu' for k,c in C2.items()}}
N={'דג':'dˈaɡ','גג':'ɡˈaɡ','אבא':'ʔˈaba','גל':'ɡˈal','גמל':'ɡamˈal','יד':'jˈad','סל':'sˈal','סבא':'sˈaba','שבת':'ʃabˈat','בת':'bˈat','בננה':'banˈana','מתנה':'matanˈa','פרה':'paʁˈa','הר':'hˈaʁ','סיר':'sˈiʁ','פיל':'pˈil','סירה':'siʁˈa','שיר':'ʃˈiʁ','לב':'lˈev','לילה':'lˈajla','תפוח':'tapˈuaχ','נחש':'naχˈaʃ','רגלים':'ʁaɡlˈajim',
'בד':'bˈad','גמד':'ɡamˈad','אגס':'ʔaɡˈas','דיג':'dajˈaɡ','איל':'ʔajˈal','מגש':'maɡˈaʃ','במה':'bamˈa','גבה':'ɡabˈa','גלש':'ɡalˈaʃ','נהר':'nahˈaʁ','פנס':'panˈas','מפה':'mapˈa','תמר':'tamˈaʁ','ספה':'sapˈa','נגר':'naɡˈaʁ','ספר':'sapˈaʁ',
'אמא':'ʔˈima','בית':'bˈajit','דירה':'diʁˈa','גיר':'ɡˈiʁ','גינה':'ɡinˈa','פיתה':'pˈita','אביר':'ʔabˈiʁ','ספיר':'sapˈiʁ','תיש':'tˈajiʃ','תירס':'tˈiʁas','סינר':'sinˈaʁ','אי':'ʔˈi','ידית':'jadˈit','ריס':'ʁˈis',
'ים':'jˈam','שור':'ʃˈoʁ','יונה':'jonˈa','לימון':'limˈon','רימון':'ʁimˈon','וילון':'vilˈon','בלון':'balˈon','סבון':'sabˈon','מסור':'masˈoʁ',
'נר':'nˈeʁ','שן':'ʃˈen','דלת':'dˈelet','גשם':'ɡˈeʃem','רגל':'ʁˈeɡel','דגל':'dˈeɡel','ילד':'jˈeled','שמש':'ʃˈemeʃ','שלג':'ʃˈeleɡ','פה':'pˈe',
'סוס':'sˈus','תות':'tˈut','שום':'ʃˈum','בול':'bˈul','תנור':'tanˈuʁ','נורה':'nuʁˈa',
'חתול':'χatˈul','חלון':'χalˈon','חוט':'χˈut','טלה':'talˈe','עוגה':'ʔuɡˈa','שעון':'ʃaʔˈon','חלה':'χalˈa','מיטה':'mitˈa','עין':'ʔˈajin','לחם':'lˈeχem','נעל':'nˈaʔal','עלה':'ʔalˈe','טיל':'tˈil','פרח':'pˈeʁaχ',
'כדור':'kadˈuʁ','כיסא':'kisˈe','זר':'zˈeʁ','תיק':'tˈik','מלך':'mˈeleχ','קשת':'kˈeʃet','תפוז':'tapˈuz','כוס':'kˈos','כתר':'kˈeteʁ','קיפוד':'kipˈod','תינוק':'tinˈok','מסוק':'masˈok','כרית':'kaʁˈit',
'עץ':'ʔˈets','צב':'tsˈav','אף':'ʔˈaf','קוף':'kˈof','כלב':'kˈelev','דוב':'dˈov','ציפור':'tsipˈoʁ','כוכב':'koχˈav','סֵפר':'sˈefeʁ','כף':'kˈaf','חלב':'χalˈav','ביצה':'bejtsˈa','צלחת':'tsalˈaχat','חץ':'χˈets','ליצן':'lejtsˈan','תוף':'tˈof'}
G={**N,'בא':'bˈa','שר':'ʃˈaʁ','בסל':'basˈal','בהר':'bahˈaʁ','בסירה':'basiʁˈa',**{'ה'+w:'ha'+N[w] for w in('בננה','מתנה','בת','דג','פרה','גמל','פיל','יונה','שור','לימון','בלון','ילד','שמש','דגל','סוס','תות','טלה','לחם','מלך','כדור','קיפוד','כלב','קוף','ציפור','דוב')},'החתול':'heχatˈul','במיטה':'bamitˈa','בעץ':'baʔˈets'}
SENT={a:' '.join(G[w] for w in a.split()) for a,_ in json.load(open(HERE+'/../sent.json',encoding='utf8'))['sent']}
SENT|={a:' '.join(G[w] for w in a.split()) for a in 'היונה בסירה|השור בא|הלימון בסל|הבלון בסירה|הילד בא|הילד שר שיר|הדגל בהר|הסוס בהר|התות בסל|הסוס שר שיר|החתול במיטה|הטלה במיטה|הלחם בסל|הסוס במיטה|המלך במיטה|הכדור בסל|המלך שר שיר|הקיפוד בסירה|הכלב במיטה|הקוף בסירה|הציפור בעץ|הקוף בעץ|החתול בעץ|הדוב במיטה'.split('|')}
SAY={'שמעו':'ʃimʔˈu','מה זה?':'mˈa zˈe?','בנו':'bnˈu','זכרו':'ziχʁˈu','כתבו':'kitvˈu','קראו':'kiʁʔˈu','אות חדשה':'ʔˈot χadaʃˈa','כל הכבוד':'kˈol hakavˈod!','טוב מאוד':'tˈov meʔˈod!','יפה מאוד':'jafˈe meʔˈod!','עולם חדש':'ʔolˈam χadˈaʃ!','מתנה!':'matanˈa!','שלום':'ʃalˈom!','לילה טוב':'lˈajla tˈov!','באיזה צליל מתחילה המילה?':'beʔˈeze tslˈil matχilˈa hamilˈa?',
# the story, one line for each world (TALE in index.html)
'הקשת של ארייה נעלמה! בואו נחפש אותה.':'hakˈeʃet ʃel ʔˈaʁja neʔelmˈa! bˈoʔu neχapˈes ʔotˈa','ארייה הגיעה לים. החול חם והגלים גבוהים.':'ʔˈaʁja hiɡˈiʔa lajˈam. haχˈol χˈam vehaɡalˈim ɡvohˈim','השמש שוקעת, וארייה ממשיכה לחפש.':'haʃˈemeʃ ʃokˈaʔat, veʔˈaʁja mamʃiχˈa leχapˈes','בארץ הממתקים הכול מתוק. אולי גם הקשת?':'beʔˈeʁets hamamtakˈim hakˈol matˈok. ʔulˈaj ɡˈam hakˈeʃet?','ארייה מטפסת על הר גבוה מאוד.':'ʔˈaʁja metapˈeset ʔal hˈaʁ ɡavˈoa meʔˈod','בעולם הקסם הכול נוצץ.':'beʔolˈam hakˈesem hakˈol notsˈets',
'בגן פורחים פרחים, וציפורים שרות.':'baɡˈan poʁχˈim pʁaχˈim, vetsipoʁˈim ʃaʁˈot','יורד שלג לבן, ולארייה קצת קר.':'joʁˈed ʃˈeleɡ lavˈan, uleʔˈaʁja ktsˈat kˈaʁ','בחווה כולם רוצים לעזור לארייה.':'baχavˈa kulˈam ʁotsˈim laʔazˈoʁ leʔˈaʁja','העיר גדולה, ויש בה הרבה חלונות.':'haʔˈiʁ ɡdolˈa, vejˈeʃ bˈa haʁbˈe χalonˈot','בארמון גר מלך נחמד עם כתר זהב.':'baʔaʁmˈon ɡˈaʁ mˈeleχ neχmˈad ʔim kˈeteʁ zahˈav','נשאר רק חלק אחד! ארייה כמעט בבית.':'niʃʔˈaʁ ʁˈak χˈelek ʔeχˈad! ʔˈaʁja kimʔˈat babˈajit',
'ארייה גדלה!':'ʔˈaʁja ɡadlˈa!','הביצה בקעה!':'habejtsˈa bakʔˈa!','מי שם בתוך הביצה?':'mˈi ʃˈam betˈoχ habejtsˈa?','ביצה חדשה! מי יצא ממנה?':'bejtsˈa χadaʃˈa! mˈi jetsˈe mimˈena?','שלום, אני דני!':'ʃalˈom! ʔanˈi dˈani!','דני גדל!':'dˈani ɡadˈal!','שלום, אני מיצי!':'ʃalˈom! ʔanˈi mˈitsi!','מיצי גדלה!':'mˈitsi ɡadlˈa!','שלום, אני לולי!':'ʃalˈom! ʔanˈi lˈuli!','לולי גדלה!':'lˈuli ɡadlˈa!','שלום, אני רוני!':'ʃalˈom! ʔanˈi ʁˈoni!','רוני גדל!':'ʁˈoni ɡadˈal!','שלום, אני עופר!':'ʃalˈom! ʔanˈi ʔˈofeʁ!','עופר גדל!':'ʔˈofeʁ ɡadˈal!','שלום, אני פיני!':'ʃalˈom! ʔanˈi pˈini!','פיני גדל!':'pˈini ɡadˈal!','בחרו מתנה!':'bχaʁˈu matanˈa!','איזה יופי!':'ʔˈejze jˈofi!','ועוד מישהו הצטרף למסע!':'veʔˈod mˈiʃehu hitstaʁˈef lamasˈa!','מי מצא חלק מהקשת?':'mˈi matsˈa χˈelek mehakˈeʃet?','עוד חלק חזר לקשת!':'ʔˈod χˈelek χazˈaʁ lakˈeʃet!','הקשת שלמה! כל הכבוד לכם!':'hakˈeʃet ʃlemˈa! kˈol hakavˈod laχˈem!'}
ALL={**SY,**N,**SENT,**SAY};K=list(ALL);SPEED=lambda k:.75 if k in SY else .8
from gen import edge
PF=HERE+'/picks.json';OLD=json.load(open(PF,encoding='utf8')) if os.path.exists(PF) else {}
def wav(i,s):return f'takes/{K[i].encode().hex()}_{s}.wav'
def make():
    from blue_onnx import load_text_to_speech,load_voice_style
    os.makedirs('takes',exist_ok=True);t=load_text_to_speech('m/onnx',config_path='m/onnx/tts.json',precision='fp32');st=load_voice_style(['m/voices/maya.json'])
    for i,k in enumerate(K):
        p=ALL[k]
        for s in [OLD[k]['take']] if k in OLD else TAKES:
            if os.path.exists(wav(i,s)):continue
            np.random.seed(s);w,_=t(p if p[-1] in'!?' else p+'.',lang='he',style=st,total_step=8,speed=SPEED(k),text_is_phonemes=True);sf.write(wav(i,s),edge(np.asarray(w).ravel()),S)
SAME=str.maketrans('עהטקךםןףץ','אאתככמנפצ')
def norm(x):return re.sub('[^א-ת ]','',x).translate(SAME).strip()
def heard(k,x):
    x=norm(x)
    if k in SY:
        c=norm({'F':'פ'}.get(k[0],k[0]));first=x[:1]==c or (k[0]=='ס' and x[:1]=='ש' and k[1]=='i')
        return first and len(x)<=4 and (('י' in x[1:]) if k[1]=='i' else ('ו' in x[1:]) if k[1] in'ou' else ('י' not in x))
    return x==norm(k)
def pitch(x):
    f=[]
    for a in range(0,len(x)-2048,1024):
        w=x[a:a+2048]*np.hanning(2048)
        if np.sqrt(np.mean(w**2))<.03:continue
        r=np.fft.irfft(np.abs(np.fft.rfft(w,8192))**2)[:2048];q=np.argmax(r[S//350:S//90])+S//350
        if r[q]>.5*r[0]:f.append(S/q)
    return float(np.median(f)) if f else 0
def pick():
    from faster_whisper import WhisperModel
    m=WhisperModel('w',device='cpu',compute_type='int8',cpu_threads=4);L=[]
    new=[i for i,k in enumerate(K) if k not in OLD]
    groups=[g[a:a+9] for g in([i for i in new if K[i] in SY],[i for i in new if K[i] not in SY and K[i] not in SENT],[i for i in new if K[i] in SENT]) for a in range(0,len(g),9)]
    R={i:{} for i in new}
    for s in TAKES:
        for g in groups:
            y=[np.zeros(S//2)];t=.5;sp=[]
            for i in g:x,_=sf.read(wav(i,s));sp.append((t,t+len(x)/S));y+=[x,np.zeros(S*5//4)];t+=len(x)/S+1.25
            sf.write('_a.wav',np.concatenate(y),S);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','_a.wav','-ar','16000','_b.wav'],check=True)
            o=[[] for _ in g]
            for z in m.transcribe(sf.read('_b.wav',dtype='float32')[0],language='he',beam_size=3,word_timestamps=True,condition_on_previous_text=False)[0]:
                for w in z.words:
                    c=(w.start+w.end)/2;j=min(range(len(g)),key=lambda j:max(sp[j][0]-c,c-sp[j][1],0));o[j].append((w.word.strip(' ,.-!?'),round(w.start-sp[j][0],2)))
            for j,i in enumerate(g):
                x,_=sf.read(wav(i,s));txt=' '.join(w for w,_ in o[j]);R[i][s]=dict(heard=txt,ok=heard(K[i],txt),dur=round(len(x)/S,2),hz=round(pitch(x)),at=[a for _,a in o[j]])
            print(s,g[0],flush=True)
    P={k:v for k,v in OLD.items() if k in ALL}
    for i in new:
        k=K[i];T=R[i];d=np.median([v['dur'] for v in T.values()]);good=[s for s in T if T[s]['ok']]
        cost=lambda s:abs(np.log(T[s]['dur']/d))*2+abs(np.log(max(T[s]['hz'],1)/185))
        b=min(good or T,key=cost);P[k]=dict(take=b,good=len(good),**T[b],all=[T[s]['heard'] for s in T])
    json.dump(P,open(HERE+'/picks.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    for k,v in P.items():
        if k not in OLD and v['good']<3:print(k,v['good'],v['all'])
def cuts(x,at,n):
    # word starts in a sentence: the quietest 10 ms near the time the transcriber gave
    e=np.array([np.sqrt(np.mean(x[a:a+S//100]**2)) for a in range(0,len(x)-S//100,S//200)]);T=[.04]
    for t in at[1:n]:
        a=max(0,int((t-.12)*200));b=min(len(e),int((t+.12)*200));T.append(round((a+int(np.argmin(e[a:b])))/200+.04,2))
    return T
def final():
    P=json.load(open(HERE+'/picks.json',encoding='utf8'));D={};TM={};B=HERE+'/../build';os.makedirs(B,exist_ok=True)
    for i,k in enumerate(K):
        x,_=sf.read(wav(i,P[k]['take']));n=len(k.split())
        if k in SENT:
            assert len(P[k]['at'])==n,k;TM[k]=cuts(x,P[k]['at'],n)
        sf.write('_a.wav',np.r_[np.zeros(int(.04*S)),x,np.zeros(int(.06*S))],S)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','_a.wav','-ar','24000','-ac','1','-map_metadata','-1','-b:a','64k','_c.mp3'],check=True);D[k]=base64.b64encode(open('_c.mp3','rb').read()).decode()
    json.dump(D,open(B+'/voice.json','w'),ensure_ascii=False);json.dump(TM,open(B+'/times.json','w'),ensure_ascii=False);print(len(D),sum(map(len,D.values()))//1024,'KB',TM)
if __name__=='__main__':
    {'make':make,'pick':pick,'final':final}[sys.argv[1]]()
