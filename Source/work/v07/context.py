"""Residential skyline. Respect V06 lift heads, balconies and the lowered entrance-side building."""
from pathlib import Path
import bpy,random
from math import sin,cos,tau,hypot
from mathutils import Vector
C=bpy.data.collections.new('V07 · 校外居民楼细部')
bpy.data.collections['校外 · 城市'].children.link(C)
C['说明']='校外背景按城市街坊补景，远处采用简化剪影。'
materials={m.name.split(' · ',1)[-1]:m for m in bpy.data.materials if m.name.startswith('天府 · ')}
def material(k,c,metal=.0,r=.61):
    m=bpy.data.materials.new('远景 · '+k)
    if not m.node_tree:m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs[0].default_value=m.diffuse_color=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
    bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=r
    materials[k]=m
material('白铁','BCBDB1',.41,.44)
material('阴缝','454E50',.24)
material('暖墙','B4A994')
material('篷布','63858B')
material('窗披','817870')
material('保温','D3CCB9')
# Vary occupancy, grime and sky reflections per individual 2.85 m bay, retaining the source wall pattern.
for j in range(5):
    m=materials['住'+str(j)];t=m.node_tree
    bs=t.nodes.get('Principled BSDF')
    if not bs.inputs[0].is_linked:continue
    mix=bs.inputs[0].links[0].from_node
    if mix.type!='MIX_RGB':continue
    def nd(k,x,y):
        n=t.nodes.new('ShaderNode'+k);n.location=x,y;return n
    geo=next(n for n in t.nodes if n.type=='NEW_GEOMETRY')
    p=nd('VectorMath',-1640,-512);p.operation='MULTIPLY';t.links.new(geo.outputs['Position'],p.inputs[0]);p.inputs[1].default_value=(1/2.85,1/2.85,1/3.12)
    f=nd('VectorMath',-1390,-518);f.operation='FLOOR';t.links.new(p.outputs[0],f.inputs[0])
    v=nd('TexWhiteNoise',-1155,-531);v.label='分户窗帘与反射率';t.links.new(f.outputs[0],v.inputs[0])
    c=nd('ValToRGB',-894,-538);t.links.new(v.outputs['Value'],c.inputs[0])
    cr=c.color_ramp;cr.elements[0].color=(.032,.049,.062,1);cr.elements[1].color=(.231,.222,.189,1)
    cr.elements.new(.817).color=(.114,.15,.175,1)
    t.links.new(c.outputs['Color'],mix.inputs[2])
    r=nd('Math',-268,-317);r.operation='MULTIPLY_ADD';t.links.new(mix.inputs[0].links[0].from_socket,r.inputs[0]);r.inputs[1].default_value=-.49;r.inputs[2].default_value=.84
    t.links.new(r.outputs[0],bs.inputs['Roughness'])
seed=random.Random(212211);U=seed.uniform;pick=seed.choice
verts=[];faces=[];indices=[];slots={}
def add(v,ps,m):
    k=len(verts);verts.extend(v);faces.extend(tuple(i+k for i in p) for p in ps)
    indices.extend([slots.setdefault(m,len(slots))]*len(ps))
def flush(name):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces)
    for k in slots:me.materials.append(materials[k])
    me.polygons.foreach_set('material_index',indices);me.update()
    ob=bpy.data.objects.new(name,me);C.objects.link(ob);verts.clear();faces.clear();indices.clear();slots.clear()
def box(x,y,w,d,b,h,m):
    add([(x+i*w*.5,y+j*d*.5,z) for z in (b,h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def end(x,y,w,d,b,h,m):
    # Viewed from below, these cantilevers need undersides.
    box(x,y,w,d,b,h,m)
    faces.append(tuple(len(verts)+k for k in (-8,-5,-6,-7)));indices.append(slots['阴缝'])
def cyl(x,y,b,h,r,m,n=10):
    add([(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for z in (b,h) for i in range(n)],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n))],m)
me=bpy.data.objects['天际线 · 温江街坊'].data
sites=[]
for p in me.polygons:
    if p.normal.z<.99 or not me.materials[p.material_index].name.startswith('天府 · 住'):continue
    vs=[me.vertices[k].co for k in p.vertices]
    w=max(v.x for v in vs)-min(v.x for v in vs);d=max(v.y for v in vs)-min(v.y for v in vs)
    x,y,h=p.center
    if w<14 or d<9 or h<8:continue
    # Roof deck always reaches h+.87, including the reshaped tower near the gate.
    dist=min(hypot(x+130,y-yb) for yb in (-210,0,212,450,585))
    sites.append((dist,x,y,h,w,d))
sites.sort()
for i,(dist,x,y,h,w,d) in enumerate(sites):
    z=h+.87
    if dist>=760:
        # On the farthest towers the original mesh lacks the lift overrun entirely.
        if hypot(x+115,y-243)>1488:
            box(x-w*.155,y,w*.3,d*.4,z,z+U(1.7,3.9),pick(['屋脊','构架','屋面']))
        elif U(0,1)<.63:
            box(x+w*.23,y-d*.29,3.8,2.7,z,z+U(1.1,2.7),pick(['构架','屋面','暖墙']))
        continue
    tone=pick(['白铁','暖墙','屋面','构架'])
    # Lift machine head in V06 is x-.16*w, y, footprint 7 x 6, height h+3.45.
    a=x-w*.16
    box(a,y,7.23,6.24,h+3.45,h+3.64,'屋脊')
    box(a+1.38,y,1.53,1.32,h+3.64,h+4.57,tone)
    for sign in (-1,1):
        box(x+sign*w*.5,y,.21,d+.2,z,z+.64,tone)
    box(x,y-d*.5,w,.19,z,z+.65,tone)
    # Rails connect the raised bay walls along the rear.
    box(x,y+d*.5,w*.44-2.8,.19,z,z+.52,tone)
    if dist>=500:continue
    for s in (-1,1):
        for j in range(4):
            X=x+s*(w*.5-.68);Y=y-d*.33+j*.79
            box(X,Y,.48,.48,z,z+1.23,'屋面');box(X,Y,.59,.59,z+1.23,z+1.33,'白铁')
    if U(0,1)<.68:
        ax=x+w*.18;ay=y-d*.327
        box(ax,ay,3.95,1.95,z,z+.21,'屋脊')
        for side in (-1,1):
            qx=ax+side*.9
            cyl(qx,ay,z+.21,z+2.31,.735,'白铁',12)
            for dh in [1.04,1.86,2.29]:cyl(qx,ay,z+dh,z+dh+.048,.767,'屋脊',12)
            cyl(qx,ay,z+2.31,z+2.4,.22,'屋脊')
        box(ax,ay-.84,2.98,.135,z+.35,z+.49,'白铁')
    else:
        for u in range(3):
            X=x+w*.16+(u-1)*1.41;Y=y-d*.30
            box(X,Y,1.24,1.27,z,z+1.32,'构架');cyl(X,Y,z+1.32,z+1.37,.46,'阴缝',8)
    for sign in (-1,1):
        X=a+sign*.304
        box(X,y-3.28,.067,.068,z,h+4.3,'阴缝')
        box(X,y-3.13,.066,.32,h+3.66,h+3.73,'阴缝')
    for n in range(9):
        dz=z+n*.345+.24
        box(a,y-3.28,.67,.06,dz,dz+.057,'屋面')
    for j in range(2):
        y0=y-d*.5-.125
        X=x+(-1 if j else 1)*w*.31
        box(X+.69,y0-1.57,.14,.14,3.45,h-.17,'屋脊')
        for level in range(2,round(h/3.12)):
            z0=level*3.12
            end(X,y0-1.7,4.35,.77,z0-.057,z0+.189,tone)
            if U(0,1)<.4:
                end(X-.91,y0-1.897,1.07,.43,z0+.22,z0+.909,'保温')
                box(X-.91,y0-2.119,.72,.039,z0+.31,z0+.816,'屋脊')
            if U(0,1)<.18:
                end(X,y0-2.065,2.04,1.14,z0+2.48,z0+2.607,pick(['篷布','窗披','白铁']))
    if dist<355 and len(faces)<117000:
        for sign in (-1,1):
            X=x+sign*w*.5
            for level in range(2,round(h/3.12)):
                z0=level*3.12
                for side in (-1,1):
                    Y=y+side*(d*.25+1.26)
                    end(X+sign*.21,Y,.54,d*.5-2.55,z0-.013,z0+.156,tone)
                    if U(0,1)<.36:
                        end(X+sign*.39,Y,.86,2.35,z0+2.59,z0+2.716,'窗披')
    if i==94:flush('近街 · 分户挑檐、外机、储罐与屋顶风帽')
flush('远街 · 女儿墙与升降机塔楼')
print('V07 streets',len(sites),'near',sum(x[0]<500 for x in sites),'mesh count',len(C.objects),'faces',sum(len(o.data.polygons) for o in C.objects),flush=True)
