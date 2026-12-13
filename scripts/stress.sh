#!/usr/bin/env bash
# Puts an exception watch on every class of the jars you name and reports how many the JVM
# accepts. Nothing in the jars is run. Use it on your own application's jars before trusting
# Lupa with them. Run scripts/build.sh first.
#
#   scripts/stress.sh path/to/app.jar path/to/lib/*.jar
#
# The time per class grows with the number of classes already loaded, so check a few thousand
# classes per run rather than everything at once. Include the jars your classes depend on.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
W="${LUPA_WORKSPACE:-$(cd "$root/.." && pwd)}"   # folder that holds the sibling Lupa repositories
if [ "$#" -eq 0 ]; then
  echo "usage: scripts/stress.sh <jar>..."; exit 2
fi
ASM_VERSION=9.11.1
LIB_DIR="${ASM_DIR:-$root/build/lib}"
mkdir -p "$root/build/stress"
javac --release 17 -cp "$root/build/agent" -d "$root/build/stress" \
  "$W/lupa-agent-java/src/stress/java/dev/lupa/agent/StressCheck.java"
cp -r "$root/build/agent/." "$root/build/stress/"
cat > "$root/build/stress-manifest.txt" <<'MANIFEST'
Premain-Class: dev.lupa.agent.StressCheck
Can-Retransform-Classes: true
MANIFEST
jar cfm "$root/build/lupa-stress.jar" "$root/build/stress-manifest.txt" -C "$root/build/stress" .
exec java -Xmx2g -Xss4m -javaagent:"$root/build/lupa-stress.jar" -cp "$root/build/lupa-stress.jar" \
  dev.lupa.agent.StressCheck "$@"
