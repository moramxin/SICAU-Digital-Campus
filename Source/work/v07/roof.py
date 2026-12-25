"""V07 rooftop utilities. Project every pad against the evaluated building, then search a free route between service points."""
from pathlib import Path
import bpy,sys,random,runpy,numpy as np,heapq,json,os
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
D=Path(__file__).resolve().parent
exec((D.parent/'real'/'meshkit.py').read_text(encoding='utf8'))
def center(pts):return tuple((min(v)+max(v))/2 for v in zip(*pts))
proto={}
for file in ('radio','water'):
    proto.update(runpy.run_path(str(D/(file+'.py')))['prototypes'])
s=bpy.context.scene;mats=bpy.data.materials;C=bpy.data.collections.new('V07 · 屋顶配电、给水和通信');s.collection.children.link(C)
R=random.Random(901)
def enamel(name,h,metal=.24,r=.49):
    m=mats.new(name);b=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=b.inputs[0].default_value=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=metal
for k,h in [('配电·浅青','8CABA8'),('配电·亚麻','CEC9B8'),('机房·玄灰','454C4E'),('配电·柜体','CDD6D2'),('配电·阴缝','253743'),('屋顶·警示','F5BD49'),('屋顶·管架','64757D'),('屋顶·锌铝','A5AFAB'),('屋顶·绝缘','303A3C'),('屋顶·给水','3C8388'),('屋顶·回水','AA5A41'),('屋顶·灯绿','5DAD75')]:enamel(k,h)
def power():
    coll=bpy.data.collections.new('屋顶原型 · 检修配电与逆变电源')
    g=Geo();box=g.slab;pipe=g.pipe
    dark='配电·阴缝';trim='机房·玄灰';steel='屋顶·锌铝';al='配电·柜体'
    box(-1.45,-.75,1.45,.75,0,.13,'base')
    for a,b in [(-1.37,-.60),(-.565,.205),(.24,1.35)]:
        x=(a+b)*.5;h=1.91 if b<1 else 1.61
        box(a,-.52,b,.52,.13,.26,trim)
        box(a,-.51,b,.51,.26,h,al)
        box(a-.03,-.56,b+.029,.56,h,h+.066,trim)
        box(a-.06,-.61,b+.06,.61,h+.065,h+.115,steel)
        box(a+.026,-.523,b-.026,-.506,.28,h-.016,dark)
        box(a+.035,-.545,b-.036,-.518,.30,h-.026,'配电·浅青' if a<0 else '配电·亚麻')
        for z in [.36,h-.44]:
            for j in range(8):
                box(a+.088,-.567,b-.088,-.542,z+.031*j,z+.031*j+.013,trim)
        box(b-.129,-.605,b-.096,-.535,.93,1.10,dark)
        if a<0:
            box(x-.132,-.558,x+.132,-.54,1.216,1.369,dark)
            box(x-.102,-.562,x+.102,-.557,1.25,1.34,'屋顶·给水')
            for j in range(4):pipe((x-.09+.061*j,-.54,1.155),(x-.09+.061*j,-.569,1.155),.014,['屋顶·灯绿','屋顶·回水','配电·阴缝','屋顶·警示'][j],n=8)
        g.add([(x-.109,-.549,.76),(x+.109,-.549,.76),(x,-.549,.946)],[(0,1,2)],'屋顶·警示')
        g.add([(x+.031,-.55,.921),(x-.041,-.55,.825),(x+.003,-.55,.825),(x-.02,-.55,.767),(x+.052,-.55,.847),(x+.008,-.55,.847)],[tuple(range(6))],dark)
        for j in range(3):
            xx=x-.153+.16*j;g.pipe((xx,.449,.738),(xx,.618,.738),.032,dark)
            g.pipe((xx,.618,.738),(xx,.618,.140),.032,dark)
            g.pipe((xx,.618,.363),(xx,.618,.410),.038,steel)
    ob=g.finish('配电 · 防雨柜组与电缆终端',coll,origin=(0,0,0));bev=ob.modifiers.new('折边','BEVEL');bev.width=.009;bev.segments=2;bev.limit_method='ANGLE'
    return coll
proto['panel']=power()
size={'panel':(3.,1.62),'tank':(5.85,3.85),'round':(3.9,2.84),'plant':(4.88,3.58),'dish':(2.59,2.59),'mast':(3.37,3.37),'tower':(4.37,4.37)}
labels={'tank':'拼装水箱','round':'环纹双罐','plant':'增压泵房','panel':'电气设备','tower':'通信塔','dish':'接收天线','mast':'线缆桅杆'}
sc=bpy.context.scene;sc.frame_set(443);bpy.context.view_layer.update()
records={};counts=Counter();STEP=.425
def scan(group,terrace=0):
    ref=bpy.data.objects.get('REF '+group.name)
    if not ref:return None
    coords=[(ref.matrix_world@v.co).xy for v in ref.data.vertices]
    vec=max([b-a for a,b in zip(coords,coords[1:]+coords[:1])],key=lambda d:d.length)
    ang=atan2(vec.y,vec.x)
    ang=(ang+pi*.5)%pi-pi*.5
    if group.name in ('B02','B03','B01','B04A','B04B','B04C','B06','B05','B07','HALL'):ang=0.
    cs,sn=cos(ang),sin(ang)
    ox,oy=group.location.xy
    def local(pt):
        dx=pt[0]-ox;dy=pt[1]-oy
        return dx*cs+dy*sn,dy*cs-dx*sn
    u,v=zip(*[local(p) for p in coords]);x0,y0=min(u)-3,min(v)-3
    cols=int((max(u)-x0+3)/STEP+1);rows=int((max(v)-y0+3)/STEP+1)
    points=[];polys=[]
    for ob in group.children_recursive:
        if ob.type!='MESH' or ob.hide_render:continue
        mw=ob.matrix_world
        if max((mw@V(p)).z for p in ob.bound_box)<(terrace-.2 if terrace else group['height_m']*.72):continue
        # Facade details never form the bearing surface.
        if len(ob.data.vertices)>22000 and '屋面' not in ob.name:continue
        k=len(points)
        for vert in ob.data.vertices:
            p=mw@vert.co;points.append((*local(p),p.z))
        polys.extend(tuple(k+j for j in f.vertices) for f in ob.data.polygons)
    if not polys:return None
    bvh=BVHTree.FromPolygons(points,polys)
    arr=np.zeros((rows,cols),np.float32)
    for j in range(rows):
        for i in range(cols):
            p,n,ii,ds=bvh.ray_cast((x0+STEP*i,y0+STEP*j,98),(0,0,-1),96)
            if p and abs(n.z)>.998:arr[j,i]=round(p.z,2)
    h,c=np.unique(arr[arr>group['height_m']*.73],return_counts=True)
    if not len(h):return None
    z=terrace or float(h[np.argmax(c*np.power(h,2.2))])
    mask=np.abs(arr-z)<.016
    def xyz(x,y,d=0):return (ox+x*cs-y*sn,oy+x*sn+y*cs,z+d)
    def cell(i,j,d=0):return xyz(x0+i*STEP,y0+j*STEP,d)
    return ang,mask,z,cell
def valid(a,u,v):
    # Whole rectangle, including the working clearance, must be on one roof plane.
    k=np.pad(a.astype(np.int32),((v+1,v),(u+1,u))).cumsum(0).cumsum(1)
    w,h=2*u+1,2*v+1
    q=k[h:,w:]-k[:-h,w:]-k[h:,:-w]+k[:-h,:-w]
    return q==w*h
def route(mask,start,end):
    f=[(0,0,*start)];dist={start:0};prev={}
    while f:
        _,g,x,y=heapq.heappop(f)
        if g>dist[x,y]:continue
        if (x,y)==end:
            path=[end]
            while path[-1]!=start:path.append(prev[path[-1]])
            return path[::-1]
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            i,j=x+dx,y+dy
            if not (0<=i<mask.shape[1] and 0<=j<mask.shape[0] and mask[j,i]):continue
            curved=(x,y) in prev and prev[x,y]!=(x-dx,y-dy)
            new=g+1+3.1*curved
            if new>=dist.get((i,j),1e10):continue
            dist[i,j]=new;prev[i,j]=(x,y)
            heapq.heappush(f,(new+abs(end[0]-i)+abs(end[1]-j),new,i,j))
    return []
def line(g,cell,path,water):
    if len(path)<2:return
    turns=[0]+[j for j in range(1,len(path)-1) if path[j-1][0]+path[j+1][0]!=2*path[j][0] or path[j-1][1]+path[j+1][1]!=2*path[j][1]]+[len(path)-1]
    def corner(j):
        x,y=path[j];a=path[max(0,j-1)];b=path[min(j+1,len(path)-1)]
        dx,dy=b[0]-a[0],b[1]-a[1]
        return int(copysign(1,dx)) if dx else 0,int(copysign(1,dy)) if dy else 0
    def off(j,d,h):
        x,y=path[j];dx,dy=corner(j);return cell(x-dy*d/STEP,y+dx*d/STEP,h)
    for j,k in zip(turns,turns[1:]):
        p=cell(*path[j]);q=cell(*path[k]);e=Edge(p[:2],q[:2]);z=p[2]
        g.strip(e,0,e.w,z+.158,z+.238,.118,'屋顶·管架',.232)
        g.strip(e,-.01,e.w+.01,z+.238,z+.258,.129,'屋顶·锌铝',.258)
        for l in range(j,k,4):
            a=(l-j)*STEP
            g.strip(e,a-.072,a+.072,z-.012,z+.165,.398 if water else .176,'机房·玄灰',.566 if water else .352)
            g.strip(e,a-.084,a+.084,z+.14,z+.165,.399 if water else .18,'屋顶·锌铝',.58 if water else .36)
            if water:g.strip(e,a-.04,a+.04,z+.16,z+.189,.4,'屋顶·管架',.281)
        for offset,m in ([(-.225,'屋顶·给水'),(-.354,'屋顶·锌铝')] if water else [(-.065,'屋顶·绝缘')]):
            h=.244 if water else .28
            r=.055 if water else .022
            g.pipe(off(j,offset,h),off(k,offset,h),r,m,n=9)
            if water:
                for l in range(j+1,k,5):g.pipe(off(l,offset,h),tuple(V(off(l,offset,h))+(V(q)-V(p)).normalized()*.062),.066,'屋顶·管架',n=9)
    for k in turns[1:-1]:
        p=cell(*path[k]);e=Edge(p[:2],(p[0]+1,p[1]));g.strip(e,-.16,.16,p[2]+.141,p[2]+.291,.16,'屋顶·锌铝',.32)
def prefs(key,n):
    r=['panel']
    if key in ('B07','B05','SCI','W1459084543'):r+=['tower']
    elif key in ('B02','B04A','B06','LIB','VET','W927523098','W932406948','W932406952','WHEAT','B01'):r+=['mast']
    if key in ('B01','B02','B03','B04B','B05','B07','SCI','LIB','WHEAT','W932406946','W927523097','W1085323025','FOOD','RICE','B06'):r+=['dish']
    if n>=9 or key in ('B03','B05','B06','FOOD','SCI','WHEAT','B04A','B01','LIB'):
        r+=['tank','plant']
    elif n>=5:r+=['round','plant'] if key.endswith(('0','2','4','C')) else ['round']
    elif key in ('VET','HALL','RICE') or key[-1] in '02468':r+=['round']
    return r
roots=sorted((o for o in s.objects if 'height_m' in o and o.get('id')==o.name),key=lambda o:o.name)
terraces={'B07':12.16,'B05':24.16,'B06':24.96,'B01':16.71,'B03':16.66,'B02':14.86,'LIB':17.33}
for root,terrace in [(o,0) for o in roots]+[(bpy.data.objects[k],v) for k,v in terraces.items()]:
    key=root.name
    if key=='STAND':continue
    scanresult=scan(root,terrace)
    if not scanresult:print('NO MESH',key);continue
    ang,mask,z,cell=scanresult
    free=mask.copy();record=[];g=Geo()
    iy,ix=np.where(mask);cx,cy=ix.mean(),iy.mean()
    hub=None;paths=[];bins=[]
    main=prefs(key,root['floors'])
    if terrace:
        main=['round','plant','panel'] if key in ('B07','B06','B03') else ['plant','panel']
    main=sorted(main,key=lambda k:-size[k][0]*size[k][1])
    for item in main:
        w,h=size[item];best=None
        for quarter in (0,1):
            u,v=(w,h) if quarter==0 else (h,w)
            dx,dy=ceil((u/2+.485)/STEP),ceil((v/2+.485)/STEP)
            y,x=np.where(valid(free,dx,dy))
            if not len(x):continue
            tx,ty=hub if hub else (cx,cy)
            d=np.hypot(x-tx,y-ty)
            cost=np.abs(d-(16.3 if hub else 11.7))+.085*abs(y-ty)+quarter*1.8
            if hub:cost+=np.abs(y-ty)*.129
            # offset the equipment in different bays without using different seeds on each run
            cost+=np.random.default_rng(R.randrange(10**8)).uniform(0,1.75,len(x))
            j=cost.argmin()
            curr=(float(cost[j]),int(x[j]),int(y[j]),quarter,dx,dy)
            if best is None or curr<best:best=curr
            if abs(w-h)<.01:break
        if not best:continue
        _,i,j,turn,dx,dy=best
        if hub:
            ok=valid(mask,1,1)
            for a,b,du,dv in bins[1:]:ok[b-dv:b+dv+1,a-du:a+du+1]=False
            path=route(ok,hub,(i,j))
            # If cells belong to disconnected roofs, terminate the cables locally.
            if path and len(path)<87:
                paths.append(path)
                line(g,cell,path,item in ['round','plant','tank'] and main[0] in ['round','plant','tank'])
        else:hub=(i,j)
        bins.append((i,j,dx,dy))
        free[j-dy:j+dy+1,i-dx:i+dx+1]=False
        angle=ang+turn*pi/2
        if item=='dish':angle=-1.32+R.uniform(-.52,.12)
        loc=cell(i,j)
        ob=obj(labels[item]+' · '+key,None,C,loc,root);ob.instance_type='COLLECTION';ob.instance_collection=proto[item];ob.empty_display_size=.1;ob.rotation_euler.z=angle
        ob['building_id']=key;ob['roof_elevation']=z;ob['module']=item
        record.append([item,*[round(float(t),3) for t in loc],round(angle,5)])
        counts[item]+=1
        if item in ('panel','tank','plant','round'):
            ex,ey=cos(angle),sin(angle)
            e=Edge(loc[:2],(loc[0]+ex,loc[1]+ey))
            # Repaired waterproofing and cement pads. Cope and indicate service clearance on the exposed sides.
            g.strip(e,-w*.5-.136,w*.5+.136,z-.021,z+.019,h*.5+.136,'机房·玄灰',h+.272)
            g.strip(e,-w*.5-.064,w*.5+.064,z+.017,z+.042,h*.5+.064,'base',h+.128)
            for side in (-1,1):
                for k in [-1,1]:
                    x=k*(w*.5+.095);y=side*(h*.5+.096)
                    g.strip(e,min(x,x-.3*k),max(x,x-.3*k),z+.02,z+.023,y+.021,'屋顶·警示',.042)
            ob.location.z+=.041
    records.setdefault(key,[]).extend(record)
    root['roof_modules']=len(records[key]);root['roof_links']=len(paths)+(root.get('roof_links',0) if terrace else 0)
    if g.v:g.finish('服务廊 · '+key+' · 配管、支架和配电桥架',C,root)
    print('ROOF',key,'z',round(z,3),[l[0] for l in record],len(paths),flush=True)
s['roof_set']=json.dumps(dict(counts))
C['scheme']='按可用平屋面净空生成的外观表现。模型为视觉推定。'
print('ROOF TOTAL',len(records),sum(bool(v) for v in records.values()),dict(counts),flush=True)
