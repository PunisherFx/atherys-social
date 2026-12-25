"""python image.py <nom> [t=1] [ang=30] [quad=1 fessier=1 jambe=1 dos=1 pied=1] [barre=1] [essai=1]
Image fixe pour les slideshows, comme celles de Figma : fond blanc, muscles bleus.
Écrit assets/persos/<nom>.png, puis lancer python moteur/detourer.py.  t : 0 debout, 1 en bas du squat ; ang : 0 de face, 90 de côté, 180 de dos."""
from scene import *
import corps_ia,pose_ia,os
from PIL import Image
o=dict(t=1,ang=30,barre=1,essai=0);z={}
for a in sys.argv[2:]:
    k,v=a.split('=');(o if k in o else z)[k]=float(v)
inconnues=set(z)-{'jambe','quad','fessier','pied','dos','ischio'}
if inconnues:sys.exit('zones inconnues : '+', '.join(inconnues))
ici=os.path.dirname(os.path.abspath(__file__));P=corps_ia.perso();e=o['essai']
S=decor(*((512,640,16) if e else (1024,1280,24)));r=barre();S.view_settings.view_transform='Standard';S.view_settings.look='None';S.render.film_transparent=True;S.render.threads_mode='FIXED';S.render.threads=3
for l in [x for x in bpy.data.objects if x.type=='LIGHT']:bpy.data.objects.remove(l)
S.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.62
a=math.radians(o['ang'])
def autour(d,h,da):b=a+math.radians(da);return(math.sin(b)*d,-math.cos(b)*d,h)
zone(autour(3.2,3.4,-48),(0,0,.9),95,1.6);zone(autour(3.4,2.0,62),(0,0,.9),26,2.4)
eclaire();bpy.data.objects['sol'].is_shadow_catcher=True
b=bpy.data.objects['sol'].active_material.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.8,.8,.8,1);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0
for m in bpy.data.materials:
    if 'peau' in m.name or 'short' in m.name:
        b=m.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(.10,.22,.9,1);[setattr(n.inputs[7],'default_value',(.10,.22,.90,1)) for n in m.node_tree.nodes if n.type=='MIX']
p=pose_ia.Pose(P);r.location=pose_ia.squat(p,o['t'])
if not o['barre']:
    for x in[r,*r.children]:x.hide_render=True
allume(P,**z);[setattr(P['noir'].node_tree.nodes['allume_'+n].inputs[1],'default_value',0) for n in('jambe','quad')]  # le short reste noir
camera(o['ang'],5.0,1.05,.93-.22*o['t'],76-14*(1-o['t']))
f=os.path.join(ici,'../assets/persos',sys.argv[1]+'.png') if not e else os.path.abspath(sys.argv[1]+'.png')
S.render.image_settings.color_mode='RGBA';S.render.filepath=f;bpy.ops.render.render(write_still=True)
i=np.array(Image.open(f).convert('RGBA')).astype(float);i[...,3]=np.clip((i[...,3]-52)/(255-52),0,1)*255  # l'ombre s'éteint avant le bord
i=Image.fromarray(i.astype(np.uint8));Image.alpha_composite(Image.new('RGBA',i.size,'white'),i).convert('RGB').save(f);print('image',f)
