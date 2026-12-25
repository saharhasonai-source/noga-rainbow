import subprocess,numpy as np,soundfile as sf,json,glob,re
from faster_whisper import WhisperModel
from gen import ITEMS
m=WhisperModel('w',device='cpu',compute_type='int8',cpu_threads=4);R={}
runs=sorted({f.split('/')[1].rsplit('_',1)[0] for f in glob.glob('out/*.wav')})
for r in runs:
  for name,ix in(('syl',range(6)),('txt',range(6,15))):
    y=[np.zeros(22050)];sp=[]
    t=.5
    for i in ix:
        x,_=sf.read(f'out/{r}_{i}.wav');sp.append((t,t+len(x)/44100));y+=[x,np.zeros(44100)];t+=len(x)/44100+1
    sf.write('_a.wav',np.concatenate(y),44100)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','_a.wav','-ar','16000','_b.wav'],check=True);seg,_=m.transcribe(sf.read('_b.wav',dtype='float32')[0],language='he',beam_size=3,word_timestamps=True,condition_on_previous_text=False)
    o=['' for _ in ix]
    for g in seg:
        for w in g.words:
            c=(w.start+w.end)/2;j=min(range(len(sp)),key=lambda j:max(sp[j][0]-c,c-sp[j][1],0));o[j]+=w.word
    R[r+' '+name]=o;print(r,name,' | '.join(o),flush=True)
json.dump(R,open('asr.json','w'),ensure_ascii=False)
