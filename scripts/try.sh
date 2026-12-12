#!/usr/bin/env bash
# One command to see Lupa working: gets the other repositories, builds everything, and starts the
# server with the demo connected to it. Needs git and a JDK 17 or newer. Ctrl+C stops both.
# PORT changes the port (default 7400). In GitHub Codespaces this runs by itself.
set -euo pipefail
cd "$(dirname "$0")/.."
PORT="${PORT:-7400}"
W="${LUPA_WORKSPACE:-$(cd .. && pwd)}"
export LUPA_WORKSPACE="$W"
command -v javac >/dev/null || { echo "Lupa needs a JDK, version 17 or newer (javac was not found)" >&2; exit 1; }
for repo in lupa-protocol lupa-agent-java lupa-server lupa-agent-python lupa-examples; do
  [ -d "$W/$repo" ] || { echo "getting $repo"; git clone -q "https://github.com/uselupa/$repo.git" "$W/$repo"; }
done
echo "building (about a minute the first time)"
./scripts/build.sh > build-try.log 2>&1 || { cat build-try.log; exit 1; }
rm -f build-try.log

T=build/try; mkdir -p "$T"
KEY=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
pids=(); trap 'kill "${pids[@]}" 2>/dev/null || true' EXIT
java -jar build/lupa-server.jar --port "$PORT" --data "$T/data" --agent-key "$KEY" --sources "$W/lupa-examples/plain-demo" > "$T/server.log" 2>&1 & pids+=($!)
for _ in $(seq 1 40); do curl -fs "http://127.0.0.1:$PORT/health" >/dev/null 2>&1 && break; kill -0 "${pids[0]}" 2>/dev/null || { cat "$T/server.log"; exit 1; }; sleep 0.5; done
LUPA_SERVER="http://127.0.0.1:$PORT" LUPA_AGENT_KEY="$KEY" ./build/lupa-agent/lupa run --app orders java -cp build/demo demo.DemoApp > "$T/demo.log" 2>&1 & pids+=($!)

URL="http://127.0.0.1:$PORT"
[ -n "${CODESPACE_NAME:-}" ] && URL="https://$CODESPACE_NAME-$PORT.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
echo
echo "Lupa is running with a demo shop connected:  $URL"
grep -i "setup code" "$T/server.log" || echo "Sign in with the account you made before (delete $T/data to start over)."
cat <<'TEXT'

  1. Open the address and create the first account with the setup code.
  2. Search for OrderService, drag over lines 9 to 19 and press "Watch these lines".
  3. VIP customers get too much discount. Can you see why?

Ctrl+C stops it. Found something odd? https://github.com/uselupa/lupa/issues/new/choose
TEXT
wait "${pids[0]}"
