#!/bin/zsh
# All probes, at most 3 at a time; each takes about a minute or less. Output in ../out.
cd ${0:a:h}; . ./env.sh
run() { local o=$1; shift; $PY "$@" > ../out/$o.txt 2>&1 || echo "FAILED $o"; }
run p1 p1_extremes.py 0 4 & run p3 p3_endgame.py & run p7 p7_order_nothing.py & wait
run p2_free_1 p2_search.py 1 288 & run p2_free_2 p2_search.py 2 249 & run p2_constrained_3 p2_search.py 3 247 constrained & wait
run p9_a p9_fuzz.py 0 20 & run p9_b p9_fuzz.py 20 40 & run p3b p3b_control.py & wait
for p in p4b_amended_key p5_static_check p5b_names p6_draw; do run ${p%%_*} $p.py; done &
for p in p8_leaks p10_memory; do run ${p%%_*} $p.py; done &
for p in p11_qmax p12_close_endgame; do run ${p%%_*} $p.py; done & wait
run p4 p4_shocks.py 0 12
