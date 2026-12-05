#!/usr/bin/env bash
# One-shot installer. Run as root on the VPS from this repo's folder:   bash deploy/install.sh
# Safe to run again (it is how you update, too). Needs the risk guard to be installed already (it reuses its saved login token).
set -euo pipefail
cd "$(dirname "$0")/.."
REPO_DIR=/root/Nifty-Live-Bid-Ask-Futures-Data-Fetcher; KEY=/root/.ssh/flow_recorder_ed25519
id riskguard >/dev/null 2>&1 || { echo "user 'riskguard' not found - install the risk guard first"; exit 1; }
echo "== 1/6 files"; mkdir -p /opt/risk-recorder/data; cp groww_flow_recorder.py deploy/push_flow.sh /opt/risk-recorder/; chmod +x /opt/risk-recorder/push_flow.sh; chown -R riskguard /opt/risk-recorder/data
echo "== 2/6 self-test"; python3 -I /opt/risk-recorder/groww_flow_recorder.py --selftest | grep -E "PASS|FAIL" | tail -3
echo "== 3/6 services"; cp deploy/groww-flow-recorder.service deploy/flow-push.service deploy/flow-push.timer /etc/systemd/system/; systemctl daemon-reload
systemctl enable --now groww-flow-recorder flow-push.timer >/dev/null; systemctl restart groww-flow-recorder
echo "== 4/6 GitHub push key"; mkdir -p /root/.ssh; chmod 700 /root/.ssh
[ -f "$KEY" ] || ssh-keygen -t ed25519 -N "" -C "flow-recorder-vps" -f "$KEY" >/dev/null
echo "== 5/6 repo clone for pushing (over SSH)"
if [ ! -d "$REPO_DIR/.git" ]; then
  if ! GIT_SSH_COMMAND="ssh -i $KEY -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new" git clone -q git@github.com:dr8157/Nifty-Live-Bid-Ask-Futures-Data-Fetcher.git "$REPO_DIR" 2>/dev/null; then
    echo; echo "!! GitHub does not accept the VPS key yet. Do this ONCE, then run   bash deploy/install.sh   again:"
    echo "   GitHub -> repo Nifty-Live-Bid-Ask-Futures-Data-Fetcher -> Settings -> Deploy keys -> Add deploy key"
    echo "   Title: vps   Key: (paste the line below)   tick 'Allow write access'   -> Add key"; echo; cat "$KEY.pub"; echo
    echo "(recorder is already running; only the daily GitHub upload waits for this)"; exit 0
  fi
fi
echo "== 6/6 push test"; /opt/risk-recorder/push_flow.sh || true
echo; echo "DONE. Recorder status:"; systemctl is-active groww-flow-recorder; systemctl list-timers flow-push.timer --no-pager | head -3
