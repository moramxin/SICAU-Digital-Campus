"""Check cuts, evaluate each Bezier trajectory, and sample nearby objects on the actual scene."""
import bpy,math,csv,sys
from pathlib import Path
from mathutils import Vector as V
D=Path(__file__).resolve().parent
s=bpy.context.scene;r=s.render
assert r.engine=='BLENDER_EEVEE' and (s.frame_start,s.frame_end,r.fps,r.resolution_x,r.resolution_y,r.resolution_percentage)==(1,960,24,3840,2160,100)
assert r.use_motion_blur and r.ffmpeg.codec=='H264' and r.ffmpeg.format=='MPEG4' and r.image_settings.media_type=='VIDEO'
assert not bpy.data.libraries
print('Render:',r.engine,r.resolution_x,r.resolution_y,r.fps,s.frame_end,r.image_settings.media_type,r.ffmpeg.codec,r.ffmpeg.format,s.eevee.taa_render_samples,'samples',flush=True)
trees=bpy.data.collections['行道树 · 乔木']
assert len(trees.objects)==1171
tree_shapes={o.instance_collection.objects[0].data.shape_keys for o in trees.objects}
assert len(tree_shapes)==6 and all(x.animation_data and x.animation_data.action for x in tree_shapes)
cuts=sorted((m.frame,m.camera) for m in s.timeline_markers if m.camera)
assert len(cuts)==14 and all(c.data.dof.use_dof and c.constraints[0].target.data.splines[0].type=='BEZIER' and c.constraints[1].target.constraints[0].target.data.splines[0].type=='BEZIER' for a,c in cuts)
print('shots',len(cuts),'wind rigs',len(tree_shapes),'trees',len(trees.objects),flush=True)
# Render geometry not including the hidden reference planes.
for c in bpy.data.collections:
    if c.hide_render:c.hide_viewport=True
for o in list(s.objects):
    if o.hide_render and o.type=='MESH':o.hide_viewport=True
with open(D/'trajectory.csv','w',newline='',encoding='utf-8-sig') as file:
 w=csv.writer(file);w.writerow(['帧','镜头','东','北','高','速度m/s','每帧转角','中心首个交点','距离m'])
 for i,(a,c) in enumerate(cuts):
    b=cuts[i+1][0]-1 if i<len(cuts)-1 else 960
    prev=None;speed=[];turn=[];nearest=1e6;centre=1e6;nearname='';z=[];collisions=[]
    for k in range(a,b+1):
        s.frame_set(k)
        assert s.camera==c,(k,s.camera,c)
        m=c.matrix_world.copy();p=m.translation;z.append(p.z)
        f=-(m.col[2].xyz);up=m.col[1].xyz;right=m.col[0].xyz
        assert abs(right.z)<.0001
        dg=bpy.context.evaluated_depsgraph_get()
        if prev:
            d=p-prev
            speed.append(d.length*24);turn.append(math.degrees(f.angle(last)))
            hit,point,_,_,o,_=s.ray_cast(dg,prev,d.normalized(),distance=d.length)
            if hit:collisions.append((k,o.name))
        last=f;prev=p
        def cast(vec,limit):
            hit,point,_,_,ob,_=s.ray_cast(dg,p,vec.normalized(),distance=limit)
            return ((point-p).length,ob.name) if hit else (limit,'')
        distance,name=cast(f,3000)
        centre=min(centre,distance)
        if p.z<30:
            for vec in [right,-right,up,-up,f,-f]:
                v,obj=cast(vec,5)
                if v<nearest:nearest=v;nearname=obj+' @ '+str(k)
        w.writerow([k,c.name,*[round(x,4) for x in p],round(speed[-1],4) if speed else '',round(turn[-1],4) if turn else '',name,round(distance,3)])
    print(c.name,a,b,'z',round(min(z),2),round(max(z),2),'speed',round(min(speed),2),round(max(speed),2),'max turn deg/frame',round(max(turn),3),'centre_min',round(centre,2),'near',round(nearest,2) if nearest<5.01 else 'n/a',nearname,'intersections',collisions[:5],flush=True)
    assert c.animation_data.nla_tracks and not collisions
print('Complete',flush=True)
