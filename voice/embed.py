"""Puts build/voice.json and build/times.json into ../index.html"""
import json,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('../index.html',encoding='utf8').read();D=json.load(open('build/voice.json',encoding='utf8'));T=json.load(open('build/times.json',encoding='utf8'))
a='<script type="application/json" id="ownvoice">';i=s.index(a)+len(a);j=s.index('</script>',i)
s=s[:i]+json.dumps(D,ensure_ascii=False).replace('", "','",\n"')+s[j:]
i=s.index(',TIMES=')+7;j=s.index(';\nlet track=null',i);s=s[:i]+json.dumps(T,ensure_ascii=False,separators=(',',':'))+s[j:]
open('../index.html','w',encoding='utf8').write(s);print(len(D),'clips embedded')
