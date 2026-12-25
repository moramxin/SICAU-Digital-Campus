"""Compare both viewing and editorial prints at every timestamp and bit-check the PCM stem."""
import sys,wave,hashlib,re,os
from pathlib import Path
import numpy as np
from audit_hd import video,FILES,ROOT,ffmpeg
tag=sys.argv[1]
filename,_,n=FILES[tag]
folder=ROOT/'Final_1080p'
mp4=folder/filename
if 'test' in sys.argv:
    mp4=folder/'work'/filename.replace('_1080p','_test_1080p')
    n=12
mov=mp4.with_name(mp4.stem+'_ProRes4444XQ.mov')
view,_,_=video(mp4,n)
film,meta,dt=video(mov,n)
lines=[mov.name]
for line in meta.splitlines():
    if 'Stream #' in line and ('Video:' in line or 'Audio:' in line):lines.append(line.strip())
assert re.search('Video: prores .*ap4x.*1920x1080.*24 fps',meta)
assert 'bt709' in meta and dt<.001
delta=np.abs(film.astype('i2')-view).mean(axis=(1,2))
lines.append(f'{n} / {n} timestamps, delta={dt*1000:.4f} ms. Luma MAE between MOV and MP4 at 160x90: mean={delta.mean():.4f}, max={delta.max():.4f}')
assert delta.max()<1.6
if tag=='main':
    out,_=ffmpeg(mov,['-vn','-map','0:a:0','-acodec','pcm_s16le','-f','s16le'])
    with wave.open(str(folder/'Audio/mix5.wav'),'rb') as f:reference=f.readframes(f.getnframes())
    assert len(reference)==7680000 and out==reference
    lines.append('PCM audio decodes sample-for-sample back to the original 48 kHz stereo mix.')
else:
    assert 'Audio:' not in meta
    lines.append('No audio stream, as approved.')
for file in (mp4,mov):
    with file.open('rb') as h:lines.append(f'SHA256 {file.name}  '+hashlib.file_digest(h,'sha256').hexdigest())
lines.append('PASS')
msg='\n'.join(lines)
if 'test' not in sys.argv:(folder/'QA'/(mov.stem+'_QA.txt')).write_text(msg+'\n',encoding='utf8')
print(msg)
