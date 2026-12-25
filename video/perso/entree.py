"""python entree.py image.png nom : image d'un personnage sur fond blanc -> entree.png (détouré, muscles bleus neutralisés, carré) et masque.png à regarder, et perso/<nom>-bleu.npz (muscles bleus)"""
import numpy as np,cv2,sys,os
from PIL import Image
a=np.array(Image.open(sys.argv[1]).convert('RGB'));H,W=a.shape[:2]
def dehors(f,tol,fixe,pts):
    f=f.copy();m=np.zeros((H+2,W+2),np.uint8)
    for p in pts:
        if m[p[1]+1,p[0]+1]==0 and a[p[1],p[0]].min()>225:cv2.floodFill(f,m,p,(0,255,0),(tol,)*3,(tol,)*3,4|cv2.FLOODFILL_MASK_ONLY|(cv2.FLOODFILL_FIXED_RANGE if fixe else 0))
    return m[1:-1,1:-1]
coins=[(3,3),(W-4,3),(3,H//2),(W-4,H//2),(3,H-4),(W-4,H-4)]
# sol et ombre compris ; points supplémentaires dans l'axe, entre les jambes
axe=[(W//2,int(H*k)) for k in(.62,.68,.75,.82,.88,.94)]+[(int(W*k),int(H*.88)) for k in(.2,.8)]
s=(dehors(cv2.bilateralFilter(a,7,12,5),1,False,coins+axe)==0).astype(np.uint8);s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((5,5)))
def seul(q):n,l,st,_=cv2.connectedComponentsWithStats(q.astype(np.uint8));return (l==1+st[1:,4].argmax()).astype(np.uint8)
s=cv2.morphologyEx(seul(s),cv2.MORPH_CLOSE,np.ones((9,9)));n,l,st,_=cv2.connectedComponentsWithStats(1-s)
for i in range(1,n):
    if st[i,4]<4000:s[l==i]=1
# mains : plus claires que le reste, reprises d'un détourage plus fin entre 40 % et 60 % de la hauteur
h=cv2.morphologyEx((dehors(a,2,True,coins)==0).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)));y=np.arange(H)[:,None];x=np.arange(W)[None];n,l,st,_=cv2.connectedComponentsWithStats((h*((y>H*.42)&(y<H*.56)&((x<W*.30)|(x>W*.69)))).astype(np.uint8))
for i in range(1,n):
    if st[i,4]>1500:s[l==i]=1
s=cv2.medianBlur(seul(s),5);A=a.astype(float);bleu=cv2.GaussianBlur(np.clip((A[...,2]-A[...,0]-25)/50,0,1),(0,0),1.2);G=A.mean(2);b=A[...,0]*.5+A[...,1]*.5
if (bleu>.9).sum()>500:G=G*(1-bleu)+np.clip(228+(b-np.percentile(b[bleu>.9],50))*1.1,60,252)*bleu
im=np.dstack([G]*3)*s[...,None]+255*(1-s[...,None]);ys,xs=np.where(s);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1];h,w=im.shape[:2];c=int(max(h,w)*1.2);o=np.full((c,c,3),255.);o[(c-h)//2:(c-h)//2+h,(c-w)//2:(c-w)//2+w]=im
Image.fromarray(o.clip(0,255).astype(np.uint8)).resize((1024,1024),Image.LANCZOS).save('entree.png');Image.fromarray(np.where(s[...,None]>0,a,[255,0,255]).astype(np.uint8)).save('masque.png')
B=cv2.morphologyEx((bleu>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9)));np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)),sys.argv[2]+'-bleu.npz'),b=(cv2.GaussianBlur(B.astype(float),(0,0),2.2)*255).astype(np.uint8),box=[xs.min(),ys.min(),xs.max(),ys.max()])
