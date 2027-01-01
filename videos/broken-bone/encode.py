import sys, subprocess, numpy as np
f = np.load(sys.argv[1], mmap_mode='r')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '270x480', '-r', '30', '-i', '-', '-i', sys.argv[2],
  '-vf', 'scale=1080:1920:flags=neighbor:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-tune', 'animation',
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', '36.666667', '-movflags', '+faststart', sys.argv[3]], stdin=subprocess.PIPE)
for i in range(0, len(f), 50): p.stdin.write(f[i:i + 50].tobytes())
p.stdin.close(); sys.exit(p.wait())
