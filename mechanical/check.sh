#!/bin/sh
# Judge every claim of every case, all at once.  A document that does not solve, a freedom left in
# one, or a claim that is anything but held fails.
SOLVENTC=${SOLVENTC:-solventc}
cd "$(dirname "$0")" || exit 1

one() {
    out=$("$SOLVENTC" --no-progress "$@" 2>&1) || { echo "$out"; echo "FAIL $*"; return 1; }
    echo "$out" | grep -qE 'DOF 0(;|$)' || { echo "FAIL $*: not fully constrained"; return 1; }
    claims=$(echo "$out" | grep '^  claim ')
    bad=$(echo "$claims" | grep -vE ' — (holds|theorem|sampled success)')
    if [ -n "$bad" ]; then echo "$bad"; echo "FAIL $*"; return 1; fi
    echo "ok   $* ($(echo "$claims" | wc -l | tr -d ' ') claims)"
}

pids=
run() { one "$@" & pids="$pids $!"; }

run bikelight/dims.sv
run --set checks=1 compact.sv
run --set checks=1 standard.sv
run --set checks=1 longrun.sv
run --set bar_d=25.4mm compact.sv
run --set bar_d=22.2mm compact.sv

st=0
for p in $pids; do wait "$p" || st=1; done
exit $st
