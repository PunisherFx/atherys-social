"""python duel.py <reste> <modulo> : images du soulevé de terre roumain. L : 60 kg, M : 60 kg muscles allumés, H : 80 kg muscles allumés"""
from scene import *
import corps_ia,pose_ia,os,json
N_=36;k,m=int(sys.argv[1]),int(sys.argv[2]);seul=sys.argv[3:];D_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'images/roumain/');os.makedirs(D_,exist_ok=True)
P=corps_ia.perso();S=decor(760,1160,12);r60=barre(((.225,.05),));r80=barre(((.225,.05),(.18,.045)));eclaire();p=pose_ia.Pose(P);S.render.threads_mode='FIXED';S.render.threads=2
S.render.image_settings.file_format='WEBP';S.render.image_settings.quality=94;camera(112,5.0,1.0,.90,80);J={}
if k==0:
    for i in range(N_):
        b=pose_ia.roumain(p,i/(N_-1));J[i]={n:p.pt(*q).tolist() for n,q in dict(cou=('neck01',),bas=('spine05',),hL=('upperleg01.L',),gL=('lowerleg01.L',)).items()};J[i]['barre']=b.tolist()
    json.dump(dict(proj=projection(),pts=J),open(D_+'pts.json','w'))
L=[(s,i) for i in range(N_) for s in 'LMH']
for q,(s,i) in enumerate(L):
    n=f'{s}{i:02}'
    if (seul and n not in seul) or (not seul and q%m!=k) or os.path.exists(D_+n+'.webp'):continue
    b=pose_ia.roumain(p,i/(N_-1))
    for r,v in((r60,s!='H'),(r80,s=='H')):
        r.location=b
        for o in r.children:o.hide_render=not v
    regard(P,1 if s=='L' else .58,**({} if s=='L' else dict(fessier=1,ischio=1)));S.render.filepath=D_+n+'.webp';h=time.time();bpy.ops.render.render(write_still=True);print(n,round(time.time()-h,1),flush=True)
