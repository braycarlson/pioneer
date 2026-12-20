import os

import bootstrap


def test_bootstrap_sets_thread_environment():
    value = str(bootstrap.THREADS)

    assert os.environ['MKL_NUM_THREADS'] == value
    assert os.environ['OMP_NUM_THREADS'] == value
    assert os.environ['OPENBLAS_NUM_THREADS'] == value


def test_bootstrap_threads_within_bounds():
    assert 1 <= bootstrap.THREADS <= 4
