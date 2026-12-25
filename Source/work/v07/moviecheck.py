from pathlib import Path
import sys,os
D=Path(__file__).resolve().parent
out=Path(__file__).resolve().parents[3]
(out/'work').mkdir(exist_ok=True)
v='bpy' in sys.modules
src=D.parent/'real'/('tracks.py' if v else 'verify_video.py')
txt=src.read_text(encoding='utf8')
txt=txt.replace('len(tree_shapes)==6','len(tree_shapes)==12').replace("D/'trajectory.csv'",repr(str(out/'work/trajectory.csv')))
txt=txt.replace('score.wav','mix5.wav').replace('SICAU_Director_','SICAU_V07_').replace('report=HERE/','report=src.parent/"work"/')
if v:
    import bpy
    external=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file]
    print('Images',len(bpy.data.images),'unpacked',external,flush=True)
    assert not external
    for n in ['入校 · 推行单车','社团摊位 · 五谷课堂','图书馆前广场']:
        print('Object',n,bool(bpy.data.objects.get(n)),flush=True)
else:sys.argv=[sys.argv[0],str(out/'SICAU_V07_Preview.mp4')]
txt=txt.replace("HERE/'mix5.wav'","Path("+repr(str(out/'Audio/mix5.wav'))+")")
exec(compile(txt,str(src),'exec'),{'__file__':str(src),'__name__':'__main__'})
