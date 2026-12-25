"""Personnage tiré de l'image Figma (ia.npz, voir prepa_ia.py). Peau calculée ici : squelette + lissage qui garde le relief des muscles."""
import bpy,numpy as np,os,scipy.sparse as sp
from corps3d import mat,objet
Z=('jambe','quad','fessier','pied','dos','ischio')
def normales(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);r=np.zeros_like(v)
    for k in range(3):
        for a in range(3):r[:,a]+=np.bincount(f[:,k],n[:,a],len(v))
    return r/(np.linalg.norm(r,axis=1)[:,None]+1e-12)
def quat(R):
    """matrices de rotation -> quaternions (w,x,y,z)"""
    q=np.empty((len(R),4))
    for i,m in enumerate(R):
        K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],np.trace(m)]])/3
        a,b=np.linalg.eigh(K);u=b[:,-1];q[i]=[u[3],u[0],u[1],u[2]]
    return q
def mul(a,b):
    w,x,y,z=a.T;W,X,Y,Z_=b.T;return np.stack([w*W-x*X-y*Y-z*Z_,w*X+x*W+y*Z_-z*Y,w*Y-x*Z_+y*W+z*X,w*Z_+x*Y-y*X+z*W],1)
class Peau:
    """quaternions duaux : les articulations gardent leur volume"""
    def __init__(s,v,f,w,parents):s.v=v.astype(np.float64);s.w=w.astype(np.float64);s.pa=parents;s.o=sorted(range(len(parents)),key=lambda i:s.prof(i))
    def prof(s,i):return 0 if s.pa[i]<0 else 1+s.prof(s.pa[i])
    def pose(s,M):
        q=quat(M[:,:3,:3])
        for i in s.o:
            p=s.pa[i]
            if p>=0 and q[i]@q[p]<0:q[i]*=-1
        d=.5*mul(np.c_[np.zeros(len(M)),M[:,:3,3]],q);a=s.w@q;b=s.w@d;n=np.linalg.norm(a,axis=1)[:,None];a/=n;b/=n;t=2*mul(b,a*np.array([1,-1,-1,-1]))[:,1:]
        u=a[:,1:];c=2*np.cross(u,s.v);return s.v+a[:,:1]*c+np.cross(u,c)+t
import os
ICI=os.path.join(os.path.dirname(os.path.abspath(__file__)),'perso/')
def perso(nom='homme'):
    d=dict(np.load(ICI+nom+'.npz'))
    for k in('cw','sw','mw'):a=d[k].astype(np.float32);d[k]=a/a.sum(1,keepdims=True)
    noms=list(d['noms']);J={n:j for n,j in zip(noms,d['J'])};han,gen,poi=d['han'],d['gen'],d['poi']
    peau=mat('peau',(.80,.80,.81),.47,Specular_IOR_Level=.45);noir=mat('short',(.012,.013,.016),.7,Sheen_Weight=.3)
    cv,cf=d['cv'],d['cf'];c=cv[cf].mean(1);cf=cf[~((c[:,2]>.742)&(c[:,2]<1.035)&(abs(c[:,0])<.235))];u,inv=np.unique(cf,return_inverse=True);cv=cv[u];cf=inv.reshape(-1,3);cw=d['cw'][u]
    P=dict(J=J,noms=noms,parents=list(d['parents']),objets=[],peau=peau,noir=noir)
    B=np.load(ICI+nom+'-bleu.npz');bx=B['box'];mb=B['b'].astype(np.float32)/255;pas=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
    def muscle(x):
        k=(bx[3]-bx[1])/1.8;c=x[:,0]*k+(bx[0]+bx[2])/2;l=bx[3]-x[:,2]*k;from scipy.ndimage import map_coordinates as mc;return pas((mc(mb,[l,c],order=1)-.3)/.4)
    jy=lambda x:np.interp(x[:,2],[gen[2],han[2]],[gen[1],han[1]])+.012-np.clip((abs(gen[0])-.02-abs(x[:,0]))/.03,0,1)*(.008+.05*np.clip((x[:,2]-.59)/.14,0,1))
    pa=[noms.index(p) if p else -1 for p in P['parents']]
    for n,v,F,w,m in(('corps',cv,cf,cw,peau),('short',np.c_[d['sv'][:,:2],np.clip(d['sv'][:,2],.709,1.057)],d['sf'],d['sw'],noir),('mains',d['mv'],d['mf'],d['mw'],peau)):
        o=objet(n,v,F.tolist(),m);P['objets'].append((o,Peau(v,F,w,pa)));g=lambda *k:sum(w[:,i] for i,b in enumerate(noms) if any(b.startswith(q) for q in k))
        x=v;ar=np.clip((x[:,1]-han[1]-.01)/.04,0,1);cui=g('upperleg');jam=np.clip(cui+g('lowerleg','foot','toe'),0,1);av=np.clip(.5-(x[:,1]-han[1])/.05,0,1)
        z=dict(jambe=jam,quad=(muscle(x)*np.clip((jy(x)-x[:,1])/.016+.5,0,1)*(x[:,2]<.80)*(x[:,2]>gen[2]-.03) if n=='corps' else 0*jam),fessier=pas((1.04-((abs(x[:,0])-.092)/.088)**2-((x[:,2]-.905)/.108)**2)/.16+.5)*pas((x[:,1]-han[1]-.012)/.02)*(1-pas((.012-abs(x[:,0]))/.008)),pied=np.clip(g('foot','toe')*1.3,0,1)*np.clip((.13-x[:,2])/.04,0,1),dos=np.clip(g('spine')*1.1,0,1)*ar,ischio=cui*pas((x[:,1]-han[1]+.002)/.03)*pas((x[:,2]-gen[2]-.03)/.05)*(1-pas((x[:,2]-.80)/.06))*(n=='corps'))
        for k,a in z.items():q=o.data.attributes.new('z_'+k,'FLOAT','POINT');q.data.foreach_set('value',np.asarray(a,np.float32))
        if n=='mains':s=o.modifiers.new('s','SUBSURF');s.levels=1;s.render_levels=2
        if n=='short':s=o.modifiers.new('e','SOLIDIFY');s.thickness=.004;s.offset=-1
    for m_ in(peau,noir):
        t=m_.node_tree;b=t.nodes['Principled BSDF'];som=None
        for n in Z:
            a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='z_'+n;k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.name='allume_'+n;k.inputs[1].default_value=0;t.links.new(a.outputs['Fac'],k.inputs[0])
            if som:c=t.nodes.new('ShaderNodeMath');c.operation='MAXIMUM';t.links.new(som.outputs[0],c.inputs[0]);t.links.new(k.outputs[0],c.inputs[1]);som=c
            else:som=k
        mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=b.inputs['Base Color'].default_value;mx.inputs[7].default_value=(.06,.24,1,1);t.links.new(som.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
        b.inputs['Emission Color'].default_value=(.05,.22,1,1);e=t.nodes.new('ShaderNodeMath');e.operation='MULTIPLY';e.inputs[1].default_value=.22;t.links.new(som.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],b.inputs['Emission Strength'])
    return P
