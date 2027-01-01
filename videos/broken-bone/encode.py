"""encode.py VIDEO WAV OUT.mp4 - final upload file"""
import sys, subprocess
v, a, o = sys.argv[1:]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'faster', '-tune', 'animation',
    '-crf', '22', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:a', 'aac', '-b:a', '256k', '-t', str(1100 / 30), '-movflags', '+faststart', o], check=True)
