"""BlueTTS samples for the voice choice (stage 2). Run from a folder outside the repo that holds the weights:
pip install blue-onnx==3.1.0 soundfile; put onnx/ and voices/ of huggingface.co/notmax123/BlueV3-onnx (v3.0.1) in ./m
python3 <repo>/voice/blue/gen.py noa maya tamar shira  ->  out/<voice>_<seed>_<item>.wav. Same seed, same audio.
"now" is the game's current voice. asr.py checks the clips with ivrit-ai/whisper-large-v3-turbo-ct2 (in ./w).
page.py builds the blind page and holds its key and the chosen seeds."""
import sys,os,json,re,base64,subprocess,numpy as np,soundfile as sf
from blue_onnx import load_text_to_speech,load_voice_style
ITEMS=[('לָ','לa','lˈa'),('רָ','רa','ʁˈa'),('בָּ','בa','bˈa'),('שָׁ','שa','ʃˈa'),('תָּ','תa','tˈa'),('סִי','סi','sˈi'),
('אבא','אבא','ʔˈaba'),('סבא','סבא','sˈaba'),('בננה','בננה','banˈana'),('גמל','גמל','ɡamˈal'),('לילה','לילה','lˈajla'),('קראו','קראו','kiʁʔˈu'),
('הפרה בהר','הפרה בהר','hapaʁˈa bahˈaʁ'),('סבא שר שיר','סבא שר שיר','sˈaba ʃˈaʁ ʃˈiʁ'),('המתנה בסל','המתנה בסל','hamatanˈa basˈal')]
S=44100
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def edge(x):
    e=np.abs(x);q=np.where(e>.012*e.max())[0];k=S//1000;x=x[max(0,q[0]-15*k):q[-1]+40*k].copy();n=4*k;x[:n]*=np.linspace(0,1,n);x[-20*k:]*=np.linspace(1,0,20*k)
    f=np.array([np.sqrt(np.mean(x[i:i+20*k]**2)) for i in range(0,max(1,len(x)-20*k),10*k)]);a=f[f>.15*f.max()];return np.tanh(x*.15/np.sqrt(np.mean(a**2))*1.05)/1.05
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    t=load_text_to_speech('m/onnx',config_path='m/onnx/tts.json',precision='fp32')
    for v in sys.argv[1:]:
        st=load_voice_style([f'm/voices/{v}.json'])
        for s in range(1,6):
            for i,(_,_,p) in enumerate(ITEMS):
                np.random.seed(s);w,_=t(p+'.',lang='he',style=st,total_step=8,speed=.85,text_is_phonemes=True)
                sf.write(f'out/{v}_{s}_{i}.wav',edge(np.asarray(w).ravel()),S)
    if 'noa' in sys.argv:
        O=json.loads(re.search(r'id="ownvoice">(.*?)</script>',open(R+'/index.html',encoding='utf8').read(),re.S)[1])
        for i,(_,k,_) in enumerate(ITEMS):open('_o.mp3','wb').write(base64.b64decode(O[k]));subprocess.run(['ffmpeg','-y','-loglevel','error','-i','_o.mp3','-ar',str(S),'-ac','1',f'out/now_1_{i}.wav'],check=True)
