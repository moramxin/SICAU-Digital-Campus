from pathlib import Path
import numpy as np
import subprocess,shutil,os
O=Path(__file__).resolve().parents[3]
F = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not F:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
D=O/'work/roof_reel'
assert all((D/('R%04d.png'%i)).is_file() for i in range(433,577))
V=O/'Roof_V07.mp4'
base=[F,'-nostdin','-hide_banner','-loglevel','error','-xerror']
subprocess.run(base+['-y','-framerate','24','-start_number','433','-i',str(D/'R%04d.png'),'-frames:v','144','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','13','-b:v','0','-g','72','-profile:v','high','-metadata','title=屋顶晨光 · 西康楼与第五教学楼','-metadata','comment=Map data © OpenStreetMap contributors / ODbL 1.0. https://www.openstreetmap.org/copyright','-movflags','+faststart',str(V)],check=True)
raw=subprocess.check_output(base+['-i',str(V),'-vf','scale=240:135:flags=area,format=gray','-c:v','rawvideo','-f','rawvideo','-'])
pix=np.frombuffer(raw,dtype='u1').reshape(-1,135,240)
assert len(pix)==144 and pix.mean(axis=(1,2)).min()>48
diff=np.abs(np.diff(pix.astype('i2'),axis=0)).mean(axis=(1,2))
assert diff.argmax()==71 and diff.min()>.05
msg=f'Roof_V07.mp4\n144 frames, 24 fps, 6 s. Frame {diff.argmax()+2} begins shot 2.\nFrame change min = {diff.min():.3f}, max = {diff.max():.3f}.\nPASS'
print(msg)
(O/'QA').mkdir(exist_ok=True)
(O/'QA/Roof_reel.txt').write_text(msg+'\n',encoding='utf8')
