#!/usr/bin/env bash
# The only way this project rents, syncs or destroys a vast.ai machine. run-operator only (the guard enforces it).
#   bash tools/vast.sh offers [min_gpu_ram_gb]
#   bash tools/vast.sh up <offer_id> <max_hours> <task_id> [image] [disk_gb]
#   bash tools/vast.sh status
#   bash tools/vast.sh sync <instance_id> [remote_dir]        # copies into ops/incoming/<instance_id>/
#   bash tools/vast.sh down <instance_id> [--nothing-to-save "<reason>"]
# Rules it enforces: price per hour under the policy cap, hours under the policy cap, enough budget left for the
# whole rental and for what live machines may still cost, one label per task, a machine that stops itself at its
# time limit, no destroy without a fresh sync, and the spend written to the ledger.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
[ ! -f .git ] || { echo "REFUSED: this is a worktree, whose list of machines is not the lab's. Run tools/vast.sh in the main checkout." >&2; exit 1; }
REG=ops/vast_instances.json
mkdir -p ops/incoming
[ -f "$REG" ] || echo '{}' > "$REG"
pol() { python3 -c "import json,sys;print(json.load(open('harness/policy.json'))[sys.argv[1]])" "$1"; }
reg() { python3 - "$REG" "$@" <<'PY'
import json, sys, time
path, op, *a = sys.argv[1:]
d = json.load(open(path))
if op == "add":
    d[a[0]] = {"offer": a[1], "price": float(a[2]), "max_hours": float(a[3]), "task": a[4], "started": time.time(), "status": "up"}
elif op == "price":
    d[a[0]]["price"] = float(a[1])
elif op == "committed":  # what live machines have cost and may still cost up to their limit; the ledger gets it at `down`
    print(sum(v["price"] * max(v["max_hours"], (time.time() - v["started"]) / 3600) for v in d.values() if v["status"] == "up")); sys.exit(0)
elif op == "get":
    print(json.dumps(d.get(a[0], {}))); sys.exit(0)
elif op == "synced":
    d[a[0]]["synced"] = time.time()
elif op == "down":
    d[a[0]].update(status="destroyed", ended=time.time())
elif op == "list":
    for k, v in d.items():
        if v["status"] == "up":
            h = (time.time() - v["started"]) / 3600
            print(f"{k}  task={v['task']}  ${v['price']:.3f}/h  up {h:.2f}h of {v['max_hours']}h  cost so far ${h * v['price']:.2f}{'  OVER TIME LIMIT' if h > v['max_hours'] else ''}")
    sys.exit(0)
json.dump(d, open(path, "w"), indent=1)
PY
}
field() { python3 -c "import json,sys;d=json.load(sys.stdin);d=d[0] if isinstance(d,list) and d else d;d=d.get('instances',d) if isinstance(d,dict) else d;print(d.get(sys.argv[1],''))" "$1"; }
remaining() { ./h budget show | awk '$1=="gpu"{gsub(/\$/,"");print $5-$3}'; }

case "${1:-}" in
offers)
  vastai search offers "gpu_ram>=${2:-24} num_gpus=1 verified=true rentable=true reliability>0.98 direct_port_count>=1 dph_total<=$(pol gpu_max_hourly_usd)" -o 'dph_total' --limit 12 ;;
up)
  offer=${2:?offer id}; hours=${3:?max hours}; task=${4:?task id}; image=${5:-vastai/pytorch:@vastai-automatic-tag}; disk=${6:-60}
  cap=$(pol gpu_max_hourly_usd); label="lab-$(pol project)-$task"
  python3 -c "import sys;sys.exit(0 if float('$hours')<=float('$(pol gpu_max_hours_per_instance)') else 1)" || { echo "REFUSED: $hours h is over the per-instance limit in harness/policy.json" >&2; exit 1; }
  left=$(python3 -c "print(round($(remaining)-$(reg committed),2))")
  python3 -c "import sys;sys.exit(0 if float('$left')>=float('$hours')*float('$cap') else 1)" || { echo "REFUSED: only \$$left of GPU budget left after what live machines may still cost; $hours h at the price cap would exceed it. Ask Hari (./h question add)." >&2; exit 1; }
  # At its deadline the machine stops itself with the key that vast.ai gives it for that, and asks each minute until it is heard. A
  # stopped machine keeps its disk, which costs a little until `down`. If someone starts it again after the deadline, to fetch what
  # is on it, it stays for one hour.
  # shortcut: written from vast.ai's documentation; the dry run (T5.2) has to see it happen once before a long rental relies on it.
  end=$(python3 -c "import time;print(int(time.time()+3600*float('$hours')))")
  stop="nohup sh -c 'now=\$(date +%s); end=\$((now < $end ? $end : now + 3600)); while [ \$(date +%s) -lt \$end ] || ! curl -fsS -X PUT -H \"Authorization: Bearer \$CONTAINER_API_KEY\" -H \"Content-Type: application/json\" -d \"{\\\"state\\\":\\\"stopped\\\"}\" https://console.vast.ai/api/v0/instances/\$CONTAINER_ID/; do sleep 60; done' >/dev/null 2>&1 &"
  out=$(vastai create instance "$offer" --image "$image" --disk "$disk" --ssh --direct --label "$label" --onstart-cmd "$stop" --raw) || true
  id=$(echo "$out" | python3 -c "import json,sys;print(json.load(sys.stdin)['new_contract'])" 2>/dev/null) || { echo "vast.ai's answer names no machine: $out. If there is one, its label is $label and it is on no list of ours. Look now: vastai show instances" >&2; exit 1; }
  reg add "$id" "$offer" "$cap" "$hours" "$task"  # at once and at the highest price, so that nothing that fails below can lose the machine
  price=$(vastai show instance "$id" --raw | field dph_total) || price=
  [[ "$price" =~ ^[0-9.]+$ ]] || { echo "instance $id is up, but vast.ai did not say its price; it is on our list at the price cap. Look: vastai show instance $id --raw. Tear down with: bash tools/vast.sh down $id" >&2; exit 1; }
  if ! python3 -c "import sys;sys.exit(0 if float('$price')<=float('$cap') else 1)"; then
    vastai destroy instance "$id" -y; reg down "$id"; echo "REFUSED: instance $id costs \$$price/h, over the cap; destroyed it." >&2; exit 1
  fi
  reg price "$id" "$price"
  ./h note --actor run-operator --task "$task" "vast.ai instance $id up: offer $offer at \$$price/h, limit $hours h, image $image" >/dev/null
  echo "instance $id is up at \$$price/h, limit $hours h: it was told to stop itself at $(python3 -c "import time;print(time.strftime('%Y-%m-%d %H:%M UTC',time.gmtime($end)))"), which needs curl in the image. Its disk costs money until it is torn down. Poll: vastai show instance $id --raw. Tear down with: bash tools/vast.sh down $id" ;;
status)
  reg list; echo "--- as vast.ai reports them:"; vastai show instances ;;
sync)
  id=${2:?instance id}; remote=${3:-/workspace/lab/results/}
  mkdir -p "ops/incoming/$id"
  vastai copy "$id:$remote" "local:ops/incoming/$id/"
  n=$(find "ops/incoming/$id" -name run_manifest.json | wc -l)
  [ "$n" -gt 0 ] || { echo "REFUSED to mark as synced: no run_manifest.json arrived. Remote jobs must run under ./h run exec --remote." >&2; exit 1; }
  reg synced "$id"
  echo "synced $n run folder(s) into ops/incoming/$id/. Import each with: ./h run import --actor run-operator --from <folder>" ;;
down)
  id=${2:?instance id}; info=$(reg get "$id")
  [ "$info" != "{}" ] || { echo "REFUSED: instance $id was not started by this script" >&2; exit 1; }
  if [ "${3:-}" = "--nothing-to-save" ]; then
    [ ${#4} -ge 20 ] || { echo "REFUSED: say why nothing needs saving (20+ chars)" >&2; exit 1; }
    ./h note --actor run-operator "destroying instance $id without sync: $4" >/dev/null
  else
    python3 -c "import json,sys,time;d=json.loads(sys.argv[1]);sys.exit(0 if time.time()-d.get('synced',0)<900 else 1)" "$info" || { echo "REFUSED: no sync in the last 15 minutes. Run: bash tools/vast.sh sync $id   (or pass --nothing-to-save \"<reason>\")" >&2; exit 1; }
  fi
  vastai destroy instance "$id" -y
  cost=$(python3 -c "import json,sys,time;d=json.loads(sys.argv[1]);print(round((time.time()-d['started'])/3600*d['price']+0.005,2))" "$info")
  reg down "$id"
  ./h budget spend --actor run-operator --kind gpu --usd "$cost" --note "vast.ai instance $id, estimated from uptime; reconcile with the vast.ai invoice" >/dev/null
  echo "instance $id destroyed; recorded \$$cost of GPU spend. Confirm it is gone: vastai show instances" ;;
*)
  sed -n '2,7p' "$0"; exit 1 ;;
esac
