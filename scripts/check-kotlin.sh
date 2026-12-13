#!/usr/bin/env bash
# Tries the Java agent on a Kotlin program: data classes, an object, an extension function, when,
# map and let. Run scripts/build.sh first. Needs kotlinc (with its kotlin-stdlib.jar next to it);
# without it the check is skipped.
set -euo pipefail
cd "$(dirname "$0")/.."
W="${LUPA_WORKSPACE:-$(cd .. && pwd)}"   # folder that holds the sibling Lupa repositories
command -v kotlinc >/dev/null 2>&1 || { echo "SKIP: kotlinc is not installed"; exit 0; }
STDLIB="$(dirname "$(readlink -f "$(command -v kotlinc)")")/../lib/kotlin-stdlib.jar"
[ -f "$STDLIB" ] || { echo "SKIP: kotlin-stdlib.jar was not found next to kotlinc"; exit 0; }
OUT=$PWD/build/kotlin-check
rm -rf "$OUT" && mkdir -p "$OUT/classes"
kotlinc -jvm-target 17 -d "$OUT/classes" "$W/lupa-examples/kotlin-demo/src/Main.kt" 2>/dev/null
export HOME="$OUT/home"; mkdir -p "$HOME"
KEY=kotlinkey_0123456789
TOKEN=admintoken_0123456789
java -jar build/lupa-server.jar --port 7424 --data "$OUT/data" --agent-key "$KEY" --user admin:$TOKEN > "$OUT/server.log" 2>&1 &
PIDS="$!"
trap 'kill $PIDS 2>/dev/null || true; pkill -f "kotlin-check-marker" 2>/dev/null || true' EXIT
sleep 1.5
build/lupa-agent/lupa run --server http://127.0.0.1:7424 --key $KEY --app kotlin-demo -- \
  java -Dkotlin-check-marker=1 -cp "$OUT/classes:$STDLIB" demo.MainKt 200 > "$OUT/app.log" 2>&1 &
PIDS="$PIDS $!"
sleep 7
python3 - "$TOKEN" <<'PY'
import json, re, sys, time, urllib.request
token = sys.argv[1]

def call(path, method="GET", body=None):
    request = urllib.request.Request("http://127.0.0.1:7424" + path, method=method, data=json.dumps(body).encode() if body else None,
                                     headers={"Authorization": "Bearer " + token})
    with urllib.request.urlopen(request) as answer:
        return json.loads(answer.read().decode() or "null")

def fail(why):
    print("FAIL: " + why)
    sys.exit(1)

def watch(**spec):
    return call("/probes", "POST", dict(app="kotlin-demo", maxHits=20, **spec))["id"]

if not any(app["app"] == "kotlin-demo" and any(agent["online"] for agent in app["agents"]) for app in call("/apps")):
    fail("the Kotlin program did not connect")
block = watch(kind="line", line=29, endLine=35, **{"class": "demo.MainKt"})
discount = watch(kind="line", line=17, endLine=26, **{"class": "demo.MainKt"})
errors = watch(kind="exception", **{"class": "demo.Coupons"})
lambda_lines = watch(kind="line", line=58, endLine=59, **{"class": "demo.MainKt"})
through_let = watch(kind="exception", **{"class": "demo.MainKt"})
time.sleep(14)

def events(probe):
    return call("/events?app=kotlin-demo&limit=500&probe=" + probe)

shown = events(block)
if not any(e["location"] == "MainKt:30" and 'basket=Basket{customer="' in e["text"] for e in shown):
    fail("a data class was not shown field by field: " + json.dumps(shown[:2])[:400])
if not {"MainKt:31", "MainKt:32", "MainKt:33", "MainKt:34"} <= {e["location"] for e in shown}:
    fail("the lines of a function with map and let were not all captured: " + json.dumps(sorted({e["location"] for e in shown})))
# The lines of a lambda given to an inline function, and an exception that passes through one: the compiler
# copies the function in with variables of its own ("$i$f$map", "destination$iv$iv"), which nobody wrote.
inlined, passed = events(lambda_lines), events(through_let)
if not any(e["location"] == "MainKt:59" and "price=" in e["text"] and "item=Item{" in e["text"] for e in inlined):
    fail("the variables inside map were not shown: " + json.dumps([e["text"] for e in inlined[:3]])[:600])
if not any("it=\" spring1O \"" in e["text"] for e in passed):
    fail("the variable inside let was not shown with the exception: " + json.dumps([e["text"] for e in passed[:3]])[:600])
made_up = sorted({name for e in inlined + passed for name in re.findall(r"[\w$]*\$iv\b|\$i\$[\w$-]+", e["text"])})
if made_up:
    fail("the compiler's helper variables were listed: " + ", ".join(made_up))
branches = {e["location"] for e in events(discount)}
if not {"MainKt:19", "MainKt:20", "MainKt:23", "MainKt:24"} & branches or "MainKt:24" not in branches:
    fail("the branches of a when and the VIP line were not captured: " + json.dumps(sorted(branches)))
raised = events(errors)
if not any(e["text"].startswith("java.lang.IllegalArgumentException: unknown coupon") and "code=\" spring1O \"" in e["text"] for e in raised):
    fail("an exception thrown inside an object was reported as " + json.dumps([e["text"][:200] for e in raised[:2]]))
print("OK: a Kotlin program is watched: data classes, an object, an extension function, when, map and let; "
      "lines, blocks and exceptions are captured with their values, without the compiler's helper variables")
PY
