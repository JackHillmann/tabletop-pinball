import base64,json,sys,os
d=sys.argv[1]
stl={n:base64.b64encode(open(os.path.join(d,'asm',n+'.stl'),'rb').read()).decode() for n in ('template','bracket','crank','link')}
stl['jig']=base64.b64encode(open(os.path.join(d,'..','..','stl','jig_flipper_left.stl'),'rb').read()).decode()
k=json.load(open(os.path.join(d,'k.json')))
s=open(os.path.join(d,'install_src.html'),encoding='utf-8').read()
s=s.replace('__STL_JSON__',json.dumps(stl)).replace('__K_JSON__',json.dumps(k))
open(os.path.join(d,'Flipper Drive Install.html'),'w',encoding='utf-8').write(s)
print(len(s))
