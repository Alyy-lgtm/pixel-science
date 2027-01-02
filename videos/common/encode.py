"""encode.py VIDEO WAV OUT.mp4 - final upload file"""
import os, sys, subprocess
v, a, o = sys.argv[1:]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'faster', '-tune', 'animation',
    '-crf', '22', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:a', 'aac', '-aac_coder', 'fast', '-b:a', '256k', '-t', str(int(os.environ.get('FRAMES', 1000)) / 30), '-movflags', '+faststart', o], check=True)
