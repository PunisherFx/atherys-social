"""python photos.py <nom> [dossier du modèle de voix] : lit photos/<nom>.json, dit chaque phrase, cale la vidéo sur la voix et mixe le son.
Écrit photos/<nom>/ : NN.wav, temps.json, son.wav. Une phrase déjà dite n'est pas refaite."""
import sys,json,os,numpy as np,soundfile as sf
from sons import *
nom=sys.argv[1];ST=sys.argv[2] if len(sys.argv)>2 else 'voix/st3';D=f'photos/{nom}/';os.makedirs(D,exist_ok=True)
J=json.load(open(f'photos/{nom}.json'));A=json.load(open(D+'dit.json')) if os.path.exists(D+'dit.json') else {};T=None;q=.12;C=[];V=[];e=[]
for i,s in enumerate(J['scenes']):
    f=f'{D}{i:02}.wav'
    if A.get(str(i))!=s['voix'] or not os.path.exists(f):
        if T is None:from supertonic import TTS;T=TTS(model='supertonic-3',model_dir=ST,intra_op_num_threads=2);st=T.get_voice_style('M1')
        w=np.asarray(T.synthesize(s['voix'],st,total_steps=12,speed=1.12,lang='fr')[0]).squeeze();k=np.where(abs(w)>.012)[0];w=w[max(0,k[0]-1300):k[-1]+2600];sf.write(f,w/abs(w).max()*.85,R);A[str(i)]=s['voix']
    d=sf.info(f).duration;a=q-.12;V.append((f,q));fin=q+d+(1.1 if i==len(J['scenes'])-1 else .14);C.append([round(a,3),round(fin-.12 if i<len(J['scenes'])-1 else fin,3)]);dur=C[-1][1]-a
    if i:e+=[(a-.08,souffle(.28),.32)]
    e+=[(a+.03,boum(95 if s.get('numero') else 80,.35),.5 if s.get('numero') else .3)]
    if 'allume' in s:e.append((a+dur*s['allume'],bip(1250,.35),.32))
    for k in range(len(s.get('grille',()))):e.append((a+.1+k*.13,bip(700+110*k,.09),.2))
    for k in range(len(s.get('cartes',()))):e.append((a+s.get('des',.1)+k*s.get('pas',.3),bip(700+110*k,.09),.25))
    for k in range(s.get('suite',0)):e.append((a+.1+k*.13,bip(700+110*k,.09),.2))
    if s.get('avale'):e+=[(a+.15,souffle(.6,300,3200),.5),(a+.8,clang(),.4)]
    if s.get('garde') or s.get('fin') or s.get('marque'):e+=[(a+.35,clang(),.35),(a+.35,bip(1700,.4),.3)]
    q=fin
json.dump(A,open(D+'dit.json','w'),ensure_ascii=False,indent=1);N=int(np.ceil(C[-1][1]*30));json.dump({'images':N,'scenes':C},open(D+'temps.json','w'));mixe(N/30,e,V,D+'son.wav');print(N/30,'s')
