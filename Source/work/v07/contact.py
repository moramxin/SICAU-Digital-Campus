"""Waterproofed plant decks, contact attenuation and ponding around plant mounts."""
import bpy,json,numpy as np
from pathlib import Path
from math import *
from mathutils import Vector as V
D=Path(__file__).resolve().parent
s=bpy.context.scene;O=Path(__file__).resolve().parents[3]
records=json.loads((O/'QA/roof.json').read_text(encoding='utf8'))
for key in ['LIB | 中庭','HALL | 大跨屋面','B03 | 挑檐','B01 | 弧形挑檐','LIB | 北馆']:
    ob=bpy.data.objects.get(key)
    if not ob:continue
    mesh=ob.data
    if not mesh.materials.get('roof'):mesh.materials.append(bpy.data.materials['roof'])
    r=mesh.materials.find('roof')
    for p in mesh.polygons:
        if p.normal.z>.998 and p.area>4:p.material_index=r
dims={'panel':(3.,1.62),'tank':(5.85,3.85),'round':(3.9,2.84),'plant':(4.88,3.58),'dish':(1.07,1.07),'mast':(.9,.83),'tower':(2.,2.)}
def pack(a,name):
    H,W=a.shape
    img=bpy.data.images.new(name,W,H,alpha=False,float_buffer=False,is_data=True)
    img.colorspace_settings.name='Non-Color'
    b=np.ones((H,W,4),np.float32);b[:,:,:3]=a[:,:,None]
    img.pixels.foreach_set(b.ravel());img.update();img.pack();return img
def inject(img,names,fx,fy,xx,yy,deck=False):
 for key in names:
    mat=bpy.data.materials.get(key)
    if not mat:continue
    t=mat.node_tree;b=t.nodes.get('Principled BSDF')
    if b is None:continue
    c=b.inputs['Base Color']
    if not c.is_linked:continue
    def nd(k,x,y):
        n=t.nodes.new('ShaderNode'+k);n.location=(x,y);return n
    link=t.links.new
    p=nd('NewGeometry',-1640,-3100).outputs['Position']
    v=nd('VectorMath',-1390,-3100);v.operation='MULTIPLY_ADD';link(p,v.inputs[0]);v.inputs[1].default_value=(fx,fy,0);v.inputs[2].default_value=(xx*fx,yy*fy,0)
    n=nd('TexImage',-1140,-3100);n.image=img;n.extension='EXTEND';link(v.outputs[0],n.inputs[0])
    a=nd('MixRGB',-742,-3020);a.blend_type='MULTIPLY';a.inputs[0].default_value=1.
    link(c.links[0].from_socket,a.inputs[1]);link(n.outputs[0],a.inputs[2])
    output=a.outputs[0]
    if deck:
        seam=nd('TexBrick',-1092,-3580);seam.label='保护层 · 分仓缝';seam.offset=0;seam.offset_frequency=2
        link(p,seam.inputs[0])
        for k,vv in [('Color1',(.947,.948,.924,1)),('Color2',(.788,.808,.818,1)),('Mortar',(.41,.4,.39,1)),('Scale',1.),('Mortar Size',.014),('Mortar Smooth',.78),('Brick Width',3.86),('Row Height',3.46)]:seam.inputs[k].default_value=vv
        m=nd('MixRGB',-421,-3100);m.blend_type='MULTIPLY';m.inputs[0].default_value=.735
        link(output,m.inputs[1]);link(seam.outputs[0],m.inputs[2]);output=m.outputs[0]
    link(output,c)
def roofs():
    S=4;ox,oy=475,355;W,H=2480,4800
    shade=np.ones((H,W),np.float32)
    def footprint(x,y,ang,w,l):
        i=int((x+ox)*S);j=int((y+oy)*S)
        a=max(0,i-28);b=min(W,i+29);c=max(0,j-28);d=min(H,j+29)
        if d<c or b<a:return
        u=np.arange(a,b)/S-ox-x;v=(np.arange(c,d)/S-oy-y)[:,None]
        dx=abs(u*cos(ang)+v*sin(ang))-w*.5
        dy=abs(-u*sin(ang)+v*cos(ang))-l*.5
        dist=np.hypot(np.maximum(dx,0),np.maximum(dy,0))
        shade[c:d,a:b]*=1.-.44*np.exp(-dist/.35)-.188*np.exp(-dist/1.08)
    for key,items in records.items():
        for kind,x,y,z,r in items:footprint(x,y,r,*dims[kind])
    for o in s.objects:
        if o.name.startswith('屋面机组 | '):
            x,y,z=o.matrix_world.translation;footprint(x,y,o.rotation_euler.z,3.59,1.87)
    inject(pack(shade,'屋面 · 设备脚座积灰与潮印'),('roof',),S/W,S/H,ox,oy,True)
def gardens():
    S=12;ox,oy=155,42;W,H=2064,2796
    shade=np.zeros((H,W),np.float32);near=np.zeros_like(shade)
    for c in s.collection.children:
        if not c.name.startswith(('游园 · 树下','景观 · 中轴树荫','街道 · 支路架空线')):continue
        for o in c.all_objects:
            if o.type!='MESH':continue
            coords=np.empty(3*len(o.data.vertices),dtype='f');o.data.vertices.foreach_get('co',coords)
            m=np.asarray(o.matrix_world,dtype='f');w=coords.reshape(-1,3)@m[:3,:3].T+m[:3,3]
            x=((w[:,0]+ox)*S).astype('i');y=((w[:,1]+oy)*S).astype('i');z=w[:,2]
            k=(z>.11)&(z<3.32)&(x>=1)&(y>=1)&(x<W-1)&(y<H-1)
            np.maximum.at(shade,(y[k],x[k]),.93-z[k]*.12);np.maximum.at(near,(y[k],x[k]),(1-z[k]*1.8).clip(0.,1.))
    def blur(a,k):
        for axis in (0,1):
            pad=[(0,0),(0,0)];pad[axis]=(k+1,k)
            b=np.pad(a,pad);np.cumsum(b,axis=axis,out=b);l=2*k+1
            a=((b[l:]-b[:-l]) if axis==0 else (b[:,l:]-b[:,:-l]))/l
        return a
    ao=(1.-.33*np.sqrt(blur(near,2).clip(0,1))-.38*blur(blur(shade,5),4)-.16*blur(blur(shade,12),9)).clip(.33,1)
    inject(pack(ao,'庭院 · 树池与桌椅下方的天光'),('stone','pave','lawn','road','书院 · 六角水泥花砖','四教 · 广场砖','地面 · 青石','地面 · 青石浅'),S/W,S/H,ox,oy)
bpy.context.view_layer.update()
roofs();gardens()
print('Roof trays and park seating contact fields packed.',flush=True)
