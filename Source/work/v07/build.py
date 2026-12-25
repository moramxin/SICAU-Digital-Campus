"""Apply the V07 detail pass to a copy of the V06 Blender scene."""
import bpy,runpy,time,csv,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
O=Path(__file__).resolve().parents[3]
s=bpy.context.scene;args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if s.get('phase','').startswith('07') or any(o.get('roof_modules') for o in s.objects):
    raise ValueError("Open a copy of V06 before applying the V07 detail pass.")
if 'save' in args and 'draft' not in args and (O/'SICAU_Wenjiang_V07.blend').exists():
    raise FileExistsError("A V07 model is already present. Use a clean checkout or the draft option.")
(O/'work').mkdir(parents=True,exist_ok=True)
(O/'QA').mkdir(exist_ok=True)
mods=['air','equipment','roof','corridors','wires','rest','parks','network','context','windows','contact']
def run(m):
    f=D/(m+'.py')
    print('BEGIN',m,flush=True)
    u=time.monotonic()
    value=runpy.run_path(str(f),run_name='__main__')
    print('END',m,round(time.monotonic()-u,1),flush=True)
    return value
bpy.context.preferences.filepaths.save_version=0
for m in mods:
    if 'draft' in args and not (D/(m+'.py')).is_file():continue
    v=run(m)
    if m=='roof':
        records=v['records']
        assert len(records)==53 and all(records.values())
        (O/'QA/roof.json').write_text(json.dumps(records,ensure_ascii=False,indent=1),encoding='utf8')
    del v
s.frame_set(443)
stats=[]
for o in sorted((x for x in s.objects if 'height_m' in x and x.get('id')==x.name),key=lambda o:o.name):
    row=[o[k] for k in ['hvac_units','hvac_roof','hvac_stacks','hvac_downpipes','hvac_cases']]
    assert sum(row)>0
    modules={k:0 for k in ('tower','mast','dish','tank','round','plant','panel')}
    for m,*_ in records.get(o.name,[]):modules[m]+=1
    stats.append([o.name,o.get('name_cn'),o['floors'],round(o['height_m'],2),*row,*modules.values(),o.get('roof_links',0)])
assert len(stats)==54
with (O/'QA/楼栋明细.csv').open('w',encoding='utf-8-sig',newline='') as file:
    w=csv.writer(file);w.writerow('楼栋ID 建筑名称 楼层 参考高度m 壁挂机 屋面三联机组 冷凝立管组 排水组 看台电柜 通信塔 桅杆 接收碟 拼装水箱 双罐组 增压泵房 配电组 桥架连接'.split());w.writerows(stats)
print('TOTALS',[sum(x[i] for x in stats) for i in range(4,len(stats[0]))],flush=True)
if 'save' in args:
    s.render.filepath='//SICAU_07.mp4';s.render.resolution_percentage=50
    s['phase']='07 · 雾晨  |  楼宇、公园和屋顶'
    for m in mods+['radio','water','build']:
        f=D/(m+'.py')
        if f.is_file():bpy.data.texts.new('V07 · '+m+'.py').write(f.read_text(encoding='utf8'))
    bpy.data.texts.new('00 · 雾晨  |  阅读说明').write('四川农业大学成都校区 · V07\n保留14个摄影机段、NLA、树木风动和人物步态。F443 可见连廊，F681 可见西康楼，F817 林荫路。\n四教、教学楼与住宅的细节按楼层开间和照片推演。新增空调、屋顶机电、通信装置、电力分线及园林小品属于设计表现，缺少精确安装或测绘数据。\n各楼父对象带有 hvac 和 roof 数量属性，外机与屋顶机组采用关联实例。\n日光和散射可在 V07 · 晨雾和廊下反射光 以及世界环境中调整。旧版图片资源与版权信息沿用。\n© OpenStreetMap contributors, ODbL 1.0. https://www.openstreetmap.org/copyright')
    name='Draft' if 'draft' in args else 'SICAU_Wenjiang_V07'
    location=(O/'work' if 'draft' in args else O)/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(location),compress=True)
if 'test' in args or 'full' in args:run('test')
if 'extras' in args:run('inserts')
