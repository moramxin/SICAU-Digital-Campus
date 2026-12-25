"""V07  4 号楼双院、外廊及教学入口。位置沿用原主体与门厅。建筑照 v18b / v18r / zs31。"""
import bpy, random
from math import *
from mathutils import Vector as V, Matrix
from pathlib import Path
exec((Path(__file__).resolve().parent.parent/'real'/'meshkit.py').read_text(encoding='utf-8-sig'))
def center(p):return tuple((min(a)+max(a))*.5 for a in zip(*p))
def foot(i):
    o=bpy.data.objects['REF '+i]
    return [(o.matrix_world@v.co).xy for v in o.data.vertices]
def group(k,parent):
    ob=bpy.data.collections.new(k);parent.children.link(ob);return ob
mats=bpy.data.materials
rng=random.Random(212)
G=group('教学区 · 门廊与连桥构造',bpy.context.scene.collection)
G['说明']='四教浅色梁缘与细横栏参考 v18b，玻璃入口参考 zs31。机电、消防及层牌位置为设计推定。'
def mat(name,col,metal=.15,rough=.51):
    m=mats.new('廊桥 · '+name)
    if not m.node_tree:m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=b.inputs['Base Color'].default_value=tuple((int(col[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough
    return m.name
zinc=mat('热镀锌','999E9C',.59,.48)
trim=mat('氧化铝','C6CBCC',.64,.31)
rubber=mat('胶条','333735',.04,.72)
lacquer=mat('消防红','A73C30',.19,.41)
rim=mat('管线红褐','873A2B',.32,.44)
ink=mat('孔雀蓝','185667',.15,.46)
pale=mat('消光白','E0E3DC',.09,.60)
bronze=mat('推板铜','A8926A',.57,.34)
cool=mat('门贴','508080',.15,.42)
g=Geo()
def label(word,e,u,d,h,w,b,mat=pale):
    # Queue typesetting; convert every linked duplicate of a label to the same mesh after a single dependency graph update.
    key=(word,w,b,mat)
    if key not in letters:
        fname='arialbd.ttf' if all(ord(c)<128 for c in word) else 'simhei.ttf'
        if fname not in fonts:fonts[fname]=bpy.data.fonts.load(font_path(fname))
        t=bpy.data.curves.new('临时 · '+word,'FONT')
        t.font=fonts[fname];t.align_x=t.align_y='CENTER';t.body=word;t.extrude=.006
        t.resolution_u=4
        a=obj('层牌字模',t,C)
        letters[key]=[a,[]]
    letters[key][1].append((C,e.p(u,d,h),atan2(e.s,e.c)))
letters={}
def fire(e,u,d,l):
    # Glazed fire cabinet, hose reel and brass landing valve.
    h=l+1.15
    def box(x,w,z,k,front,t,m):g.strip(e,u+x-w*.5,u+x+w*.5,h+z-k*.5,h+z+k*.5,d+front,m,t)
    box(0,.53,0,.83,.209,.26,lacquer)
    box(0,.479,0,.766,.214,.016,rubber)
    box(0,.442,0,.73,.216,.012,ink)
    for z in [-.342,.342]:box(0,.458,z,.022,.251,.042,trim)
    for v in (-1,1):box(v*.215,.025,0,.71,.251,.042,trim)
    for v in [-.24,.22]:box(-.23,.041,v,.087,.256,.03,zinc)
    box(.221,.028,.04,.131,.268,.039,rubber)
    for r in [.136,.115,.095,.075]:
        for j in range(18):
            def ring(i):return e.p(u+cos(i*pi/9)*r,d+.226,h+.102+sin(i*pi/9)*r)
            g.pipe(ring(j),ring(j+1),.011,rim if r>.125 else lacquer,n=5)
    g.pipe(e.p(u,d+.212,h+.102),e.p(u,d+.246,h+.102),.036,bronze)
    box(0,.411,-.18,.124,.244,.025,lacquer)
    label('消火栓',e,u,d+.25,h-.18,.29,.078)
def level(e,u,d,h,f):
    g.strip(e,u-.222,u+.222,h-.24,h+.24,d+.055,zinc,.075)
    g.strip(e,u-.211,u+.211,h-.23,h+.23,d+.067,ink,.02)
    g.strip(e,u-.211,u+.211,h-.217,h-.196,d+.068,bronze,.011)
    label(str(f)+'F',e,u,d+.074,h+.018,.314,.203)
def tray(x,ya,yb,z,f):
    # The inner spine is attached to the slab. The light fittings occupy the central 1.48 m.
    left=x-.98;right=x+1.03
    g.slab(left-.128,ya,left+.128,yb,z-.196,z-.096,zinc)
    for xx in (left-.127,left+.127):g.slab(xx-.016,ya,xx+.016,yb,z-.19,z-.173,trim)
    for k in (-1,1):g.slab(left+k*.086-.012,ya,left+k*.086+.012,yb,z-.201,z-.196,'暗铝')
    for off,r,m in [(-.127,.059,rim),(.031,.035,zinc),(.144,.023,trim)]:
        g.pipe((right+off,ya,z-.151),(right+off,yb,z-.151),r,m,n=10)
    for j in range(ceil((yb-ya)/2.34)):
        y=ya+.61+j*2.34
        if y>yb-.08:continue
        for xx,w in [(left,.169),(right,.219)]:
            g.slab(xx-w-.017,y-.035,xx+w+.017,y+.035,z-.242,z-.218,zinc)
            for a in (-w,w):
                g.pipe((xx+a,y,z-.26),(xx+a,y,z+.005),.009,'steel',n=6)
                g.slab(xx+a-.036,y-.047,xx+a+.036,y+.047,z-.018,z+.006,trim)
        if j%2==0:
            g.slab(left-.143,y-.113,left+.143,y-.052,z-.203,z-.083,trim)
            g.pipe((right-.127,y-.145,z-.151),(right-.127,y-.069,z-.151),.068,lacquer,n=10)
        if j%3==1:
            g.slab(left-.098,y-.161,left+.098,y-.072,z-.252,z-.192,'冷灰涂料')
            g.pipe((left+.133,y-.12,z-.12),(x,y-.12,z-.047),.015,zinc)
            g.slab(x-.083,y-.194,x+.083,y-.049,z-.077,z+.004,trim)
    # Recessed concrete panel seams and circular access downlight bezels.
    for k in range(1,int((yb-ya)/1.64)+1):
        y=ya+k*1.64
        if y>=yb-.01:continue
        g.slab(x-1.68,y-.008,x+1.68,y+.008,z-.006,z+.018,'深灰胶缝')
    for y in (ya+1.24,yb-1.91):
        g.pipe((x+.46,y,z-.046),(x+.46,y,z),.093,pale,n=12)
        g.pipe((x+.46,y,z-.058),(x+.46,y,z-.045),.072,'冷灰涂料',n=12)
        g.pipe((x+.46,y,z-.085),(x+.46,y,z-.055),.044,pale,n=10)
def plaque(e,mid,xsign,p,t):
    # Hung wayfinding panel, front is slightly proud of the beam soffit.
    b=1.25
    for dx in (-.93,.93):
        g.pipe(e.p(mid+dx,-.094,3.96),e.p(mid+dx,-.094,4.35),.016,trim)
        g.strip(e,mid+dx-.077,mid+dx+.077,4.31,4.35,-.023,trim,.139)
    g.strip(e,mid-b-.021,mid+b+.021,3.652,4.049,-.027,'暗铝',.121)
    g.strip(e,mid-b,mid+b,3.673,4.029,-.014,ink,.024)
    g.strip(e,mid-.012,mid+.012,3.719,3.988,.002,pale,.011)
    for j,w in ((-1,p),(1,t)):
        u=mid+j*.97
        g.panel(e,[(u-j*.07,3.772),(u+j*.054,3.854),(u-j*.07,3.935)],-.005,pale)
        g.strip(e,u-.159 if j==1 else u,u if j==1 else u+.159,3.837,3.867,-.004,pale,.03)
        label(w,e,mid+j*.517,-.005,3.85,.519,.194)
for bridge,x,y1,y2,front,back in [
    ('BC · 西',-105,184,212,184.59,211.53),
    ('BC · 东',-35,192.6,212,192.93,211.44),
    ('AB · 西',-105,234,259,234.89,258.55),
    ('AB · 东',-35,241,258,241.39,257.62)]:
    C=group('四教 · '+bridge+'连桥',G)
    south,north=bridge[1],bridge[0]
    cen=(y1+y2)*.5
    for j in range(5):
        top=4.96+j*4;low=top-.62
        tray(x,front,back,low,j)
        for face in (-1,1):
            e=Edge((x+face*2.1,front if face>0 else back),(x+face*2.1,back if face>0 else front))
            # Smooth cladding with two rows of horizontal stone panels, and a solid low kick below the guardrail.
            g.strip(e,0,e.w,top-.62,top+.219,.043,'深灰胶缝',.065)
            g.strip(e,0,e.w,top-.59,top+.209,.035,'chalk',.191)
            slots=round(e.w/1.69)
            for i in range(slots):
                u=i*e.w/slots;v=(i+1)*e.w/slots
                g.strip(e,u+.006,v-.006,top-.613,top-.211,.053,'chalk',.035)
                g.strip(e,u+.006,v-.006,top-.199,top+.202,.053,'edge',.035)
            g.strip(e,0,e.w,top+.206,top+.239,.071,trim,.252)
            g.strip(e,0,e.w,top-.64,top-.614,.072,'旧铝',.165)
            for u in (.42,e.w-.39):
                g.strip(e,u-.045,u+.045,top-.61,top+.207,.056,rubber,.029)
                for off in (-.046,.046):
                    g.strip(e,u+off-.007,u+off+.007,top-.61,top+.202,.061,zinc,.013)
            for h in [.269,.405,.54,.68,.843,1.017]:
                g.strip(e,0,e.w,top+h-.021,top+h+.021,.054,trim if h>.8 else '旧铝',.151)
            for i in range(ceil(e.w/1.55)+1):
                u=i*e.w/ceil(e.w/1.55)
                g.strip(e,u-.024,u+.024,top+.22,top+1.035,.075,pale,.102)
                g.strip(e,u-.066,u+.066,top+.237,top+.267,.081,zinc,.146)
            u=abs(cen-(front if face==1 else back))
            g.strip(e,u-.291,u+.291,top-.643,top+(.187 if j==4 else 3.386),.144,'chalk',.277)
            g.strip(e,u-.305,u+.305,top+.158,top+.216,.16,'冷灰涂料',.225)
            if j<4:level(e,u,.145,top+1.71,j+2)
            if j==0:
                g.strip(e,u-.289,u+.289,.017,4.382,.045,'chalk',.25)
                g.strip(e,u-.302,u+.302,.022,.43,.072,'base',.274)
                g.strip(e,u-.316,u+.316,.421,.465,.078,'旧铝',.292)
                level(e,u,.06,1.96,1)
                if face==1:fire(e,u,.066,.025)
                else:
                    for v in (u-.132,u-.076):
                        g.pipe(e.p(v,.061,.416),e.p(v,.061,1.564),.017,zinc)
                    g.strip(e,u-.204,u+.157,1.076,1.512,.122,'冷灰涂料',.104)
                    g.strip(e,u-.175,u+.124,1.111,1.48,.136,trim,.024)
                    g.strip(e,u+.064,u+.085,1.221,1.31,.157,rubber,.025)
                    for zz in [1.364,1.389,1.414]:g.strip(e,u-.136,u+.071,zz,zz+.008,.143,'暗铝',.021)
                plaque(e,abs((y1+cen)/2-(front if face==1 else back)),face, (south if face>0 else north)+' 区',(north if face>0 else south)+' 区')
        if j<4:
            for end in (front,back):
                # Double-leaf fire doors at the landings, with above-door transom panels.
                e=Edge((x-1.37,end),(x+1.37,end)) if end==back else Edge((x+1.37,end),(x-1.37,end))
                g.strip(e,0,2.74,top,top+3.34,.359,'暗铝',.509)
                for k in (0,1):
                    u=.14+k*1.235
                    g.strip(e,u,u+1.185,top+.021,top+2.63,.388,'B04 · g1',.034)
                    g.strip(e,u,u+1.185,top+2.705,top+3.201,.388,'B04 · g2',.034)
                    g.strip(e,u,u+1.185,top+1.15,top+1.207,.408,pale,.043)
                    u+=1.016 if k==0 else .191
                    g.pipe(e.p(u,.469,top+.79),e.p(u,.469,top+1.46),.017,trim)
                    for z in [.84,1.42]:g.pipe(e.p(u,.396,top+z),e.p(u,.469,top+z),.013,trim)
        g.finish('四教 '+bridge+f' · {j+1:02d}层桥身与附属',C)
# Teaching entrances. Brush gaskets, hinge leaves and stops, warm metal push plates, hydraulic closers, rain mats and frame kick plates.
def doors(tag,e,u,w,num,h,dh,d):
    C=group(tag+' · 入口细节',G)
    for j in range(num):
        x=u-.5*w+j*w/num;y=x+w/num
        for xx in (x+.046,y-.046):g.strip(e,xx-.01,xx+.01,h+.16,h+dh,d+.077,rubber,.043)
        a=x if j%2==0 else y;sgn=1 if j%2==0 else -1
        for z in [.372,dh-.249]:
            g.pipe(e.p(a,d+.096,h+z-.055),e.p(a,d+.096,h+z+.055),.024,trim)
            b=a+sgn*.05;g.strip(e,b-.053,b+.053,h+z-.054,h+z+.054,d+.106,zinc,.032)
        b=a+sgn*.254
        g.strip(e,b-.167,b+.167,h+dh-.146,h+dh-.062,d+.149,'旧铝',.131)
        g.pipe(e.p(b,d+.154,h+dh-.08),e.p(b+sgn*.27,d+.267,h+dh+.025),.018,'暗铝')
        g.pipe(e.p(b+sgn*.27,d+.267,h+dh+.025),e.p(b+sgn*.54,d+.098,h+dh+.051),.018,zinc)
        g.strip(e,x+.063,y-.063,h+.036,h+.136,d+.085,trim,.036)
        g.strip(e,x+.049,y-.049,h+1.165,h+1.26,d+.081,cool if '图书' not in tag else '门贴色带',.033)
        for xx in [x+.116,y-.119]:g.strip(e,xx-.026,xx+.026,h+1.186,h+1.241,d+.085,pale,.016)
        k=y-.174 if j%2==0 else x+.174
        g.strip(e,k-.042,k+.042,h+.93,h+1.112,d+.089,bronze,.05)
        g.strip(e,x+.062,y-.062,h+dh-.031,h+dh+.014,d+.098,'steel',.067)
    g.strip(e,u-w*.5-.116,u+w*.5+.116,h+.061,h+.092,d+.25,trim,.34)
    if tag.startswith('四教'):
        g.strip(e,u-w*.5-.3,u+w*.5+.3,h+3.481,h+3.519,d+.156,trim,.137)
        for x in (.94,2.5,4.1,5.76):
            g.strip(e,u+x-3.65,u+x-2.99,h+3.481,h+3.513,d+1.012,'暖色导光',.213)
            g.strip(e,u+x-3.697,u+x-2.944,h+3.513,h+3.573,d+1.028,zinc,.244)
    g.finish(tag+' · 门框压条及闭门器',C)
doors('一教',Edge(*foot('B01')[:2]),32,8,6,.16,3.35,.39)
for j in (9,18,27):doors('二教 '+str(j),Edge((-119,-16),(-119,17)),j,5.48,4,4.34,3.28,.25)
doors('三教',Edge((-66,-79.9),(-130.396,-80.166)),8.85,9.5,8,.16,3.30,.92)
for tag in ('B04A','B04B','B04C'):
    doors('四教 '+tag[-1],Edge(*foot(tag)[:2]),14.8,6.72,6,.16,3.38,1.32)
doors('五教',Edge((-298,-157.42),(-248,-158.19)),24,9.72,8,.16,3.4,1.14)
doors('六教',Edge((-240.77,-281.42),(-297.6,-281.2)),26,9.72,8,.16,3.4,1.14)
o=bpy.data.objects['B07 | 西康楼 · 弧形高层']
v=[(o.matrix_world@x.co).xy for x in o.data.vertices]
doors('七教北',Edge(v[3],v[9]),5.5,9,6,.16,3.4,1.35)
e=Edge(v[22],v[27]);doors('七教南',e,e.w/2,e.w-.3,6,.16,3.25,1.35)
for n in [35,44,53]:doors('图书馆 '+str(n),Edge(*foot('LIB')[1:3]),n,6,4,.78,3.09,1.06)
# Courtyard returns in the photo set. Silver tubular conduit under the windowsills and inspection boxes.
C=group('四教 · 外廊线管与接线盒',G)
for tag in ['B04A','B04B','B04C']:
    p=foot(tag)
    for e in [Edge(a,b) for a,b in zip(p,p[1:]+p[:1])]:
        if e.c>-.98 or not (12<e.w<48):continue
        for v in [.157,.227]:
            g.pipe(e.p(.22,.207,v),e.p(e.w-.22,.207,v),.022,zinc)
        for k in range(1,ceil(e.w/1.63)):
            u=1.63*k
            if u>e.w-.19:continue
            g.strip(e,u-.028,u+.028,.109,.283,.238,'旧铝',.29)
        for u in (1.04,e.w-1.12):
            g.strip(e,u-.151,u+.151,.147,.357,.26,'冷灰涂料',.29)
            g.strip(e,u-.116,u+.116,.168,.331,.271,'旧铝',.023)
            for i in range(3):
                g.strip(e,u-.08,u+.082,.25+i*.022,.258+i*.022,.28,'暗铝',.013)
        for k in range(5):
            h=4.96+4*k
            if e.w>38:
                g.strip(e,0,e.w,h-.101,h-.034,1.726,'flank',.112)
                g.pipe(e.p(.02,1.08,h-.169),e.p(e.w-.02,1.08,h-.169),.031,trim)
                for i in range(1,int(e.w/2.24)):
                    g.strip(e,2.24*i-.011,2.24*i+.011,h-.208,h-.08,1.128,zinc,.086)
                g.strip(e,0,e.w,h+.194,h+.218,1.73,'旧铝',.12)
            elif e.w>14:
                g.strip(e,.16,e.w-.16,h-.338,h-.296,.23,'joint',.331)
                g.strip(e,.16,e.w-.16,h-.32,h-.286,.269,trim,.122)
    g.finish(tag+' · 管网与沿口压条',C)
# Type once, instance zinc and enamel plates per storey.
bpy.context.view_layer.update()
for (word,w,h,ma),(a,copies) in letters.items():
    cv=a.data
    me=bpy.data.meshes.new_from_object(a);me.name='桥身字 · '+word
    bpy.data.objects.remove(a,do_unlink=True);bpy.data.curves.remove(cv)
    coords=[tuple(v.co) for v in me.vertices]
    assert coords,word
    lo=[min(k) for k in zip(*coords)];hi=[max(k) for k in zip(*coords)]
    for vert in me.vertices:vert.co=tuple((vert.co[j]-(lo[j]+hi[j])/2)/(hi[j]-lo[j])*z for j,z in enumerate((w,h,.008)))
    me.materials.append(mats[ma])
    for c,p,az in copies:
        ob=obj('桥身 · '+word,me,c,p);ob.rotation_euler=(Matrix.Rotation(az,3,'Z')@Matrix.Rotation(pi/2,3,'X')).to_euler()
for m in fonts.values():
    if not m.users:bpy.data.fonts.remove(m)
print('CORRIDOR',len(G.all_objects),sum(len(o.data.polygons) for o in G.all_objects if o.type=='MESH'),flush=True)
