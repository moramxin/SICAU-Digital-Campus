def obj(n,d,c,pos=(0,0,0),par=None):
    o=bpy.data.objects.new(n,d);c.objects.link(o)
    if par:o.parent=par;pos=V(pos)-par.location
    o.location=pos
    if d is None:o.empty_display_size=2
    return o
class Edge:
    def __init__(self,a,b):
        self.x,self.y=a;dx=b[0]-self.x;dy=b[1]-self.y;self.w=hypot(dx,dy)
        self.c=dx/self.w;self.s=dy/self.w
    def p(self,u,d,h):return (self.x+self.c*u+self.s*d,self.y+self.s*u-self.c*d,h)
    def xy(self,u,d):return self.p(u,d,0)[:2]
    def sub(self,u,v,d=0):return Edge(self.xy(u,d),self.xy(v,d))
E=Edge((0,0),(1,0))
def edges(p):
    p=list(p)
    if area(p)<0:p=p[::-1]
    return [Edge(a,b) for a,b in zip(p,p[1:]+p[:1])]
cube=[(0,1,2,3),(7,6,5,4),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)]
class Geo:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[];self.slots={};self.bays=0
    def add(self,v,f,m):
        k=len(self.v);self.v.extend(v);self.f.extend(tuple(a+k for a in t) for t in f)
        self.mi.extend([self.slots.setdefault(m,len(self.slots))]*len(f))
    def strip(self,e,x,y,l,h,d,m,th=.05,slope=0):
        if y-x<.0001 or h-l<.0001:return
        b=d+slope*l;t=d+slope*h
        self.add([e.p(x,b-th,l),e.p(y,b-th,l),e.p(y,b,l),e.p(x,b,l),e.p(x,t-th,h),e.p(y,t-th,h),e.p(y,t,h),e.p(x,t,h)],cube,m)
    def slab(self,x,y,u,v,l,h,m):self.strip(E,min(x,u),max(x,u),l,h,-min(y,v),m,abs(y-v))
    def panel(self,e,pts,d,m):
        self.add([e.p(x,d,h) for x,h in pts],[tuple(range(len(pts)))],m)
    def pipe(self,p,q,r,m,top=None,n=8):
        a,b=V(p),V(q);z=(b-a).normalized();x=z.orthogonal().normalized();y=z.cross(x)
        vs=[pt+rad*(cos(j*tau/n)*x+sin(j*tau/n)*y) for pt,rad in [(a,r),(b,top if top!=None else r)] for j in range(n)]
        fs=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))]
        self.add(vs,fs,m)
    def finish(self,name,c,par=None,origin=None):
        if not self.v:return None
        pt=origin or (tuple(par.location) if par else (*center([(x,y) for x,y,_ in self.v]),0))
        d=bpy.data.meshes.new(name)
        d.from_pydata([(x-pt[0],y-pt[1],z-pt[2]) for x,y,z in self.v],[],self.f)
        for m in self.slots:d.materials.append(mats[m])
        d.polygons.foreach_set('material_index',self.mi);d.update()
        o=obj(name,d,c,pt,par);o['bays']=self.bays
        self.__init__()
        return o
# Inscriptions are converted to editable relief meshes, so fonts are not required at viewing time.
def font_path(name):
    """Use a chosen font file, or discover the original family in the system font directory."""
    import os
    from pathlib import Path
    var = "SICAU_LATIN_FONT" if name == "arialbd.ttf" else "SICAU_CJK_FONT"
    if os.environ.get(var):
        path = Path(os.environ[var]).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"{var} does not point to a font file.")
        return str(path)
    roots = []
    if os.environ.get("SICAU_FONT_DIR"):
        roots.append(Path(os.environ["SICAU_FONT_DIR"]).expanduser())
    if os.environ.get("WINDIR"):
        roots.append(Path(os.environ["WINDIR"]) / "Fonts")
    roots.extend((Path.home() / ".local/share/fonts", Path.home() / "Library/Fonts",
                  Path("/Library/Fonts"), Path("/usr/share/fonts")))
    for root in roots:
        if (root / name).is_file():
            return str(root / name)
    raise FileNotFoundError(f"Cannot find {name}. Set {var} to a suitable font file.")

fonts={}
def lettering(word,e,u,d,h,width,height,mat,c,par=None,font='simhei.ttf',tilt=0,depth=.045):
    if font not in fonts:fonts[font]=bpy.data.fonts.load(font_path(font))
    cv=bpy.data.curves.new(word,'FONT');cv.font=fonts[font];cv.body=word
    cv.align_x='CENTER';cv.align_y='CENTER';cv.extrude=.014;cv.bevel_depth=.002;cv.bevel_resolution=1;cv.resolution_u=8
    a=obj('字稿',cv,c);bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(a);bpy.data.objects.remove(a,do_unlink=True);bpy.data.curves.remove(cv)
    coords=[tuple(v.co) for v in me.vertices]
    assert coords,word
    lo=[min(k) for k in zip(*coords)];hi=[max(k) for k in zip(*coords)]
    for v in me.vertices:
        x,y,z=[(v.co[j]-(lo[j]+hi[j])/2)/(hi[j]-lo[j])*t for j,t in enumerate((width,height,depth))]
        v.co=(x,y,z)
    me.materials.append(mats[mat]);a=obj('铭牌 · '+word,me,c,e.p(u,d,h),par)
    a.rotation_euler=(Matrix.Rotation(atan2(e.s,e.c),3,'Z')@Matrix.Rotation(pi/2-tilt,3,'X')).to_euler()
    return a
