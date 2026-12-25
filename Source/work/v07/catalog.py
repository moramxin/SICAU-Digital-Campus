"""Make an offline photo atlas, drawn from the actual 54 building records and production frames."""
from pathlib import Path
import csv,json,os,subprocess as sp,struct,shutil,sys
D=Path(__file__).resolve().parent
O=Path(__file__).resolve().parents[3]
ff = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not ff:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
site=json.loads((D.parents[1]/'refs/01_Plans/site_m.json').read_text(encoding='utf8'))['features']
mapdata=[[f['id'],f['kind'],[[round(x,2),round(-y,2)] for x,y in f['xy_m']]] for f in site if f['kind']!='origin']
with (O/'QA/楼栋明细.csv').open(encoding='utf-8-sig') as fp:rows=list(csv.reader(fp))
data={r[0]:[r[1]]+[float(x) for x in r[2:]] for r in rows[1:]}
assert len(data)==54 and all(a in data for a,b,_ in mapdata if b=='building')
pics=[
('D02','B07','屋面','西康楼 · 晨雾中的通信塔','格构塔、定向面板天线、接收碟与防雨配电柜'),
('D01','B07','屋面','西康楼 · 设备平台','储水、增压与通信分区，预留检修间距'),
('D04','B05','屋面','五教 · 屋顶设备','机组、水箱、馈线与塔架'),
('D05','B05','屋面','五教 · 拼装水箱','金属压筋、检修梯、阀门和支吊架'),
('D07','B02','屋面','二教 · 配电桥架','设备侧场和屋顶控制柜'),
('D09','WHEAT','屋面','麦立方 · 双侧机房','增压站、储罐和接收天线'),
('D29','LIB','屋面','图书馆 · 高区机房','防水屋面与校内远景'),
('D37','W932406947','立面','十号公寓 · 晾晒阳台','外机、窗侧管束和植物'),
('D34','W932406950','立面','教师公寓 · 立面细部','竖向线束、阳台分隔与玻璃反射'),
('D35','W929482311','立面','五号公寓 · 窗间','立管、遮帘和晾晒区'),
('D12','W932406950','立面','教师公寓 · 冷凝管线','外机固定与楼层分格'),
('D10','B04C','立面','四教 C 区 · 外挂机','空调支架、冷凝立管与通风百叶'),
('D13','B04B','连廊','四教 · 空中连桥','多层栏杆、层牌及顶棚线管'),
('D14','B04C','连廊','四教 · 廊下','消防箱、桥架和楼层标记'),
('D16',[-118,129.5],'游园','一教 · 林下小园','坐凳借树成弧，路口两边以花境围合'),
('D18',[-117,170.7],'游园','四教 · 林下书台','临荫的木平台、长桌和低位照明'),
('D19',[-74,137.6],'游园','教学区 · 藤廊花岛','休息廊架、攀援植物与环形长凳'),
('D21',[-52,26.2],'游园','中轴 · 临水花台','池边步道和遮阳坐廊'),
('D32',[-50.9,26.9],'游园','中轴 · 树影与花池','花台背后的休憩空间'),
('D23',[-71.9,5.9],'游园','二教 · 树荫坐台','树下木石长凳与中轴导视'),
('D15',[-138,159],'慢行','林荫路 · 人行道','盲道、缘石、路口与交通标线'),
('D24',[-296.6,-227.32],'慢行','五六教 · 支路','横担、绝缘子、引下线与街边照明'),
('D26',[-144,135],'慢行','林荫路 · 自行车道','骑行标志、铺装边缘与停车点'),
('S79',None,'全景','温江校区 · 清晨','全校区与周边街坊'),
('S166',[0,0],'全景','东门 · 惠民路','校园标牌、石材与街道'),
('S249',[-42,1],'全景','东门 · 校园中轴','水景、主路和二教塔楼'),
('S309','B01','全景','第一教学楼','入口和玻璃幕墙'),
('S380','B02','全景','第二教学楼','高层体量及晨光'),
('S443','B04C','全景','四教 · 社团开放日','廊下穿行与学生摊位'),
('S455','B04B','全景','四教 · 穿过连廊','连桥结构与过廊灯带'),
('S566','LIB','全景','图书馆 · 门前广场','幕墙、花境与图书交换角'),
('S619','B06','全景','实验教学区','五教和六教的围合院落'),
('S681','B07','全景','西康楼与麦立方','屋面层次与校外住宅'),
('S751','STAND','全景','运动场 · 看台','校园运动场及周边公寓'),
('S804',[-141,161],'全景','林荫路 · 穿行','过街、盲道和街边设施'),
('S817',[-141,186],'全景','林荫路 · 晨间','校内通勤与林缘绿化'),
('S886',None,'全景','平原 · 远望','校园边界、林地与城市景观')]
for id,idx,*_ in pics:
    if isinstance(idx,str):assert idx in data,idx
def filepath(i):
    return 'Details/'+i+'.png' if i[0]=='D' else f'Stills/EEVEE_{int(i[1:]):04d}.png'
(O/'Gallery').mkdir(exist_ok=True)
for i,*_ in pics:
    file=O/filepath(i);out=O/'Gallery'/(i+'.jpg')
    if 'sample' in sys.argv:
        if not file.is_file():file=O/('work/photos/'+i+'.png' if i[0]=='D' else 'work/draft/EEVEE_%04d.png'%int(i[1:]))
        if not file.is_file():file=O/'work/draft/EEVEE_0681.png'
    else:
        with file.open('rb') as fp:assert struct.unpack('>II',fp.read(24)[16:24])==(3840,2160)
    if out.exists() and out.stat().st_mtime>=file.stat().st_mtime and 'refresh' not in sys.argv:continue
    sp.run([ff,'-v','error','-y','-i',str(file),'-vf','scale=1600:900:flags=lanczos:out_range=full,format=yuvj444p','-frames:v','1','-threads','2','-q:v','2',str(out)],check=True)
spec={'shapes':mapdata,'info':data,'pics':[list(v)+[filepath(v[0])] for v in pics]}
pg=(D/'atlas.html').read_text(encoding='utf8').replace('@@DATA@@',json.dumps(spec,ensure_ascii=False,separators=(',',':')))
(O/'校园图册.html').write_text(pg,encoding='utf8')
print(len(data),len(pics))
