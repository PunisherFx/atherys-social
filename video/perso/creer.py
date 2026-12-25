"""python creer.py entree.png 25 1 : image -> forme 3D brute (lat_1.npy), environ 1 h sans carte graphique"""
import sys,time,torch,numpy as np;sys.path.insert(0,'tsg');t0=time.time()
from PIL import Image
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
torch.set_num_threads(4);n=int(sys.argv[2]);graine=int(sys.argv[3]);dt=torch.float32
P=TripoSGPipeline.from_pretrained('poids/TripoSG',torch_dtype=dt);print('charge',round(time.time()-t0),flush=True)
class Stop(Exception):pass
R={}
def cb(p,i,t,k):
    print('pas',i,round(time.time()-t0),flush=True);R['l']=k['latents']
    if i==n-1:raise Stop
    return k
try:
    with torch.no_grad():P(image=Image.open(sys.argv[1]).convert('RGB'),num_inference_steps=n,guidance_scale=7.0,generator=torch.Generator('cpu').manual_seed(graine),callback_on_step_end=cb)
except Stop:pass
np.save(f'lat_{graine}.npy',R['l'].float().numpy());print('fini',round(time.time()-t0))
