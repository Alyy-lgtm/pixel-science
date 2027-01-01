import sys, numpy as np
from multiprocessing import Pool
def go(i):
    from engine import frame
    return frame(i / 30)
if __name__ == '__main__':
    with Pool(4) as p: np.save(sys.argv[1], np.stack(p.map(go, range(1100), chunksize=10)))
