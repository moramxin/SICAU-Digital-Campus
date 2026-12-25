"""Directional sun, local bounce at the colonnade, height-dependent air scattering and distant haze."""
import bpy,math
from mathutils import Vector
s=bpy.context.scene
C=bpy.data.collections.new('V07 · 晨雾和廊下反射光');s.collection.children.link(C)
sun=bpy.data.objects['日光'];sun.data.energy=6.55;sun.data.color=(1.,.768,.515);sun.data.angle=math.radians(1.58)
az,alt=math.radians(-36),math.radians(23.85)
sun.rotation_euler=Vector((-math.cos(az)*math.cos(alt),-math.sin(az)*math.cos(alt),-math.sin(alt))).to_track_quat('-Z','Y').to_euler()
sun.data.shadow_filter_radius=1.2
s.view_settings.exposure=.148
sky=s.world.node_tree;sky.nodes['Math.002'].inputs[0].default_value=.895
# Lower world haze concentrated below the top storeys. Avoid sharp volume boundaries within view.
me=bpy.data.meshes.new('低层湿空气  |  散射介质')
me.from_pydata([(x,y,z) for z in (-4,60) for y in (-615,1140) for x in (-735,538)],[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
me.update();ob=bpy.data.objects.new('湿空气 · 低空晨岚',me);C.objects.link(ob);ob.display_type='WIRE';ob.hide_select=True
mat=bpy.data.materials.new('清晨 · 近地散射');me.materials.append(mat)
t=mat.node_tree;t.nodes.clear()
def n(k,x,y,label=''):
 a=t.nodes.new('ShaderNode'+k);a.location=(x,y);a.label=label;return a
def put(sock,p):
 if isinstance(p,bpy.types.NodeSocket):t.links.new(p,sock)
 else:sock.default_value=p
p=n('NewGeometry',-1150,530).outputs['Position']
sep=n('SeparateXYZ',-925,565);put(sep.inputs[0],p)
height=n('MapRange',-672,549,'高度衰减 · 米');height.interpolation_type='SMOOTHERSTEP'
for i,x in enumerate((sep.outputs['Z'],1.3,48.,1.,0.)):put(height.inputs[i],x)
v=n('VectorMath',-936,200);v.operation='MULTIPLY';put(v.inputs[0],p);put(v.inputs[1],(.013,.011,.021))
noise=n('TexNoise',-679,108,'拂晓水汽');put(noise.inputs['Vector'],v.outputs[0]);noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=2.3;noise.inputs['Roughness'].default_value=.47
clumps=n('MapRange',-427,145,'每米消光');clumps.name='近地层浓度'
for i,x in enumerate((noise.outputs[0],.24,.76,.00011,.00081)):put(clumps.inputs[i],x)
mult=n('Math',-197,431);mult.operation='MULTIPLY';put(mult.inputs[0],height.outputs[0]);put(mult.inputs[1],clumps.outputs[0])
scatter=n('VolumeScatter',20,355);put(scatter.inputs['Color'],(.90,.953,1.,1));put(scatter.inputs['Density'],mult.outputs[0]);put(scatter.inputs['Anisotropy'],.35)
put(n('OutputMaterial',311,418).inputs['Volume'],scatter.outputs[0])
ee=s.eevee;ee.use_volume_custom_range=True;ee.volumetric_start=.27;ee.volumetric_end=360.;ee.volumetric_tile_size='8';ee.volumetric_samples=61;ee.volumetric_sample_distribution=.525
ee.use_volumetric_shadows=True;ee.volumetric_shadow_samples=7
# Keep colour in the central axis, use cooler distance falloff. The sky remains independent.
t=s.compositor_effects[0].node_group
t.nodes['晨雾'].inputs[7].default_value=(.828,.952,1.084,1.)
m=s.world.mist_settings;fog=t.nodes['薄雾浓度'].inputs[1]
for a,b,start,depth,f in [(1,96,650,2460,.446),(97,144,143,1670,.442),(145,198,20,1050,.67),(199,288,35,1240,.652),(289,432,36,1130,.648),(433,514,18,904,.622),(515,576,27,1020,.616),(577,648,98,1480,.51),(649,720,88,1470,.517),(721,786,68,1330,.59),(787,840,12,1030,.67),(841,960,573,2360,.43)]:
 for k in [a,b]:
    m.start=start;m.depth=depth
    m.keyframe_insert('start',frame=k);m.keyframe_insert('depth',frame=k)
    fog.default_value=f;fog.keyframe_insert('default_value',frame=k)
g=t.nodes['暖光柔晕'];g.inputs['Strength'].default_value=.129;g.inputs['Threshold'].default_value=1.72
def area(name,p,q,size,width,power,col):
 l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.energy=power;l.size=size;l.size_y=width;l.color=col;l.use_shadow=True
 o=bpy.data.objects.new(name,l);C.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
# Warm, wide light from open courtyard paving, narrow fixtures at the canopies.
for x in [-105.,-55.3]:
 for y in [191.18,203.82]:
    area('四教 · 桥底反射光',(x,y,3.78),(x,y,0),3.16,2.5,69,(1,.842,.64))
area('庭院 · 西侧回光',(-96,191,9),(-93,197,1.2),9,8,890,(1,.828,.679))
area('庭院 · 东侧回光',(-113,194,10),(-115,187,1.1),8,9,826,(.981,.89,.73))
for x,y in [(-118.,129.5),(-117.,170.7),(-74.,137.6)]:
    area('林下 · 石面漫反射',(x-5.8,y-4.2,7.35),(x,y,1.08),8.4,8.7,1320,(1,.91,.782))
s.frame_set(443)
print('ATMOSPHERE READY',flush=True)
