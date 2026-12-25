"""Personnage 3D sans visage, à partir du corps MakeHuman (CC0). perso() -> (corps, armature, short, tête, matériaux)"""
import bpy,json,numpy as np,bmesh,os
from mathutils import Vector
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mh/makehuman/data/')
V2=lambda a:np.stack([a[...,0],-a[...,2],a[...,1]],-1)*.1
def charge(mel):
    v=[];f=[];g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '):v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):f.append((g,[int(x.split('/')[0])-1 for x in l.split()[1:]]))
    v=np.array(v)
    for n,k in mel.items():
        for l in open(D+'targets/'+n+'.target'):
            if l[0] in '#\n':continue
            i,x,y,z=l.split();v[int(i)]+=k*np.array([float(x),float(y),float(z)])
    return V2(v),f
HOMME={'macrodetails/universal-male-young-maxmuscle-averageweight':1.3,'macrodetails/caucasian-male-young':.6,'macrodetails/african-male-young':.4,
 'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':.7,
 'macrodetails/universal-male-young-averagemuscle-averageweight':-.15,
 **{f'armslegs/{c}-{x}-muscle-incr':k for c in'lr' for x,k in(('upperarm',1),('lowerarm',.8),('upperleg',.9),('lowerleg',.9),('upperarm-shoulder',1))},
 'torso/torso-muscle-pectoral-incr':.15,'torso/torso-muscle-dorsi-incr':1,'torso/torso-vshape-incr':.55,'torso/torso-scale-horiz-incr':.35,'neck/neck-scale-horiz-incr':.6,'neck/neck-scale-depth-incr':.4,'stomach/stomach-tone-incr':1}
def mat(nom,col,rough=.45,**k):
    m=bpy.data.materials.new(nom);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    for a,x in k.items():b.inputs[a.replace('_',' ')].default_value=x
    return m
def objet(nom,v,f,m,lisse=True):
    me=bpy.data.meshes.new(nom);me.from_pydata([tuple(x) for x in v],[],f);me.update();o=bpy.data.objects.new(nom,me);bpy.context.collection.objects.link(o);me.materials.append(m)
    if lisse:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def sous(v,f):
    ids=sorted({i for x in f for i in x});r={i:k for k,i in enumerate(ids)};return v[ids],[[r[i] for i in x] for x in f],ids
def perso(mel=HOMME):
    v,F=charge(mel);sk=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    J={k:v[ix].mean(0) for k,ix in sk['joints'].items()}
    corps=[x for g,x in F if g=='body'];nv=len(v);sol=v[[i for x in corps for i in x],2].min();v[:,2]-=sol
    for k in J:J[k]=J[k]-np.array([0,0,sol])
    # --- poids
    poids={b:np.zeros(nv) for b in W}
    for b,l in W.items():
        for i,w in l:poids[b][i]=w
    B=sk['bones'];desc=lambda b:[b]+[y for x in B if B[x]['parent']==b for y in desc(x)]
    tete=sum(poids[b] for b in desc('head') if b in poids)
    # --- armature
    ar=bpy.data.armatures.new('os');A=bpy.data.objects.new('os',ar);bpy.context.collection.objects.link(A);bpy.context.view_layer.objects.active=A;bpy.ops.object.mode_set(mode='EDIT')
    garde=[b for b in B if b not in desc('head')[1:]]
    for b in garde:
        e=ar.edit_bones.new(b);e.head=J[B[b]['head']];e.tail=J[B[b]['tail']]
    for b in garde:
        p=B[b]['parent']
        if p:ar.edit_bones[b].parent=ar.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    def lie(o,ids):
        for b in garde:
            w=poids.get(b)
            if b=='head':w=tete
            if w is None:continue
            k=w[ids];nz=np.nonzero(k>1e-3)[0]
            if len(nz):
                g=o.vertex_groups.new(name=b)
                for i in nz:g.add([int(i)],float(k[i]),'REPLACE')
        m=o.modifiers.new('os','ARMATURE');m.object=A;m.use_deform_preserve_volume=True
    tb=sum(poids[b] for b in garde if b in poids and any(k in b for k in('arm','wrist','finger','metacarpal','clavicle','shoulder')))
    # --- corps sans tête
    peau=mat('peau',(.80,.80,.81),.47,Specular_IOR_Level=.45)
    cou=J[B['head']['head']][2]
    cc=[x for x in corps if tete[x].mean()<.93];cache=lambda x:bas+.035<v[x,2].min() and v[x,2].max()<han+.075
    haut=0;gen=J[B['lowerleg01.L']['head']][2];han=J[B['upperleg01.L']['head']][2];bas=gen+(han-gen)*.5
    vv,ff,ids=sous(v,[x for x in cc if not(cache(x) and v[x,2].mean()<han+.075 and abs(v[x,0]).max()<.32 and not any(tb[i]>.2 for i in x))]);C=objet('corps',vv,ff,peau);lie(C,ids)
    axe=(np.array(J[B['head']['head']])+np.array(J[B['neck01']['head']]))/2;vv=vv.copy();tt=tete[ids];rr=np.clip((tt-.45)/.4,0,1)[:,None]*.45   # le haut du cou rentre dans la tête : pas de raccord visible
    vv[:,:2]+=(np.array([axe[0],axe[1]])-vv[:,:2])*rr;C.data.vertices.foreach_set('co',vv.astype(np.float32).ravel());C.data.update()
    # --- tête : enveloppe lisse des points du crâne
    ht=[i for i in {i for x in corps for i in x} if tete[i]>.93];h=v[ht];cx=np.percentile(abs(h[:,0]),86);h=h[abs(h[:,0])<cx]
    bm=bmesh.new();[bm.verts.new(p) for p in h];r=bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=list({g for g in r['geom_interior']+r['geom_unused'] if isinstance(g,bmesh.types.BMVert)}),context='VERTS')
    me=bpy.data.meshes.new('tete');bm.to_mesh(me);H=bpy.data.objects.new('tete',me);bpy.context.collection.objects.link(H);me.materials.append(peau)
    m=H.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.006;m.use_smooth_shade=True;m=H.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=60
    g=H.vertex_groups.new(name='head');g.add(range(len(me.vertices)),1,'REPLACE')
    H.parent=A;H.parent_type='BONE';H.parent_bone='head';H.matrix_parent_inverse=(A.matrix_world@A.pose.bones['head'].matrix@__import__('mathutils').Matrix.Translation((0,A.data.bones['head'].length,0))).inverted()
    # --- short : peau du bassin et des cuisses, décollée et lissée
    haut=J[B['spine05']['head']][2]+.045 if 'spine05' in B else 1.0;gen=J[B['lowerleg01.L']['head']][2];han=J[B['upperleg01.L']['head']][2];bas=gen+(han-gen)*.5
    bras=sum(poids[b] for b in garde if b in poids and any(k in b for k in('arm','wrist','finger','metacarpal','clavicle','shoulder')))
    sh=[x for x in cc if bas<v[x,2].mean()<han+.115 and bras[x].mean()<.2];sv,sf,sid=sous(v,sh)
    
    ar_=[set() for _ in sv]
    for x in sf:
        for i,k in zip(x,x[1:]+x[:1]):ar_[i].add(k);ar_[k].add(i)
    nor_=np.zeros_like(sv)
    for x in sf:
        q=np.cross(sv[x[1]]-sv[x[0]],sv[x[2]]-sv[x[0]]);nor_[x]+=q/(np.linalg.norm(q)+1e-9)
    nor_/=np.linalg.norm(nor_,axis=1)[:,None]+1e-9;sv0=sv.copy()
    for _ in range(10):sv=sv*.5+np.array([sv[list(k)].mean(0) for k in ar_])*.5
    ec=((sv-sv0)*nor_).sum(1);oz=np.clip((sv0[:,2]-bas)/.10,0,1);sv=sv+nor_*(np.maximum(0,-ec)+.004+.007*oz)[:,None]
    noir=mat('short',(.012,.013,.016),.62,Sheen_Weight=.3);S=objet('short',sv,sf,noir);lie(S,sid)
    m=S.modifiers.new('c','CORRECTIVE_SMOOTH');m.factor=.6;m.iterations=14
    m=S.modifiers.new('e','SOLIDIFY');m.thickness=.004;m.offset=1
    m=C.modifiers.new('c','CORRECTIVE_SMOOTH');m.factor=.6;m.iterations=14
    for o in(C,S):m=o.modifiers.new('sub','SUBSURF');m.levels=1;m.render_levels=2
    # --- zones qui s'allument : une couleur par zone, dosée par le matériau
    def zones(o,ids,P0):
        g=lambda *n:sum(poids[b][ids] for b in poids if any(b.startswith(k) for k in n));z=v[ids];ax=np.clip((han+.05-z[:,2])/.08,0,1)
        cui=g('upperleg');jam=np.clip(cui+g('lowerleg','foot','toe'),0,1);av=np.clip(.5-(z[:,1]-J[B['upperleg01.L']['head']][1])/.08,0,1);ge=np.clip((z[:,2]-gen-.03)/.07,0,1)
        quad=np.clip(cui*1.2,0,1)*av*ge;ar=np.clip((z[:,1]-J[B['upperleg01.L']['head']][1]-.005)/.05,0,1);fes=ar*np.clip((z[:,2]-(han-.13))/.05,0,1)*np.clip((han+.13-z[:,2])/.05,0,1)
        pied=np.clip(g('foot','toe')*1.3,0,1)*np.clip((.16-z[:,2])/.05,0,1);dos=ar*0+np.clip(g('spine')*1.1,0,1)*np.clip((z[:,1]-.02)/.05,0,1)
        for n,x in dict(jambe=jam,quad=np.maximum(quad,0),fessier=fes,pied=pied,dos=dos).items():
            a=o.data.attributes.new('z_'+n,'FLOAT','POINT');a.data.foreach_set('value',np.asarray(x,np.float32))
    zones(C,ids,vv);zones(S,sid,sv)
    for m_ in(peau,noir):
        t=m_.node_tree;b=t.nodes['Principled BSDF'];som=None
        for n in('jambe','quad','fessier','pied','dos'):
            a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='z_'+n;k=t.nodes.new('ShaderNodeMath');k.operation='MULTIPLY';k.name='allume_'+n;k.inputs[1].default_value=0;t.links.new(a.outputs['Fac'],k.inputs[0])
            if som:c=t.nodes.new('ShaderNodeMath');c.operation='MAXIMUM';t.links.new(som.outputs[0],c.inputs[0]);t.links.new(k.outputs[0],c.inputs[1]);som=c
            else:som=k
        mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[6].default_value=b.inputs['Base Color'].default_value;mx.inputs[7].default_value=(.03,.2,1,1);t.links.new(som.outputs[0],mx.inputs[0]);t.links.new(mx.outputs[2],b.inputs['Base Color'])
        b.inputs['Emission Color'].default_value=(.03,.2,1,1);e=t.nodes.new('ShaderNodeMath');e.operation='MULTIPLY';e.inputs[1].default_value=.33;t.links.new(som.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],b.inputs['Emission Strength'])
    # --- repères utiles
    return dict(corps=C,os=A,tete=H,short=S,v=vv,J={b:(J[B[b]['head']],J[B[b]['tail']]) for b in garde},poids={b:poids[b][ids] for b in poids},peau=peau,noir=noir)
def allume(P,**k):
    for m in(P['peau'],P['noir']):
        for n in('jambe','quad','fessier','pied','dos'):m.node_tree.nodes['allume_'+n].inputs[1].default_value=k.get(n,0)
