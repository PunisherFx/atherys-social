"""Pose par calcul : bassin, dos, jambes et bras (cinématique inverse), barre et doigts."""
import numpy as np
from mathutils import Matrix,Vector
N=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def rot(axe,deg):
    a=np.radians(deg);x,y,z=N(axe);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def rep(d,p): d=N(d);p=N(np.asarray(p)-d*np.dot(d,p));return np.stack([d,p,np.cross(d,p)],1)
def deux(a,c,l1,l2,pole):
    d=c-a;L=min(np.linalg.norm(d),(l1+l2)*.9995);u=N(d);x=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(l1*l1-x*x,0));p=N(np.asarray(pole)-u*np.dot(u,pole));return a+u*x+p*h
class Pose:
    def __init__(s,P):
        s.P=P;s.J=P['J'];s.noms=P['noms'];pa=dict(zip(P['noms'],P['parents']));s.M={};s.enf={n:[] for n in s.noms}
        for n in s.noms:
            q=pa[n]
            while q:s.enf[q].append(n);q=pa[q]
        s.ordre=s.noms
    def debut(s): s.M={n:np.eye(4) for n in s.ordre}      # transformation monde appliquée à chaque os (depuis le repos)
    def pt(s,b,k=0): return (s.M[b]@np.append(np.array(s.J[b][k],float),1))[:3]
    def tourne(s,b,R,pivot=None,but=None):
        """applique R autour de pivot (position actuelle) à b et tout ce qui en dépend ; but : nouvelle position du pivot"""
        p=s.pt(b) if pivot is None else np.asarray(pivot);T=np.eye(4);T[:3,:3]=R;T[:3,3]=(p if but is None else but)-R@p
        for n in[b]+s.enf[b]:s.M[n]=T@s.M[n]
    def vise(s,b,bout,dirn,p0,p1):
        """oriente le segment b (jusqu'au point repos `bout`) : dirn = direction voulue, p0->p1 = vecteur de côté actuel -> voulu"""
        a=s.pt(b);d0=s.pt(*bout)-a;s.tourne(b,rep(dirn,p1)@rep(d0,p0).T)
    def ecrit(s):
        M=np.stack([s.M[n] for n in s.noms])
        for o,k in s.P['objets']:o.data.vertices.foreach_set('co',k.pose(M).astype(np.float32).ravel());o.data.update()
def squat(p,t,demi=.33):
    """t : 0 debout, 1 en bas. Renvoie la barre (centre, rotation)."""
    J=p.J;p.debut();h0=(np.array(J['upperleg01.L'][0])+np.array(J['upperleg01.R'][0]))/2
    bas=.50;z=h0[2]-.012-(h0[2]-.012-bas)*t;pen=6+34*np.sin(np.pi/2*t)
    y=h0[1]+.02+.27*t**.9;p.tourne('root',rot((1,0,0),pen),h0,np.array([0,y,z]))
    for b,k in(('spine05',.10),('spine04',.08),('spine03',0),('spine02',-.08),('spine01',-.12)):p.tourne(b,rot((1,0,0),-pen*k))
    for b in('neck01','neck02','neck03','head'):p.tourne(b,rot((1,0,0),-pen*.17))
    av=np.array([0,-1.,0])
    for c,sg in(('L',1),('R',-1)):
        ch=np.array(J['foot.'+c][0],float);ouv=rot((0,0,1),sg*16);a=p.pt('upperleg01.'+c)
        l1=np.linalg.norm(np.subtract(J['lowerleg01.'+c][0],J['upperleg01.'+c][0]));l2=np.linalg.norm(np.subtract(J['foot.'+c][0],J['lowerleg01.'+c][0]))
        pole=ouv@av;pole=N(pole+np.array([sg*.25*t,0,0]));g=deux(a,ch,l1,l2,pole)
        lat=np.array([1.,0,0]);lv=-np.cross(pole,(0,0,1));p.vise('upperleg01.'+c,('lowerleg01.'+c,0),g-a,p.M['upperleg01.'+c][:3,:3]@lat,lv)
        p.vise('lowerleg01.'+c,('foot.'+c,0),ch-g,p.M['lowerleg01.'+c][:3,:3]@lat,lv)
        p.tourne('foot.'+c,ouv@p.M['foot.'+c][:3,:3].T,p.pt('foot.'+c),ch)
    # barre posée sur le haut du dos
    R=p.M['spine01'][:3,:3];o=p.pt('neck01');bar=o+R@np.array([0,.085,-.015])
    for c,sg in(('L',1),('R',-1)):
        w=bar+np.array([sg*demi,.028,-.075]);a0=p.pt('upperarm01.'+c);
        p.tourne('clavicle.'+c,rot((0,0,1),sg*10));a=p.pt('upperarm01.'+c)
        l1=np.linalg.norm(np.subtract(J['lowerarm01.'+c][0],J['upperarm01.'+c][0]));l2=np.linalg.norm(np.subtract(J['wrist.'+c][0],J['lowerarm01.'+c][0]))
        pole=np.array([sg*.35,.45,-1.]);e=deux(a,w,l1,l2,pole)
        n0=N(np.cross(np.subtract(J['lowerarm01.'+c][0],J['upperarm01.'+c][0]),np.subtract(J['wrist.'+c][0],J['lowerarm01.'+c][0])));n1=N(np.cross(e-a,w-e))
        d0=N(p.pt('lowerarm01.'+c)-a);d1=N(e-a);ax=np.cross(d0,d1);an=np.degrees(np.arcsin(min(1,np.linalg.norm(ax))));an=an if d0@d1>0 else 180-an
        p.tourne('shoulder01.'+c,rot(ax,an*.35),a);a=p.pt('upperarm01.'+c);d0=N(p.pt('lowerarm01.'+c)-a);d1=N(e-a);ax=np.cross(d0,d1);an=np.degrees(np.arccos(np.clip(d0@d1,-1,1)));p.tourne('upperarm01.'+c,rot(ax,an))
        k=p.M['upperarm01.'+c][:3,:3]@n0;k=N(k-d1*(k@d1));q=N(n1-d1*(n1@d1));tw=np.degrees(np.arctan2(np.cross(k,q)@d1,k@q));p.tourne('upperarm01.'+c,rot(d1,tw*.45));p.tourne('upperarm02.'+c,rot(d1,tw*.55));e=p.pt('lowerarm01.'+c)
        p.vise('lowerarm01.'+c,('wrist.'+c,0),w-e,p.M['lowerarm01.'+c][:3,:3]@n0,n1)
        i,q=p.pt('finger2-1.'+c),p.pt('finger5-1.'+c);m=(i+q)/2-p.pt('wrist.'+c)
        p.tourne('wrist.'+c,rep((0,.12,1),(sg,0,0))@rep(m,q-i).T)
        for f in'2345':
            for k,d in((1,62),(2,80),(3,45)):p.tourne(f'finger{f}-{k}.{c}',rot((1,0,0),d))
        p.tourne('finger1-1.'+c,rot((0,1,0),sg*70));p.tourne('finger1-2.'+c,rot((0,1,0),sg*18))
        for k,d in((1,42),(2,30),(3,30)):p.tourne(f'finger1-{k}.{c}',rot((1,0,0),d))
    p.ecrit();return bar

def roumain(p,t,demi=.30):
    """soulevé de terre roumain. t : 0 debout barre aux cuisses, 1 barre à mi-tibia. Tibias verticaux, dos droit, bras tendus à la verticale."""
    J=p.J;p.debut();h0=(np.array(J['upperleg01.L'][0])+np.array(J['upperleg01.R'][0]))/2;d_=lambda a,b:np.linalg.norm(np.subtract(J[a][0],J[b][0]))
    l1,l2=d_('lowerleg01.L','upperleg01.L'),d_('foot.L','lowerleg01.L');ch0=np.array(J['foot.L'][0],float);dx=abs(J['foot.L'][0][0]-J['upperleg01.L'][0][0])
    rec=.012+.235*np.sin(np.pi/2*t)**1.1;genou=-.012-.030*np.sin(np.pi/2*t)      # recul des hanches ; avancée du genou par rapport à la cheville
    kz=ch0[2]+np.sqrt(l2*l2-genou**2-(dx/2)**2);y=ch0[1]+rec-.02;z=kz+np.sqrt(l1*l1-(y-ch0[1]-genou)**2-(dx/2)**2)-.004
    pen=1+71*t;p.tourne('root',rot((1,0,0),pen),h0,np.array([0,y,z]))
    for b,k in(('spine04',-.03),('spine03',-.05),('spine02',-.06),('spine01',-.05)):p.tourne(b,rot((1,0,0),pen*k))
    for b in('neck01','neck02','neck03','head'):p.tourne(b,rot((1,0,0),-pen*.10))
    av=np.array([0,-1.,0])
    for c,sg in(('L',1),('R',-1)):
        ch=np.array(J['foot.'+c][0],float);ouv=rot((0,0,1),sg*7);a=p.pt('upperleg01.'+c);pole=ouv@av;g=deux(a,ch,l1,l2,pole)
        lat=np.array([1.,0,0]);lv=-np.cross(pole,(0,0,1));p.vise('upperleg01.'+c,('lowerleg01.'+c,0),g-a,p.M['upperleg01.'+c][:3,:3]@lat,lv)
        p.vise('lowerleg01.'+c,('foot.'+c,0),ch-g,p.M['lowerleg01.'+c][:3,:3]@lat,lv);p.tourne('foot.'+c,ouv@p.M['foot.'+c][:3,:3].T,p.pt('foot.'+c),ch)
    la,lb=d_('lowerarm01.L','upperarm01.L'),d_('wrist.L','lowerarm01.L');a=p.pt('upperarm01.L');by=ch0[1]-.182+.042*t;wy=by-.028;wx=demi
    bz=a[2]-np.sqrt((.992*(la+lb))**2-(wy-a[1])**2-(wx-a[0])**2)-.075;bar=np.array([0,by,bz])
    for c,sg in(('L',1),('R',-1)):
        w=bar+np.array([sg*demi,-.028,.075]);a=p.pt('upperarm01.'+c);pole=np.array([sg*.5,1.,0]);e=deux(a,w,la,lb,pole)
        n0=N(np.cross(np.subtract(J['lowerarm01.'+c][0],J['upperarm01.'+c][0]),np.subtract(J['wrist.'+c][0],J['lowerarm01.'+c][0])));n1=N(np.cross(e-a,w-e))
        d0=N(p.pt('lowerarm01.'+c)-a);d1=N(e-a);ax=np.cross(d0,d1);an=np.degrees(np.arccos(np.clip(d0@d1,-1,1)))
        p.tourne('shoulder01.'+c,rot(ax,an*.25),a);d0=N(p.pt('lowerarm01.'+c)-a);ax=np.cross(d0,d1);an=np.degrees(np.arccos(np.clip(d0@d1,-1,1)));p.tourne('upperarm01.'+c,rot(ax,an))
        k=p.M['upperarm01.'+c][:3,:3]@n0;k=N(k-d1*(k@d1));q=N(n1-d1*(n1@d1));tw=np.degrees(np.arctan2(np.cross(k,q)@d1,k@q));p.tourne('upperarm01.'+c,rot(d1,tw*.45));p.tourne('upperarm02.'+c,rot(d1,tw*.55));e=p.pt('lowerarm01.'+c)
        p.vise('lowerarm01.'+c,('wrist.'+c,0),w-e,p.M['lowerarm01.'+c][:3,:3]@n0,n1)
        i,q=p.pt('finger2-1.'+c),p.pt('finger5-1.'+c);m=(i+q)/2-p.pt('wrist.'+c);p.tourne('wrist.'+c,rep((0,.12,-1),(sg,0,0))@rep(m,q-i).T)
        for f in'2345':
            for k,d in((1,62),(2,80),(3,45)):p.tourne(f'finger{f}-{k}.{c}',rot((1,0,0),d))
        p.tourne('finger1-1.'+c,rot((0,1,0),-sg*70));p.tourne('finger1-2.'+c,rot((0,1,0),-sg*18))
        for k,d in((1,42),(2,30),(3,30)):p.tourne(f'finger1-{k}.{c}',rot((1,0,0),d))
    p.ecrit();return bar
