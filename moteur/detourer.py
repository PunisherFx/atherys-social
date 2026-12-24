"""Recadre les personnages au plus près et ramène le fond à un blanc pur : assets/persos/*.png -> assets/persos/net/*.webp"""
import glob,os,numpy as np
from PIL import Image
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/persos')
os.makedirs(R+'/net',exist_ok=True)
for f in glob.glob(R+'/*.png'):
    i=Image.open(f).convert('RGBA');a=np.asarray(Image.alpha_composite(Image.new('RGBA',i.size,'white'),i).convert('RGB')).astype(float);a=np.clip(a*255/250,0,255)
    m=a.min(axis=2)<222;ys=np.where(m.sum(1)>3)[0];xs=np.where(m.sum(0)>3)[0];p=18
    im=Image.fromarray(a.astype('uint8')).crop((max(0,xs[0]-p),max(0,ys[0]-p),min(a.shape[1],xs[-1]+p),min(a.shape[0],ys[-1]+p)))
    im.save(R+'/net/'+os.path.basename(f)[:-4]+'.webp',quality=95);print(os.path.basename(f),im.size)
