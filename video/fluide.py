"""python fluide.py <dossier> <séries> [xN=4] : positions intermédiaires nettes entre deux poses calculées (suivi du mouvement, pas de fondu).
Écrit images/<dossier>-fluide/<série><nnn>.webp ; à relancer si les images changent (dossier non sauvegardé)."""
import cv2,sys,os,glob,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
cv2.setNumThreads(1);ICI=os.path.dirname(os.path.abspath(__file__))
def flux(a,b):
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(0);d.setVariationalRefinementIterations(10);g=lambda i:cv2.cvtColor(np.clip(255*(i/255.)**.6,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    return d.calc(g(a),g(b),None)
def entre(a,b,s,F,G):
    h,w=a.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    va=-(1-s)*s*F+s*s*G;vb=(1-s)**2*F-s*(1-s)*G;p=lambda i,v:cv2.remap(i,X+v[...,0],Y+v[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return np.clip((1-s)*p(a,va)+s*p(b,vb),0,255).astype(np.uint8)
def lit(d,n):return cv2.imread(f'{ICI}/images/{d}/{n}.webp')
if __name__=='__main__':
    d,series=sys.argv[1:3];K=int(sys.argv[3]) if len(sys.argv)>3 else 4;D=f'{ICI}/images/{d}-fluide/';os.makedirs(D,exist_ok=True);q=[cv2.IMWRITE_WEBP_QUALITY,93]
    def paire(x):
        s,i,n=x;a=lit(d,f'{s}{i:02}');cv2.imwrite(f'{D}{s}{i*K:03}.webp',a,q)
        if i+1>=n:return
        b=lit(d,f'{s}{i+1:02}');F,G=flux(a,b),flux(b,a)
        for k in range(1,K):cv2.imwrite(f'{D}{s}{i*K+k:03}.webp',entre(a,b,k/K,F,G),q)
    L=[]
    for s in series:n=len(glob.glob(f'{ICI}/images/{d}/{s}[0-9][0-9].webp'));L+=[(s,i,n) for i in range(n)]
    with T(4) as t:list(t.map(paire,L))
    print(len(glob.glob(D+'*.webp')),'images')
