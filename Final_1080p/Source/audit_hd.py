"""CPU-only V07 delivery QC, adapted from work/real/verify_video.py.

python -B work/v07/audit_hd.py main
python -B work/v07/audit_hd.py roof
Use --root to point to SICAU_Life_V07. Use --self-test for a read-only
exercise with the preview itself. Requires FFmpeg and NumPy.
"""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FF = os.getenv("SICAU_FFMPEG") or shutil.which("ffmpeg")
if not FF:
    raise FileNotFoundError("Install FFmpeg on PATH or set SICAU_FFMPEG to its executable.")
# One-based cuts and chapter times in the approved 14-shot V07 and 2-shot insert.
STARTS = {
    'main': [1, 97, 145, 199, 289, 337, 385, 433, 515, 577, 649, 721, 787, 841],
    'roof': [1, 73],
}
CHAPTERS = [0, 6, 12, 18, 24, 30, 35, 40]
FILES = {
    'main': ('SICAU_V07_1080p.mp4', 'SICAU_V07_Preview.mp4', 960),
    'roof': ('Roof_V07_1080p.mp4', 'Roof_V07.mp4', 144),
}


def ffmpeg(path, args, verbose=False):
    cmd = [FF, '-nostdin', '-hide_banner', '-xerror', '-nostats',
           '-loglevel', 'info' if verbose else 'error', '-copyts',
           '-hwaccel', 'none', '-threads', '3', '-filter_threads', '2',
           '-i', str(path), *args, 'pipe:1']
    result = subprocess.run(cmd, capture_output=True)
    log = result.stderr.decode('utf-8', errors='replace')
    if result.returncode:
        raise RuntimeError(f'{path.name}: {log[-1200:]}')
    return result.stdout, log


def video(path, count):
    """Decode every frame without timestamp repair. Keep low-band luma for comparison."""
    raw, log = ffmpeg(path, [
        '-map', '0:v:0', '-an', '-vf', 'scale=160:90:flags=area,format=gray,showinfo',
        '-fps_mode', 'passthrough', '-c:v', 'rawvideo', '-threads:v', '1', '-f', 'rawvideo',
    ], verbose=True)
    if len(raw) != count * 160 * 90:
        raise ValueError(f'{path.name} decoded {len(raw) / 14400} frames, expected {count}')
    tb = re.search(r'config in time_base:\s*(\d+)/(\d+)', log)
    pts = np.array([int(n) for n in re.findall(r'\bn:\s*\d+\s+pts:\s*(-?\d+)', log)])
    if not tb or len(pts) != count:
        raise ValueError(f'Incomplete video timestamps for {path.name} ({len(pts)})')
    time = pts * float(tb[1]) / float(tb[2])
    drift = float(np.abs(time - np.arange(count) / 24).max())
    if drift > .0015:
        raise ValueError(f'{path.name} video PTS drift {drift * 1000:.3f} ms')
    frames = np.frombuffer(raw, dtype='u1').reshape(count, 90, 160)
    return frames, log.split('Stream mapping:')[0], drift


def sound(path, mix):
    raw, _ = ffmpeg(path, ['-map', '0:a:0', '-vn', '-ar', '48000', '-ac', '2', '-f', 'f32le'])
    x = np.frombuffer(raw, dtype='<f4')
    with wave.open(str(mix), 'rb') as wav:
        if wav.getparams()[:4] != (2, 2, 48000, 1920000):
            raise ValueError(f'Unexpected mix5.wav format {wav.getparams()}')
        ref = np.frombuffer(wav.readframes(1920000), dtype='<i2').astype('f4') / 32768
    if abs(x.size - ref.size) > 2048:
        raise ValueError(f'Audio length outside AAC tolerance ({x.size // 2} stereo samples)')
    # Verify all 40 one-second windows against the two-channel reference.
    a = np.zeros_like(ref)
    n = min(x.size, ref.size)
    a[:n] = x[:n]
    a = a.reshape(40, -1)
    b = ref.reshape(40, -1)
    e = np.mean(a*a, axis=1)
    corr = np.mean(a*b, axis=1) / np.maximum(1e-12, np.sqrt(e * np.mean(b*b, axis=1)))
    peak = 20*np.log10(max(1e-12, np.abs(x).max()))
    quiet = 10*np.log10(max(1e-12, e.min()))
    return x.size // 2, peak, quiet, corr.min()


def detail(path, indices):
    """Compare at common display size, using the same locations in both videos."""
    select = '+'.join(fr'eq(n\,{i-1})' for i in indices)
    raw, _ = ffmpeg(path, [
        '-map', '0:v:0', '-an', '-vf',
        f'select={select},scale=1920:1080:flags=lanczos,format=gray',
        '-fps_mode', 'passthrough', '-c:v', 'rawvideo', '-threads:v', '1', '-f', 'rawvideo',
    ])
    pix = np.frombuffer(raw, dtype='u1').reshape(len(indices), 1080, 1920)
    # Edge acuity proxy. Normalize single-pixel transitions by wider contrast
    # to reduce bias from subject matter, exposure and fog. This is not optical MTF.
    acuity = []
    for frame in pix:
        f = frame[8:-8, 8:-8].astype('f4')
        rms = []
        for w in (1, 4):
            power = np.square(f[:, w:] - f[:, :-w]).mean() + np.square(f[w:] - f[:-w]).mean()
            rms.append(np.sqrt(power))
        acuity.append(rms[0] / max(.001, rms[1]))
    return np.array(acuity)


def audit(mode, root, test):
    output, source, count = FILES[mode]
    main = mode == 'main'
    folder = root / 'Final_1080p'
    ref = root / source
    path = ref if test else folder / output
    lines, issues = [], []

    def note(line):
        lines.append(line)
        print(line, flush=True)

    def check(condition, reason):
        if not condition:
            issues.append(reason)

    try:
        note(f'V07 | {path.name} | ' + ('read-only preview test' if test else 'master verification'))
        frames, info, drift = video(path, count)
        v = [line.strip() for line in info.splitlines() if 'Video:' in line and 'Stream #' in line]
        a = [line.strip() for line in info.splitlines() if 'Audio:' in line and 'Stream #' in line]
        if len(v) != 1:
            raise ValueError(f'Expected one video stream, found {len(v)}')
        note(v[0])
        size = '960x540' if test else '1920x1080'
        check(size in v[0] and '24 fps' in v[0], 'Dimensions or frame rate')
        check('bt709' in v[0], 'Missing BT.709 tags')
        d = re.search(r'Duration:\s*(\d+):(\d+):([\d.]+)', info)
        if not d:
            raise ValueError('Missing MP4 duration')
        seconds = sum(float(t)*scale for t, scale in zip(d.groups(), (3600,60,1)))
        check(abs(seconds - count/24) < .012, 'Container duration')
        note(f'{count}/{count} frames, {seconds:.3f} s. Maximum PTS drift {drift*1000:.4f} ms.')
        if main:
            marks = [(float(x),float(y)) for x,y in re.findall(
                r'Chapter #\S+: start ([\d.]+), end ([\d.]+)', info)]
            note(f'Chapters in seconds {marks}')
            check(marks == list(zip(CHAPTERS, CHAPTERS[1:])), 'Chapter timing')
            if len(a) != 1:
                raise ValueError(f'Expected one audio stream, found {len(a)}')
            note(a[0])
            check('48000 Hz' in a[0] and 'stereo' in a[0], 'Audio layout')
            n, peak, quiet, corr = sound(path, root / 'Audio/mix5.wav')
            note(f'Audio {n:,} stereo samples, peak {peak:.2f} dBFS, quietest second {quiet:.2f} dBFS.')
            note(f'Lowest of 40 aligned one-second correlations with Audio/mix5.wav = {corr:.5f}.')
            check(peak < 0 and quiet > -55 and corr > .87, 'Audio clipping, silence or misalignment')
        else:
            note(f'Audio streams {len(a)}. This insert is intended to be silent.')
            check(not a, 'Unexpected audio stream')
        prev, pinfo, _ = video(ref, count)
        check('960x540' in pinfo, 'Unexpected preview dimensions')
        note(f'Baseline {ref.name}. One-based frame numbers, area-averaged 160x90 luma.')
        diff = np.abs(frames.astype('i2') - prev).mean(axis=(1,2))
        note(f'Preview MAE mean {diff.mean():.3f}, P95 {np.percentile(diff,95):.3f}, '
             f'max {diff.max():.3f} at F{diff.argmax()+1:04d}.')
        check(diff.mean() < 9 and diff.max() < 20, 'Large deviation from approved preview')
        delta = np.abs(np.diff(frames.astype('i2'), axis=0)).mean(axis=(1,2))
        refdelta = np.abs(np.diff(prev.astype('i2'), axis=0)).mean(axis=(1,2))
        luma = frames.mean(axis=(1,2))
        dark = np.flatnonzero(luma < 2) + 1
        dup = np.flatnonzero(delta == 0) + 2
        note(f'Black frames {dark.tolist()} | identical adjacent frames {dup.tolist()}')
        check(not len(dup) or (main and all(i in dark for i in dup)), 'Repeated visible frame')
        if main:
            note(f'Fade F930..960 step 3 {luma[929::3].round(1).tolist()}')
            check(not np.any(dark < 951) and luma[-1]<2 and luma[929]>40 and
                  np.max(np.diff(luma[929:])) < 2, 'Black frames or incorrect fade')
        else:
            check(not len(dark) and luma.min() > 48, 'Black or unusually dark frame')

        starts = STARTS[mode]
        ends = [x-1 for x in starts[1:]] + [count]
        for cut in starts[1:]:
            off = cut - 2
            v0, v1 = refdelta[off], delta[off]
            window = delta[off-3:off+4]
            note(f'Cut F{cut:04d} luma change {v1:.2f}, preview {v0:.2f}.')
            if main and cut == 199:
                # The gate continues along one axis. Compare matching frames
                # rather than requiring a conspicuous jump at this transition.
                check(abs(v1-v0) < 5 and diff[cut-2:cut+1].max() < 7, 'Gate match cut F0199')
            else:
                check(v1 > 13 and v1 >= .92*window.max(), f'Weak or shifted cut F{cut:04d}')
        samples = [(x+y)//2 for x, y in zip(starts, ends)]
        detail_ref = detail(ref, samples)
        gain = detail(path, samples) / np.maximum(.001, detail_ref)
        note('Relative edge acuity at each shot midpoint vs Lanczos-scaled preview at 1080p.')
        note('Metric is the ratio of 1 px to 4 px RMS luma differences. Noise and antialiasing affect it.')
        for i, (x,y) in enumerate(zip(starts,ends)):
            shot = delta[x-1:y-1]
            med = np.median(shot)
            limit = max(24, med + 9*np.median(np.abs(shot-med)))
            spikes = np.flatnonzero((shot>limit) & (shot>refdelta[x-1:y-1]+8)) + x+1
            check(not len(spikes), f'Unexpected in-shot spike at {spikes.tolist()}')
            note(f'F{x:04d}–{y:04d} MAE {diff[x-1:y].mean():.2f}, max in-shot change {shot.max():.2f}, '
                 f'edge ratio F{samples[i]:04d} {gain[i]:.3f}x.')
        note(f'Median edge ratio {np.median(gain):.3f}x across {len(samples)} shots.')
        check(np.median(gain) >= .80 and gain.min() >= .55, 'Material reduction in relative edge acuity')
    except Exception as exc:
        issues.append(f'{type(exc).__name__}: {exc}')
    note('REVIEW: ' + ' | '.join(issues) if issues else 'PASS')
    if not test:
        target = folder / 'QA' / (path.stem + '_QA.txt')
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text('\n'.join(lines)+'\n', encoding='utf8')
    return 1 if issues else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf8')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=FILES)
    cli.add_argument('--root', type=Path, default=ROOT)
    cli.add_argument('--self-test', action='store_true', help='Read only the previews. Do not write reports.')
    args = cli.parse_args()
    sys.exit(audit(args.mode, args.root, args.self_test))
