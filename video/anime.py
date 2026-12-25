"""python anime.py <vue> <reste> <modulo> : rend les poses du squat (une par palier de profondeur) et les images allumées"""
from scene import *
import corps_ia,pose_ia as pose
import sys,os,json
N_=48;vue,k,m=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);D_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'images/squat/');os.makedirs(D_,exist_ok=True)
P=corps_ia.perso();S=decor(900,1600,12);r=barre();eclaire();p=pose.Pose(P);S.render.threads_mode='FIXED';S.render.threads=2
S.render.use_border=True;S.render.use_crop_to_border=False;S.render.border_min_x=.03;S.render.border_max_x=.97;S.render.border_min_y=.12;S.render.border_max_y=.86
camera(**VUES[vue]);S.view_layers[0].update()
if k==0:
    J={}
    for i in range(N_):
        b=pose.squat(p,i/(N_-1));J[i]={n:p.pt(*q).tolist() for n,q in dict(hL=('upperleg01.L',),gL=('lowerleg01.L',),cL=('foot.L',),oL=('toe2-1.L',),hR=('upperleg01.R',),gR=('lowerleg01.R',),cR=('foot.R',),oR=('toe2-1.R',),cou=('neck01',),bas=('spine05',)).items()};J[i]['barre']=b.tolist()
    json.dump(dict(proj=projection(),pts=J),open(D_+vue+'.json','w'))
L=[(f'{vue}{i:02}',i/(N_-1),1,{}) for i in range(N_)]
L=[x for x in dict(A=[('A_jambe',1,.4,dict(jambe=1)),('A_quad',1,.45,dict(quad=1))],B=[('B_quad',1,.45,dict(quad=1,fessier=1))])[vue]]+L
for q,(n,t,f,z) in enumerate(L):
    if q%m!=k or os.path.exists(D_+n+'.webp'):continue
    r.location=pose.squat(p,t);regard(P,f,**z);S.render.image_settings.file_format='WEBP';S.render.image_settings.quality=94;S.render.filepath=D_+n+'.webp';h=time.time();bpy.ops.render.render(write_still=True);print(n,round(time.time()-h,1),flush=True)
