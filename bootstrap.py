from __future__ import annotations

import os

THREADS = min(4, max(1, (os.cpu_count() or 2) // 2))

os.environ['MKL_NUM_THREADS'] = str(THREADS)
os.environ['OMP_NUM_THREADS'] = str(THREADS)
os.environ['OPENBLAS_NUM_THREADS'] = str(THREADS)
