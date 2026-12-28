B=$(cd ../../.. && pwd)  # the repository
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PYTHONPATH=$B/src:$B:$B/tests/sim:$B/tests/redteam/scripts
PY=${PY:-$B/.venv/bin/python}
