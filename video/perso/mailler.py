"""python mailler.py lat.npy sortie.ply : maillage 512^3, affiné seulement près de la surface"""
import sys,time,torch,numpy as np,trimesh;sys.path.insert(0,'tsg');t0=time.time()
from triposg.models.autoencoders import TripoSGVAEModel
from skimage import measure
from scipy import ndimage as nd
torch.set_num_threads(4);V=TripoSGVAEModel.from_pretrained('poids/TripoSG/vae',torch_dtype=torch.float32).eval();L=torch.from_numpy(np.load(sys.argv[1]));B=1.005;fin=int(sys.argv[3]) if len(sys.argv)>3 else 512
def f(p):
    with torch.no_grad():return torch.cat([V.decode(L,sampled_points=q[None]).sample[0,:,0] for q in torch.from_numpy(p.astype(np.float32)).split(200000)]).numpy()
n=64;x=np.linspace(-B,B,n+1);G=f(np.stack(np.meshgrid(x,x,x,indexing='ij'),-1).reshape(-1,3)).reshape((n+1,)*3);print(n,G.min(),G.max(),round(time.time()-t0),flush=True)
while n<fin:
    S=G>0;b=nd.binary_dilation(S,iterations=1)&~nd.binary_erosion(S,iterations=1)
    n*=2;G=nd.zoom(G,(n+1)/(n//2+1),order=1,grid_mode=False);M=np.zeros((n+1,)*3,bool);i=np.argwhere(b)*2
    for d in np.ndindex(2,2,2):
        k=i+np.array(d);k=k[((k>=0)&(k<=n)).all(1)];M[tuple(k.T)]=1
    i=np.argwhere(M);G[M]=f(i*(2*B/n)-B);print(n,len(i),round(time.time()-t0),flush=True)
v,F,_,_=measure.marching_cubes(G,0);m=trimesh.Trimesh(v*(2*B/n)-B,F);c=sorted(m.split(only_watertight=False),key=lambda q:-len(q.faces));print('morceaux',[len(q.faces) for q in c[:5]],c[0].bounds,c[0].is_watertight);c[0].export(sys.argv[2])
