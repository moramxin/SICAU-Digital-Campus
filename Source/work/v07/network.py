"""Wenjiang · V07. Ground-based pedestrian links, crossings & school slow streets.
Read original centre lines and survey polygons. Keep the V06 road heights and surface shaders.
"""
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix
import bpy, bmesh, json, random
from collections import defaultdict
D=Path(__file__).resolve().parent
exec((D.parent/'real'/'meshkit.py').read_text(encoding='utf8'))
rng=random.Random(79627);U=rng.uniform
def center(p):return tuple((min(x)+max(x))/2 for x in zip(*p))
mats=bpy.data.materials
C=bpy.data.collections.new('07 · 慢行系统与街道节点')
bpy.context.scene.collection.children.link(C)
C['设计说明']='依据场地既有中心线、已建门廊和道路高程细化步道与净空。导向、缘石和过街位置为视觉推定。'
def sub(n):
    c=bpy.data.collections.new(n);C.children.link(c);return c
foot=sub('07 · 院门与树间支径')
street=sub('07 · 慢行标识与路面导向')
curbs=sub('07 · 街角降坡与提示铺装')
def shade(name,hex,base='地面 · 旧白线',mix=.69):
    m=mats[base].copy();m.name=name;t=m.node_tree
    color=tuple((int(hex[i:i+2],16)/255)**2.2 for i in range(0,6,2))+(1.,)
    m.diffuse_color=color
    bs=t.nodes.get('Principled BSDF')
    n=t.nodes.new('ShaderNodeMixRGB');n.location=bs.location-V((258,100));n.blend_type='MIX';n.inputs[0].default_value=mix
    if bs.inputs[0].is_linked:t.links.new(bs.inputs[0].links[0].from_socket,n.inputs[1])
    else:n.inputs[1].default_value=bs.inputs[0].default_value
    n.inputs[2].default_value=color;t.links.new(n.outputs[0],bs.inputs[0])
    return m.name
och=shade('导向 · 陶土盲砖','B48646','stone',.83)
rib=shade('导向 · 烧结防滑条','C9A15C','stone',.80)
line=shade('导向 · 磨耗象牙白','EEECE0',mix=.19)
fade=shade('导向 · 磨耗青灰','688E83',mix=.87)
off=shade('导向 · 浅砂色侧带','B6AE98','stone',.47)
edge='地面 · 青石'
mort='地面 · 接缝'
g=Geo()
plan={i['id']:i for i in json.loads((D.parents[1]/'refs/01_Plans/site_m.json').read_text(encoding='utf8'))['features']}
def inside(p,x,y):
    ok=False
    for a,b in zip(p,p[1:]+p[:1]):
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]:ok=not ok
    return ok
def length(p,q):return hypot(p[0]-q[0],p[1]-q[1])
def local(e,x,y):return ((x-e.x)*e.c+(y-e.y)*e.s,(x-e.x)*e.s-(y-e.y)*e.c)
def road(ident):return 'R'+str(ident)+'_0'
allroads={}
for ob in bpy.data.collections['Roads'].objects:
    if 'width_m' not in ob:continue
    a=[ob.matrix_world@v.co for v in ob.data.vertices]
    n=len(a)//4
    p=[tuple(((a[j]+a[2*n-1-j])*.5).xy) for j in range(n)]
    for i,(v,b) in enumerate(zip(p,p[1:])):
        e=Edge(v,b)
        e.wd=ob['width_m']*.5;e.h=max(q.z for q in a);e.name=ob.name;e.seg=i
        allroads[(ob.name,i)]=e
def seg(num,i=0):return allroads[road(num),i]
def pad(e,x0,x1,y0,y1,z,t,m):
    if x1>x0 and y1>y0:g.strip(e,x0,x1,z,t,y1,m,y1-y0)
def rectangle(e,x0,x1,y0,y1,h,m):
    vs=[e.p(x,y,h) for x,y in [(x0,y1),(x1,y1),(x1,y0),(x0,y0)]]
    g.add(vs,[(0,1,2,3)],m)
def plate(e,coords,m):
    vs=[e.p(x,y,h) for x,y,h in coords]
    g.add(vs,[tuple(range(len(vs)))],m)
def raised(e,x0,x1,y0,y1,h0,h1,m):
    bottom=.004
    pts=[(x0,y0,h0),(x1,y0,h0),(x1,y1,h1),(x0,y1,h1)]
    g.add([e.p(x,y,bottom) for x,y,h in pts]+[e.p(x,y,h) for x,y,h in pts],cube,m)
def taper(e,a,b,d,width,z0,z1,mat):
    pts=[(a,d-width,z0),(b,d-width,z1),(b,d,z1),(a,d,z0)]
    g.add([e.p(x,y,.016) for x,y,z in pts]+[e.p(x,y,z) for x,y,z in pts],cube,mat)
def pave_line(a,b,w,z,tag):
    # Solid subbase, fine sandstone edge, contrasting edge joint and threshold.
    e=Edge(a,b)
    if e.w<.22:return
    pad(e,0,e.w,-w*.5,w*.5,-.021,z,'pave')
    for k in (-1,1):
        d=k*(.5*w-.085)
        pad(e,0,e.w,d-.085,d+.085,.015,z+.003,edge)
        for j in range(1,round(e.w/1.3)):
            u=e.w*j/round(e.w/1.3);rectangle(e,u-.008,u+.008,d-.081,d+.081,z+.0038,mort)
    for u in (.48,e.w-.57):
        if .24<u<e.w-.19:rectangle(e,u-.047,u+.047,-w*.5+.17,w*.5-.17,z+.0016,off)
    if e.w>11.:
        for j in range(1,int(e.w/4.5)):
            u=j*4.5; rectangle(e,u-.014,u+.014,-w*.5+.17,w*.5-.17,z+.002,edge)
    return e
# Match the door canopy axis of existing non-academic buildings rather than their centroid.
poly=[(key,ob['xy_m']) for key,ob in plan.items() if ob['kind'] in ('building','surface')]
trees=[tuple(o.matrix_world.translation.xy) for o in bpy.data.collections['行道树 · 乔木'].objects]
shrubs=[o for o in bpy.context.scene.objects if o.name.startswith(('小叶黄杨','红花檵木'))]
def edge_info(p):
    return max((Edge(a,b) for a,b in zip(p,p[1:]+p[:1])),key=lambda e:e.w)
def route_clear(a,b,width,key):
    f=Edge(a,b)
    for tid,p in poly:
        if tid==key:continue
        if max(i[0] for i in p)<min(a[0],b[0])-2 or min(i[0] for i in p)>max(a[0],b[0])+2:continue
        if max(i[1] for i in p)<min(a[1],b[1])-2 or min(i[1] for i in p)>max(a[1],b[1])+2:continue
        if any(inside(p,*f.xy(f.w*j/n,d)) for n in [max(2,ceil(f.w/.67))] for j in range(n+1) for d in [-.5*width,0,.5*width]):return False
    for p in trees:
        if abs(p[0]-a[0])>f.w+2 or abs(p[1]-a[1])>f.w+2:continue
        x,y=local(f,*p)
        if -.65<x<f.w+.55 and abs(y)<width*.5+.32:return False
    return inside(plan['CAMPUS']['xy_m'],*b)
def trim_path(f,w):
    # Only clear the scattered shrubs that would otherwise protrude into a path.
    for o in shrubs:
        pos=o.matrix_world.translation
        if abs(pos.x-f.x)>f.w+2 or abs(pos.y-f.y)>f.w+2:continue
        u,d=local(f,pos.x,pos.y)
        if -.05<=u<=f.w+.55 and abs(d)<w*.5+.34:
            o.hide_render=True;o.hide_viewport=True
links=[];destinations=defaultdict(list)
for key,p in poly:
    if not (key.startswith(('W929','W932','W927')) or key in ('FOOD','HALL','B05','B06','VET','RICE')):continue
    e=edge_info(p);x,y=e.xy(e.w*.5,.53)
    cand=[]
    for f in allroads.values():
        u,d=local(f,x,y)
        if abs(d)>48 or u< -18 or u>f.w+18:continue
        sign=1 if d>=0 else -1
        for ofs in (0,-2.6,2.6,5.,-5.,8.,-8.,11.,-11.):
            q=max(1.75,min(u+ofs,f.w-1.75));b=f.xy(q,sign*(f.wd+1.81))
            l=length((x,y),b)
            if not 1.45<l<43:continue
            ratio=((b[0]-x)*e.s-(b[1]-y)*e.c)/l
            if ratio<.35:continue
            cand.append((l+6*(1-ratio)+abs(ofs)*.19,b,f,q,sign))
    for _,b,f,q,sign in sorted(cand,key=lambda x:x[0]):
        w=3.38 if key in ('FOOD','HALL','B05','B06') else 2.52
        if not route_clear((x,y),b,w,key):
            w=1.94
            if not route_clear((x,y),b,w,key):continue
        z=.039+len(links)*.000213
        pa=pave_line((x,y),b,w,z,key)
        # Tie the last door sill to the projected landings with four narrow honed treads.
        pad(e,e.w*.5-2.42,e.w*.5+2.42,.44,1.68,.012,.092,'stone')
        pad(e,e.w*.5-2.55,e.w*.5+2.55,.6,2.07,.008,.063,off)
        pad(e,e.w*.5-2.36,e.w*.5+2.36,.47,1.05,.017,.137,'stone')
        trim_path(pa,w)
        obj0=g.finish('入户 · '+key+'  '+plan[key]['name'],foot)
        obj0['road']=f.name
        links.append((key,round(pa.w,1)));destinations[f.name,f.seg].append(q)
        break
# Existing gap at the pocket garden to the east of the main avenue.
pave_line((-133.97,129.5),(-125.,129.5),2.70,.042,'P01')
# South apron to teaching buildings. Keep the ceremonial axis and existing activity stands clear.
for a,b,w in [((-92.88,76.29),(-92.88,81.99),1.92),((-101.73,-55.12),(-101.73,-73.39),2.45),
              ((-116.5,-53.94),(-116.5,-57.21),2.74)]:
    if not route_clear(a,b,w,''):continue
    pa=pave_line(a,b,w,.042,'')
    trim_path(pa,w)
g.finish('节点 · 教学前场与一教西口公园接驳',foot)
print('V07 local branches',len(links),links,flush=True)
# Crossing positions of the reference scene and local links where pedestrian generators face each other.
crosses=defaultdict(list)
def crossing(num,idx,coord):
    e=seg(num,idx)
    u=(coord-e.x)/e.c if abs(e.c)>abs(e.s) else (coord-e.y)/e.s
    if 3.1<u<e.w-3.1:crosses[e].append(u)
for num,i,k in [(927102033,0,89),(927102033,0,209),(927080723,0,141),(927080723,2,62),(927080723,5,-42),(927080725,9,4),(927084047,1,-268),
                (927080721,1,-92.88),(927080720,2,-101.73),(927080726,0,319),(927080727,1,412),(927080724,2,-313.6),(927080719,2,376)]:
    crossing(num,i,k)
# Replace former raised markings and locally lower continuous kerbs without disturbing the lighting poles.
legacy=bpy.data.objects['步道 · 路灯和斑马线']
bm=bmesh.new();bm.from_mesh(legacy.data);world=legacy.matrix_world
cut=[];slopes=0;stripe=0
for p in bm.faces:
    if len(p.verts)!=4:continue
    mat=legacy.data.materials[p.material_index].name
    if mat not in ('stone','lip'):continue
    z=(world@p.verts[0].co).z
    if not (abs(z-.103)<.0001 or abs(z-.105)<.0001 or abs(z-.169)<.0001):continue
    if not all(abs((world@q.co).z-z)<.0001 for q in p.verts):continue
    corners=[world@v.co for v in p.verts];pt=world@p.calc_center_median()
    def drop():
        vs={v for v in p.verts}
        for v in p.verts:
            vs.update(e.other_vert(v) for e in v.link_edges)
        if len(vs)==8:cut.extend(vs)
    if mat=='stone':
        if abs(p.calc_area()-1.90)<.003:
            drop();stripe+=1
        continue
    for e,locs in crosses.items():
        u,v=local(e,pt.x,pt.y)
        if abs(u-e.w*.5)>.014 or abs(abs(v)-e.wd)>.32:continue
        uv=[local(e,a.x,a.y) for a in corners]
        a,b=min(q[0] for q in uv),max(q[0] for q in uv)
        dlow,dhigh=min(q[1] for q in uv),max(q[1] for q in uv)
        if abs(a-5.6)>.01:continue
        drop()
        pos=a;slopes+=1
        for x in sorted(locs):
            half=2.05
            if x+half+.91<a or x-half-.91>b:continue
            if pos<x-half-.91:taper(e,pos,x-half-.91,dhigh,dhigh-dlow,.169,.169,'lip')
            if max(pos,x-half-.91)<min(x-half,b):taper(e,max(pos,x-half-.91),min(x-half,b),dhigh,dhigh-dlow,.169,e.h+.002,'lip')
            if max(pos,x+half)<min(b,x+half+.91):taper(e,max(pos,x+half),min(b,x+half+.91),dhigh,dhigh-dlow,e.h+.002,.169,'lip')
            pos=min(x+half+.91,b)
        if pos<b:taper(e,pos,b,dhigh,dhigh-dlow,.169,.169,'lip')
        break
bmesh.ops.delete(bm,geom=cut,context='VERTS')
bm.to_mesh(legacy.data);bm.free();legacy.data.update()
g.finish('构造 · 路缘石切口和斜收边',curbs)
print('Replaced former markings',stripe,'split kerb strips',slopes,flush=True)
def stud(e,u,d,h):
    # Truncated tactile bumps.
    n=7
    vs=[e.p(u+r*cos(k*tau/n),d+r*sin(k*tau/n),z) for r,z in ((.015,h),(.0115,h+.0053)) for k in range(n)]
    g.add(vs,[tuple(reversed(range(n,n*2)))]+[(k,k+n,n+(k+1)%n,(k+1)%n) for k in range(n)],rib)
def tactile_end(e,x,d,h,count=5):
    for j in range(count):
        u=x+(j-count/2+.5)*.3
        pad(e,u-.147,u+.147,d-.142,d+.142,h-.008,h,och)
        for xv in (-2,-1,0,1,2):
            for dv in (-2,-1,0,1,2):stud(e,u+xv*.055,d+dv*.055,h)
def tactile(e,a,b,side):
    if b<=a:return
    x=a
    while x<b-.08:
        q=min(x+.3,b)
        pad(e,x+.002,q-.002,side-.148,side+.148,e.h-.023,e.h-.014,och)
        for j in (-1,0,1):
            d=side+j*.086
            pad(e,x+.02,q-.02,d-.014,d+.014,e.h-.0145,e.h-.009,rib)
        x=q
def stripe_row(e,u):
    # Slightly worn school-street white. Paint breaks short of the gutter.
    count=floor((e.wd*2-.36)/.68)
    for j in range(count):
        d=(j-count*.5+.5)*.68
        pad(e,u-1.77+U(-.03,.02),u+1.77-U(0,.04),d-.175,d+.175,e.h-.011,e.h+.004,line)
    for s in (-1,1):
        # A right-hand lane approaches in the positive station direction.
        up=u-3.46*s
        d=s*(e.wd*.5+.08)
        pad(e,up-.124,up+.124,d-e.wd*.419,d+e.wd*.419,e.h-.014,e.h+.004,line)
        ex=e.wd
        d1,d2=sorted((ex*s,(ex+1.13)*s))
        raised(e,u-2.06,u+2.06,d1,d2,(e.h+.0006 if s>0 else e.h-.017),(e.h-.017 if s>0 else e.h+.0006),off)
        tactile_end(e,u,s*(ex+.568),e.h+.002)
        for j in (-1,1):
            q=u+j*1.725
            rectangle(e,q-.065,q+.065,d1+.04,d2-.04,e.h+.0015,edge)
        for j in range(3):
            a=up-s*(1.2+j*.85)
            if 1.1<a<e.w-1:rectangle(e,a-.045,a+.045,d-.06,d+.06,e.h+.005,'地面 · 磨亮铁边')
for e,locs in crosses.items():
    for u in sorted(locs):
        stripe_row(e,u)
        if e.name in (road(927102033),road(927080721),road(927080720)):
            for s in (-1,1):
                d=(e.wd+1.56)*s
                tactile_end(e,u,d,e.h-.011,2)
                for j in (-1,0,1):
                    pad(e,u+j*.083-.012,u+j*.083+.012,min(d,(e.wd+.739)*s)+.04,max(d,(e.wd+.739)*s)-.063,e.h-.017,e.h-.005,rib)
    o=g.finish('过街节点 · '+e.name+' · '+str(e.seg+1),curbs)
    o['nodes']=len(locs)
for e,a,b in [(seg(927102033),13.0,189.),(seg(927080721,1),4.5,68.),(seg(927080720,2),5.,52.)]:
    for s in [-1,1]:
        start=a
        for u in sorted(crosses[e]):
            if a<u<b:
                tactile(e,start,u-.3,s*(e.wd+1.56))
                start=u+.3
        tactile(e,start,b,s*(e.wd+1.56))
        for u in (a-.3,b+.3):tactile_end(e,u,s*(e.wd+1.56),e.h-.011,2)
    g.finish('步道 · 导向盲砖与提示点 '+e.name,curbs)
print('V07 crossings',sum(map(len,crosses.values())),flush=True)
# Low-contrast edge guides and shared bicycle marks at selected, long sight lines.
def cycle(e,u,s):
    d=s*(e.wd-1.006)
    def coord(x,y,z):
        return e.p(u+y*s*1.15,d+x*s,e.h+z)
    def bar(x,y,p,q,r=.061,z=.0096,m=line):
        l=hypot(p-x,q-y);a=(q-y)*r/l*.5;b=(x-p)*r/l*.5
        vs=[coord(h,k,z) for h,k in ((x+a,y+b),(p+a,q+b),(p-a,q-b),(x-a,y-b))]
        g.add(vs,[(0,1,2,3)],m)
    for x in (-.413,.413):
        n=28
        vs=[coord(x+r*cos(j*tau/n),r*sin(j*tau/n)-.18,.0092) for r in (.255,.198) for j in range(n)]
        g.add(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],line)
    for j,(x,y,xx,yy) in enumerate([(-.413,-.18,-.03,-.18),(-.413,-.18,-.185,.193),(-.224,.286,-.03,-.18),(-.185,.193,.30,.193),(.30,.193,-.03,-.18),(.413,-.18,.218,.378),(.206,.368,.425,.368),(-.318,.293,-.106,.293)]):
        bar(x,y,xx,yy,z=.0097+j*.00019)
    for k in (.791,1.155):
        for sign in (-1,1):
            bar(.486*sign,k-.091,0,k+.12,.099,.0095 if sign>0 else .0097)
    bar(-.762,-.492,-.762,.504,.059,.0104,fade)
    bar(.762,-.492,.762,.504,.059,.0104,fade)
count=0
for j,(e,marks) in enumerate([(seg(927102033),[35,85,124,165,208]),
        (seg(927080721,1),[19,61]),(seg(927080721,0),[27,69]),
        (seg(927080720,2),[14,45]),(seg(927080720,0),[26]),
        (seg(927080723),[28,70,118,177]),
        (seg(927080726),[22,92]),(seg(927080727),[26,78]),
        (seg(927080724,1),[22,51]),(seg(927084047,1),[37])]):
    for s in (-1,1):
        def clear(u,margin):
            return all(abs(v-u)>margin for v in crosses.get(e,[])) and 6.<u<e.w-6.
        for u in marks:
            x=u+(0 if s>0 else 3.48)
            if clear(x,7.25):cycle(e,x,s);count+=1
        if e.wd>=4.23 or e.name==road(927102033):
            d=s*(e.wd-1.86)
            for i in range(7,int(e.w-7),6):
                if clear(i,5.32):
                    # Faded white paint with occasional missing flecks.
                    b=U(.64,1.09);a=i+U(-.04,.04)
                    pad(e,a,a+b,d-.042,d+.042,e.h-.004,e.h+.0045,line)
                    if rng.random()<.28:rectangle(e,a+.071,a+.119,d-.041,d+.041,e.h+.0051,'地面 · 旧沥青')
    g.finish('骑行引导 · '+e.name+' · '+str(e.seg),street)
C['可通达入口']=len(links)
C['过街节点']=sum(map(len,crosses.values()))
C['自行车标识']=count
print('V07 cycle symbols',count,'network geometry',len(C.all_objects),sum(len(o.data.polygons) for o in C.all_objects if o.type=='MESH'),flush=True)
