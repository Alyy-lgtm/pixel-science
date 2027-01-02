"""render.py OUTDIR - four workers, each encodes its own part"""
import sys, subprocess
from multiprocessing import Process
import movie
N = movie.F.FRAMES; K = -(-N // 100)
def go(k, d):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-threads', '1',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{d}/p{k}.mp4'], stdin=subprocess.PIPE)
    for i in range(k * 100, min((k + 1) * 100, N)): p.stdin.write(movie.frame(i * movie.SPEED / 30).tobytes())
    p.stdin.close(); assert p.wait() == 0
def work(ks, d):
    for k in ks: go(k, d)
if __name__ == '__main__':
    d = sys.argv[1]; ps = [Process(target=work, args=(range(j, K, 4), d)) for j in range(4)]
    [p.start() for p in ps]; [p.join() for p in ps]; assert all(p.exitcode == 0 for p in ps)
    open(f'{d}/l.txt', 'w').write(''.join(f"file 'p{k}.mp4'\n" for k in range(K)))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/l.txt', '-c', 'copy', f'{d}/video.mp4'], check=True)
