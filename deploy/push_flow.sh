#!/usr/bin/env bash
# Copies every FINISHED recorder day (folder with a _done marker) into the data clone and pushes to GitHub. Safe to run any time, any number of times:
# it only adds files, retries on network errors, and catches up on days missed earlier (VPS was off, GitHub was down...).
# Run by the systemd timer flow-push.timer (weekdays 15:45 + 18:00 + a morning catch-up); can also be run by hand.
set -uo pipefail
SRC=${SRC:-/opt/risk-recorder/data/flow}; REPO=${REPO:-/root/Nifty-Live-Bid-Ask-Futures-Data-Fetcher}
export GIT_SSH_COMMAND=${GIT_SSH_COMMAND:-"ssh -i /root/.ssh/flow_recorder_ed25519 -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"}
cd "$REPO" || { echo "no clone at $REPO"; exit 1; }
BR=$(git branch --show-current); mkdir -p data/flow
git pull --rebase --autostash -q origin "$BR" 2>&1 | tail -2 || true
for d in "$SRC"/20*; do
  [ -e "$d/_done" ] || continue; b=$(basename "$d"); mkdir -p "data/flow/$b"; cp -n "$d"/*.gz "data/flow/$b/" 2>/dev/null || true
done
git add data/flow
if git diff --cached --quiet; then echo "$(date -Is) nothing new"; exit 0; fi
git -c user.name="flow-recorder" -c user.email="flow-recorder@users.noreply.github.com" commit -qm "Order-flow data $(date +%F)"
for i in 1 2 3 4; do
  if git push -q origin "$BR"; then echo "$(date -Is) pushed"; exit 0; fi
  sleep $((i * 20)); git pull --rebase --autostash -q origin "$BR" 2>&1 | tail -1
done
echo "$(date -Is) PUSH FAILED (data is safe on the VPS; will retry at the next timer run)"; exit 1
