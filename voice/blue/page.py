import json,base64,os,subprocess
from collections import OrderedDict
KEY=['tamar','now','noa','shira','maya'] # voice 1..5 on the page
SEED={'now':1,'noa':5,'maya':2,'shira':5,'tamar':1};OVER={('tamar',5):2}
T=['לָ','רָ','בָּ','שָׁ','תָּ','סִי','אַבָּא','סַבָּא','בָּנָנָה','גָּמָל','לַיְלָה','קִרְאוּ','הַפָּרָה בָּהָר','סַבָּא שָׁר שִׁיר','הַמַּתָּנָה בַּסַּל']
A=[]
for v in KEY:
    r=[]
    for i in range(15):
        f=f'out/{v}_{OVER.get((v,i),SEED[v])}_{i}.wav';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar','24000','-ac','1','-af','adelay=60','-map_metadata','-1','-b:a','64k','_c.mp3'],check=True);r.append(base64.b64encode(open('_c.mp3','rb').read()).decode())
    A.append(r)
H=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'page.html'),encoding='utf8').read().replace('/*T*/',json.dumps(T,ensure_ascii=False)).replace('/*A*/',json.dumps(A));os.makedirs('page',exist_ok=True);open('page/index.html','w',encoding='utf8').write(H);print(len(H))
