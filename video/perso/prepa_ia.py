"""Une fois : maillage de l'IA -> corps propre, short refait, mains articulées, squelette et poids. python prepa_ia.py forme.ply homme -> perso/homme.npz"""
import numpy as np,json,sys,os,time;ICI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(ICI));from scipy import ndimage as nd;from scipy.spatial import cKDTree;from skimage import measure
import trimesh;from corps3d import charge,HOMME,D;t0=time.time();dit=lambda *a:print(round(time.time()-t0),*a,flush=True)
m=trimesh.load(sys.argv[1],process=False);v=np.asarray(m.vertices);y0=v[:,1].min();k=1.8/(v[:,1].max()-y0)
V=np.stack([v[:,0]*k,-v[:,2]*k,(v[:,1]-y0)*k],1);V[:,:2]-=(V[:,:2].max(0)+V[:,:2].min(0))/2;F=np.asarray(m.faces);m=trimesh.Trimesh(V,F,process=False);Nn=np.asarray(m.vertex_normals)
if V[F].astype(float).size and m.volume<0:Nn=-Nn
P=np.concatenate([V,V[F].mean(1)]);Q=np.concatenate([Nn,np.asarray(m.face_normals)*(1 if m.volume>0 else -1)])
# --- champ de distance signé
h=.003;o=V.min(0)-.03;n=np.ceil((np.ptp(V,axis=0)+.06)/h).astype(int);T=cKDTree(P)
s=np.zeros(n,bool);s[tuple(((P-o)/h).round().astype(int).T)]=1;bande=nd.binary_dilation(s,iterations=3);ix=np.argwhere(bande);p=o+ix*h;d,i=T.query(p,workers=4)
sd=np.einsum('ij,ij->i',p-P[i],Q[i]);sd=np.where(abs(sd)>d*.25,np.sign(sd)*np.minimum(d,abs(sd)*1.5),sd)
z=o[2]+np.arange(n[2])*h;x=o[0]+np.arange(n[0])*h;XX=abs(x)[:,None]
plein=np.zeros(n,bool)
for j in range(n[2]):plein[:,:,j]=nd.binary_fill_holes(s[:,:,j])
g3=plein.copy();zp=(z>.72)&(z<1.12);de=nd.binary_erosion(plein,iterations=2);dh=nd.binary_dilation(plein,iterations=1);t_=tuple(ix.T);sd=np.where(de[t_],-abs(sd),np.where(~dh[t_],abs(sd),sd))
G=np.where(plein,-.012,.012).astype(np.float32);G[t_]=sd;dit('champ',n)
# --- zone du short : tout ce qui est percé est refermé
OUR,BAS,HAUT=.705,.781,1.062;zs=(z>.65)&(z<1.12);a,b=np.where(zs)[0][[0,-1]];c=plein[:,:,a:b+1]&(XX<.245)[:,:,None]
from skimage.morphology import convex_hull_image as cvx
def boule(r_):return np.linalg.norm(np.mgrid[-r_:r_+1,-r_:r_+1,-r_:r_+1],axis=0)<=r_
def sdf(q):q=(nd.distance_transform_edt(~q)-nd.distance_transform_edt(q)).astype(np.float32)*h;return nd.gaussian_filter(q,2.5)
c=nd.binary_opening(c,np.ones((5,5,3)));c1=np.zeros_like(c);c2=c1.copy();mi=np.argmin(abs(x))
for j in range(c.shape[2]):
    c2[:,:,j]=cvx(c[:,:,j]) if c[:,:,j].any() else 0
    for q in(slice(0,mi+1),slice(mi,None)):
        if c[q,:,j].any():c1[q,:,j]|=cvx(c[q,:,j])
zz=z[a:b+1];ha=np.interp(zz,[.90,.99],[0,1]).astype(np.float32)[None,None];C=sdf(c1)*(1-ha)+sdf(c2)*ha;dit('short')
# tête lisse : sans oreilles ni pli de mâchoire
th=np.where(z>1.50)[0][0];t_=np.pad(plein[:,:,th:],((0,0),(0,0),(9,0)),'edge');di=nd.distance_transform_edt(np.pad(t_,9))[9:-9,9:-9,9:-9]>8;t_=nd.distance_transform_edt(~di)<8;t_=nd.distance_transform_edt(np.pad(nd.distance_transform_edt(~t_)<4,9))[9:-9,9:-9,9:-9]>4;t_=t_[:,:,9:]
ht=np.interp(z[th:],[1.555,1.60],[0,1]).astype(np.float32)[None,None]*np.interp(abs(x),[.045,.066],[0,1]).astype(np.float32)[:,None,None];corps=G.copy();corps[:,:,th:]=G[:,:,th:]*(1-ht)+sdf(t_)*ht;dans=(XX<.245)[:,:,None]&np.ones(c.shape,bool)
coin=(np.interp(zz,[OUR,BAS,.865,.90],[.026,.023,.008,-.03])[None,None]-XX[:,:,None]).astype(np.float32);C=np.maximum(C,coin);C=nd.gaussian_filter(C,1.2)
ins=np.interp(zz,[BAS+.004,BAS+.03,HAUT-.03,HAUT-.006],[.005,.009,.009,.005]);S_=C+ins[None,None];w=((zz>BAS+.002)&(zz<HAUT-.004))[None,None]&dans
corps[:,:,a:b+1]=np.where(w,S_,corps[:,:,a:b+1])
corps=nd.gaussian_filter(corps,.7)
import scipy.sparse as sp
def taubin(v_,f_,it):
    e=np.concatenate([f_[:,[0,1]],f_[:,[1,2]],f_[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);A_=sp.csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v_),)*2);A_.data[:]=1;A_=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
    for _ in range(it):v_=v_+.6*(A_@v_-v_);v_=v_-.62*(A_@v_-v_)
    return v_,f_
def surf(g,o_,it=22):
    vv,ff,_,_=measure.marching_cubes(g,0);q=trimesh.Trimesh(vv*h+o_,ff[:,::-1],process=False)
    if q.volume<0:q=trimesh.Trimesh(vv*h+o_,ff,process=False)
    q=max(q.split(only_watertight=False),key=lambda e:len(e.faces));return taubin(np.asarray(q.vertices),np.asarray(q.faces),it)
cv,cf=surf(corps,o);dit('corps',len(cv),len(cf))
sg=C-np.interp(zz,[OUR,BAS-.012,BAS+.02],[.0125,.0105,.0035])[None,None];sg=np.where(dans,sg,.05);sv,sf=surf(sg,o+np.array([0,0,a*h]));ce=sv[sf].mean(1)[:,2];sf=sf[(ce>OUR)&(ce<HAUT)]
u,inv=np.unique(sf,return_inverse=True);sv=sv[u];sf=inv.reshape(-1,3);dit('short',len(sv))
# --- squelette MakeHuman recalé sur ce corps
mv,MF=charge(HOMME);sk=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights'];B=sk['bones'];cs=sorted({i for g,f in MF if g=='body' for i in f})
JJ={a_:mv[b_].mean(0) for a_,b_ in sk['joints'].items()};H=lambda b_:JJ[B[b_]['head']]
def sec(zc,x0,x1):
    q=cv[(abs(cv[:,2]-zc)<.006)&(cv[:,0]>x0)&(cv[:,0]<x1)];return (q.max(0)+q.min(0))/2
gen,che=sec(.515,.05,.3),sec(.115,.05,.32);poi=sec(.935,.255,.45);cou_=sec(1.20,.215,.42);ep=np.array([.205,sec(1.42,.12,.40)[1]+.005,1.455]);han=np.array([.098,sec(.93,-.2,.2)[1]+.005,.955]);nuq=sec(1.56,-.12,.12);ta=sec(1.10,-.22,.22)
print('genou',gen,'cheville',che,'poignet',poi,'coude',cou_,'epaule',ep,'nuque',nuq,'taille',ta)
cou_[1]=max(cou_[1],(ep[1]+poi[1])/2+.022)
def rotm(a_,b_):
    a_=a_/np.linalg.norm(a_);b_=b_/np.linalg.norm(b_);q=np.cross(a_,b_);K=np.array([[0,-q[2],q[1]],[q[2],0,-q[0]],[-q[1],q[0],0]]);return np.eye(3)+K+K@K/(1+a_@b_)
def seg(A0,A1,B0,B1,large=None):
    e=np.linalg.norm(B1-B0)/np.linalg.norm(A1-A0);R=rotm(A1-A0,B1-B0)*e;return lambda q:(q-A0)@R.T+B0
T_={};hm=(H('upperleg01.L')+H('upperleg01.R'))/2;hc=np.array([0,han[1],han[2]]);nm=H('neck01');nc=np.array([0,nuq[1]+.012,1.52])
tronc=lambda q:np.stack([q[:,0]*1.12,hc[1]+(q[:,1]-hm[1])*1.1+(np.clip((q[:,2]-hm[2])/(nm[2]-hm[2]),0,1))*((nc[1]-hc[1])-(nm[1]-hm[1])*1.1),np.interp(q[:,2],[hm[2]-1,hm[2],nm[2]],[hc[2]-1,hc[2],nc[2]])],1)
hd=H('head');hcible=np.array([0,nuq[1]-.002,1.60]);cr=1.0;cou=lambda q:tronc(q)+(np.clip((q[:,2]-nm[2])/(hd[2]-nm[2]),0,1.6))[:,None]*(hcible-nc-(tronc(hd[None])[0]-nc))+0*q
def mir(p_,g_):return p_*np.array([1 if g_=='L' else -1,1,1])
def cote(b_):return b_.rsplit('.',1)[-1] if '.' in b_ else ''
for g_ in'LR':
    e0,e1,e2=H('upperarm01.'+g_),H('lowerarm01.'+g_),H('wrist.'+g_);E0,E1,E2=mir(ep,g_),mir(cou_,g_),mir(poi,g_);T_['bras'+g_]=seg(e0,e1,E0,E1);T_['avant'+g_]=seg(e1,e2,E1,E2)
    R=rotm(e2-e1,E2-E1)
    T_['main'+g_]=(lambda R,e2,E2:lambda q:(q-e2)@R.T*1.2+E2)(R,e2,E2)
    l0,l1,l2=H('upperleg01.'+g_),H('lowerleg01.'+g_),H('foot.'+g_);L0,L1,L2=mir(han,g_),mir(gen,g_),mir(che,g_);L2=np.array([L2[0],L2[1],.088]);L1=L1-np.array([0,.012,0]);T_['cuisse'+g_]=seg(l0,l1,L0,L1);T_['jambe'+g_]=seg(l1,l2,L1,L2)
    pz=l2[2]-mv[cs,2].min();T_['pied'+g_]=(lambda l2,L2,e:lambda q:(q-l2)*np.array([1.05,1.05,e])+L2)(l2,L2,L2[2]/pz)
def grp(b_):
    g_=cote(b_)
    if b_.startswith('upperarm'):return 'bras'+g_
    if b_.startswith('lowerarm'):return 'avant'+g_
    if any(b_.startswith(q) for q in('wrist','finger','metacarpal')):return 'main'+g_
    if b_.startswith('upperleg'):return 'cuisse'+g_
    if b_.startswith('lowerleg'):return 'jambe'+g_
    if any(b_.startswith(q) for q in('foot','toe')):return 'pied'+g_
    e=b_
    while e:
        if e.startswith('neck') or e=='head':return 'cou'
        e=B[e]['parent']
    return 'tronc'
T_['tronc']=tronc;T_['cou']=cou
J={b_:np.stack([T_[grp(b_)](JJ[B[b_]['head']][None])[0],T_[grp(b_)](JJ[B[b_]['tail']][None])[0]]) for b_ in B}
for g_ in'LR':  # la clavicule et l'épaule rejoignent la nouvelle articulation
    J['clavicle.'+g_][1]=J['shoulder01.'+g_][0]=mir(ep,g_)*np.array([.62,1,1])+np.array([0,.005,.03]);J['shoulder01.'+g_][1]=J['upperarm01.'+g_][0]
noms=[b_ for b_ in B if not(grp(b_)=='cou' and b_ not in('neck01','neck02','neck03','head'))];iD={b_:i_ for i_,b_ in enumerate(noms)}
def vers(b_):
    while b_ not in iD:b_=B[b_]['parent']
    return iD[b_]
w=np.zeros((len(mv),len(noms)));wg={}
for b_,l in W.items():
    for i_,q in l:w[i_,vers(b_)]+=q;wg.setdefault(grp(b_),np.zeros(len(mv)))[i_]+=q
cs=np.array(cs);w=w[cs];w/=w.sum(1,keepdims=True)+1e-9;mp=sum(wg[g_][cs,None]*T_[g_](mv[cs]) for g_ in wg)/(sum(wg[g_][cs] for g_ in wg)[:,None]+1e-9)
re=-np.ones(len(mv),int);re[cs]=np.arange(len(cs));mf=[[re[i_] for i_ in f] for g,f in MF if g=='body'];mt=np.array([[f[0],f[i_],f[i_+1]] for f in mf for i_ in range(1,len(f)-1)]);mn=np.asarray(trimesh.Trimesh(mp,mt,process=False).vertex_normals)
dit('squelette')
import scipy.sparse as sp
gv,gf,gw=mp.copy(),mt.copy(),w.astype(np.float32)
u=np.unique(gf);re=-np.ones(len(gv),int);re[u]=np.arange(len(u));gv,gw,gf=gv[u],gw[u],re[gf]
def vois(f,n):e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);A=sp.csr_matrix((np.ones(len(e),np.float32),(e[:,0],e[:,1])),(n,n));A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1).astype(np.float32))@A
doux=(gv[:,2]>.12)&~((abs(gv[:,0])>.235)&(gv[:,2]<poi[2]));A=vois(gf,len(gv))
for _ in range(16):gw=np.where(doux[:,None],.4*gw+.6*(A@gw),gw)
for _ in range(2):
    e=np.sort(np.concatenate([gf[:,[0,1]],gf[:,[1,2]],gf[:,[2,0]]]),1);u,k_=np.unique(e,axis=0,return_inverse=True);k_=k_.reshape(3,-1).T+len(gv);gv=np.concatenate([gv,gv[u].mean(1)]);gw=np.concatenate([gw,gw[u].mean(1)]);a_,b_,c_=gf.T;ab,bc,ca=k_.T;gf=np.concatenate([np.c_[a_,ab,ca],np.c_[ab,b_,bc],np.c_[ca,bc,c_],np.c_[ab,bc,ca]])
gn=np.asarray(trimesh.Trimesh(gv,gf,process=False).vertex_normals);dit('poids affines',len(gv))
def poids(vv,ff,it,exclu=None):
    nn=np.asarray(trimesh.Trimesh(vv,ff,process=False).vertex_normals);ok=np.ones(len(gv),bool)
    K=cKDTree(np.c_[gv,gn*.05]);dd,ii=K.query(np.c_[vv,nn*.05],k=64,workers=4);q=np.exp(-(dd**2-dd[:,:1]**2)/(2*.0062**2));q/=q.sum(1,keepdims=True);r_=(sp.csr_matrix((q.ravel().astype(np.float32),ii.ravel(),np.arange(0,ii.size+1,64)),(len(vv),len(gv)))@gw).astype(np.float32)
    A=vois(ff,len(vv))
    for _ in range(it):r_=.4*r_+.6*(A@r_)
    return r_/r_.sum(1,keepdims=True)
mains=[iD[b_] for b_ in noms if grp(b_).startswith('main')];doigts=w[:,mains].sum(1)
iu={g_:[iD[b_] for b_ in noms if b_.startswith(('upperleg','lowerleg','foot','toe')) and cote(b_)==g_] for g_ in'LR'};im_=[i_ for i_,b_ in enumerate(noms) if i_ not in iu['L']+iu['R']]
def hanche(vv,w_):
    """pli de la hanche : au-dessus de la ligne, le bassin ; en dessous, la cuisse"""
    pas=lambda t_:np.clip(t_,0,1)**2*(3-2*np.clip(t_,0,1));q=(vv[:,2]>.62)&(vv[:,2]<1.25)&(abs(vv[:,0])<.25);x_,y_,z_=vv[q].T;arr=pas((y_-han[1]+.02)/.10);lg=.868+np.minimum(abs(x_),.16)*(.85-.25*arr)-.03*arr;c_=pas((lg-z_)/(.10+.05*arr)+.5)
    a=w_[q].copy();tr=a[:,im_]+1e-6*(np.array([noms[i_] in('root','spine05') for i_ in im_]));tr/=tr.sum(1,keepdims=True);n_=np.zeros_like(a);n_[:,im_]=tr*(1-c_)[:,None];gau=pas(x_/.016+.5)
    for g_,p_ in(('L',gau),('R',1-gau)):
        u=a[:,iu[g_]].copy();u[:,[noms[i_]=='upperleg01.'+g_ for i_ in iu[g_]]]+=1e-3;u/=u.sum(1,keepdims=True);n_[:,iu[g_]]+=u*(c_*p_)[:,None]
    w_=w_.copy();w_[q]=n_;return w_
# --- mains de l'IA coupées au poignet, mains articulées à la place
pz=poi[2];cm=~((abs(cv[:,0])>.235)&(cv[:,2]<pz-.004)&(cv[:,2]>.5));cm&=~((abs(cv[:,0])<.075)&(cv[:,2]>.752)&(cv[:,2]<.90));cf=cf[cm[cf].all(1)];u,inv=np.unique(cf,return_inverse=True);cv=cv[u];cf=inv.reshape(-1,3)
cw=hanche(cv,poids(cv,cf,40));dit('poids corps');dd,ii=cKDTree(cv).query(sv,k=4);sw=hanche(sv,cw[ii].mean(1));A=vois(sf,len(sv))
for _ in range(12):sw=.4*sw+.6*(A@sw)
sw/=sw.sum(1,keepdims=True);dit('poids short')
tc=cKDTree(cv);pr=np.clip((mp[:,2]-(pz-.045))/.04,0,1)*(abs(mp[:,0])>.235)*(mp[:,2]<pz+.05);dd,ii=tc.query(mp);cnn=np.asarray(trimesh.Trimesh(cv,cf,process=False).vertex_normals)
pr=pr*pr*(3-2*pr);cib=cv[ii]-cnn[ii]*.0012;cib[:,2]=mp[:,2];ga=np.array([poi[0],poi[1]]);mp2=mp+(cib-mp)*pr[:,None]
gm=mp[:,2]<pz+.03;gm&=abs(mp[:,0])>.22;f_=[f for f in mf if all(gm[i_] for i_ in f)];u=sorted({i_ for f in f_ for i_ in f});r={i_:j_ for j_,i_ in enumerate(u)}
U=lambda a:np.round(np.clip(a,0,1)*65535).astype(np.uint16)
np.savez_compressed(os.path.join(ICI,(sys.argv[2] if len(sys.argv)>2 else 'homme')+'.npz'),cv=cv.astype(np.float32),cf=cf.astype(np.int32),cw=U(cw),sv=sv.astype(np.float32),sf=sf.astype(np.int32),sw=U(sw),mv=mp2[u],mf=np.array([[r[i_] for i_ in f] for f in f_]),mw=U(w[u]),noms=noms,J=np.stack([J[b_] for b_ in noms]),parents=[B[b_]['parent'] or '' for b_ in noms],han=han,gen=gen,poi=poi);dit('fini')
