import bpy,sys,math,time;sys.path.insert(0,'.');bpy.ops.wm.read_factory_settings(use_empty=True)
from corps3d import *
def zone(loc,cible,e,t,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=t;l.color=col;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return o
def decor(x=540,y=960,s=24):
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=s;S.cycles.use_denoising=True;S.render.resolution_x=x;S.render.resolution_y=y;S.render.use_persistent_data=True;S.cycles.max_bounces=4
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.0015,.002,.003,1)
    zone((-2.7,-1.5,2.9),(0,0,1.0),210,.5);zone((2.4,1.7,2.0),(0,0,1.0),190,.7,(.72,.85,1));zone((-2.3,1.9,1.9),(0,0,1),150,.8,(.65,.82,1));zone((2.4,-3.2,1.6),(0,0,.9),34,1.4)
    sol=mat('sol',(.006,.007,.008),.5,Specular_IOR_Level=.25);objet('sol',np.array([(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],float),[[0,1,2,3]],sol,False)
    zone((0,-.4,4.2),(0,0,0),26,1.2).name='haut'
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';return S
def camera(ang,dist=4.6,h=1.15,vise=.92,lens=50):
    S=bpy.context.scene;o=S.camera
    if not o:o=bpy.data.objects.new('c',bpy.data.cameras.new('c'));bpy.context.collection.objects.link(o);S.camera=o
    o.data.lens=lens;a=math.radians(ang);o.location=(math.sin(a)*dist,-math.cos(a)*dist+.08,h);o.rotation_euler=(Vector((0,.08,vise))-o.location).to_track_quat('-Z','Y').to_euler();return o
def barre(disques=((.225,.05),(.225,.05),(.16,.035))):
    met=mat('metal',(.10,.10,.11),.34,Metallic=1);noir=mat('fonte',(.006,.006,.007),.62,Specular_IOR_Level=.3);rouge=mat('bleu',(.05,.16,.8),.4);r=bpy.data.objects.new('barre',None);bpy.context.collection.objects.link(r)
    def cyl(x0,x1,ray,m,b=0):
        bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=ray,depth=abs(x1-x0),location=((x0+x1)/2,0,0),rotation=(0,math.pi/2,0));o=bpy.context.object;o.data.materials.append(m);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.parent=r
        d=o.modifiers.new('b','BEVEL');d.width=b or .002;d.segments=3;d.limit_method='ANGLE';return o
    cyl(-.62,.62,.014,met)
    for s in(-1,1):
        cyl(s*.62,s*.90,.025,met);cyl(s*.605,s*.63,.036,met)
        for i,(q,e) in enumerate(disques):
            x=.64+i*.056;cyl(s*x,s*(x+e),q,noir,.01);cyl(s*(x-.001),s*(x+e+.001),q*.30,noir,.004)
    return r

def eclaire():
    """les projecteurs n'éclairent que le personnage et la barre ; le sol ne reçoit que la lumière du haut (ombre douce sous les pieds)"""
    k=bpy.data.collections.new('sujet')
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name!='sol':k.objects.link(o)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name!='haut':o.light_linking.receiver_collection=k

LUM={}
def regard(P,force=1,**z):
    """force<1 : tout s'assombrit sauf les zones allumées"""
    for o in bpy.data.objects:
        if o.type=='LIGHT':LUM.setdefault(o.name,o.data.energy);o.data.energy=LUM[o.name]*force
    allume(P,**z)
VUES={'A':dict(ang=30,dist=4.5,h=1.1,vise=.86),'B':dict(ang=66,dist=4.3,h=.95,vise=.86)}
def projection():
    S=bpy.context.scene;bpy.context.view_layer.update();c=S.camera;x,y=S.render.resolution_x,S.render.resolution_y
    M=np.array(c.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=x,y=y))@np.array(c.matrix_world.inverted());return M.tolist()
