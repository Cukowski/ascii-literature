"""Render one frame, the full film, or an excerpt from the ASCII scene code."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import art
BASE = Path(__file__).resolve().parent
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--frame', type=float, help='save a PNG and a plain-text copy of the pre-camera grid at this second')
p.add_argument('--start', type=float, default=0.0, help='start time for a video export')
p.add_argument('--end', type=float, default=92.0, help='end time for a video export')
p.add_argument('--silent', action='store_true', help='omit all sound')
p.add_argument('--instrumental', action='store_true', help='omit just the narration')
p.add_argument('--voice', type=float, default=0., help='voice adjustment in dB')
p.add_argument('--piano', type=float, default=0., help='piano adjustment in dB')
p.add_argument('--foley', type=float, default=0., help='room and movement adjustment in dB')
p.add_argument('--knocks', type=float, default=0., help='wall knock adjustment in dB')
p.add_argument('--output', type=Path, default=Path('Two-Knocks-render.mp4'))
args = p.parse_args()
if args.frame is not None:
    if not 0 <= args.frame < 92:
        p.error('Choose a time from 0 to just under 92 seconds.')
    image = art.frame(args.frame)
    name = f'frame-{args.frame:06.3f}'
    image.save(name+'.png')
    lines = [row.tobytes().decode('ascii').rstrip() for row in art.grid]
    if art.caption:
        lines.extend(['', art.caption])
    Path(name+'.txt').write_text('\n'.join(lines)+'\n',encoding='ascii')
    print('Saved', name+'.png', 'and', name+'.txt')
    sys.exit(0)

if not 0 <= args.start < args.end <= 92:
    p.error('Use a range inside the 92-second film.')
start, end = [round(x*12) for x in (args.start, args.end)]
if start == end:
    p.error('Choose at least one frame.')
if not shutil.which('ffmpeg'):
    p.error('Install FFmpeg and add it to PATH.')
if args.output.exists():
    p.error('Choose a new --output path. The file already exists.')
cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
       '-s', '1920x1080', '-r', '12', '-i', '-']
stems = [] if args.silent else ['piano','foley','knocks']
stems = [stem for stem in stems if (BASE / 'audio' / (stem + '.flac')).is_file()]
if not args.silent and not args.instrumental and (BASE/'audio'/'voice.flac').exists():
    stems.append('voice')
for stem in stems:
    cmd.extend(['-ss',str(start/12),'-i',str(BASE/'audio'/(stem+'.flac'))])
cmd.extend(['-map','0:v:0'])
if stems:
    filters = []
    labels = []
    for i,stem in enumerate(stems,1):
        filters.append(f'[{i}:a]volume={getattr(args,stem)}dB[s{i}]')
        labels.append(f'[s{i}]')
    filters.append(''.join(labels)+f'amix=inputs={len(stems)}:normalize=0,alimiter=limit=0.87:level=false:latency=true[a]')
    cmd.extend(['-filter_complex',';'.join(filters),'-map','[a]','-c:a','aac','-b:a','256k'])
cmd.extend(['-vf','fps=24,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-c:v','libx264','-preset','medium','-threads','6','-crf','15','-tune','animation',
            '-g','48','-movflags','+faststart','-metadata','title=Two Knocks','-t',str((end-start)/12),str(args.output)])
with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
    try:
        for i in range(start,end):
            img = art.frame(i/12.)
            assert art.grid.min() >= 32 and art.grid.max() <= 126 and art.caption.isascii()
            proc.stdin.write(img.tobytes())
            if (i-start)%60 == 0:
                print(f'Frame {i-start+1} of {end-start}', flush=True)
    finally:
        proc.stdin.close()
if proc.returncode:
    sys.exit(proc.returncode)
print('Saved', args.output)
