#!/usr/bin/env bash
# Starts the three stand-in systems for Day 8 in the background, in your own Cloud Shell:
#   ClaimDesk on port 8001, CustomerHub on port 8002, PolicyMaster on port 8003.
# The fourth system, Finance, is not a program: it is a file in the finance-drop folder.
# Safe to run again: it stops the old copies first. To stop them:  bash start-systems.sh stop
set -uo pipefail
cd "$(dirname "$0")"

pkill -f "day-08/systems/" 2>/dev/null || true
if [ "${1:-}" = "stop" ]; then
  echo "Stopped the Day 8 systems."
  exit 0
fi
sleep 1

mkdir -p logs
for s in "claimdesk 8001" "customerhub 8002" "policymaster 8003"; do
  set -- $s
  nohup python3 "$PWD/systems/$1.py" "$2" > "logs/$1.log" 2>&1 &
done

# Wait until each one answers (up to 10 seconds each)
check() {
  for i in $(seq 1 20); do
    curl -s -o /dev/null "$2" && return 0
    sleep 0.5
  done
  echo "$1 did not start. Look in ~/fde/days/day-08/logs/ for the error, then run this script again."
  exit 1
}
check ClaimDesk "http://localhost:8001/claims"
check CustomerHub "http://localhost:8002/customers/CUST-5101"
check PolicyMaster "http://localhost:8003/health"

echo "Ready. ClaimDesk is on port 8001, CustomerHub on 8002, PolicyMaster on 8003."
echo "The finance file is in ~/fde/days/day-08/finance-drop/"
