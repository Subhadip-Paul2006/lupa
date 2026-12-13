#!/usr/bin/env bash
# Builds build/lupa-agent.jar, build/lupa-server.jar and the examples with nothing but a JDK (17 or newer).
# The Maven build in agent-java/pom.xml is the regular way; this script is the quick path.
set -euo pipefail
cd "$(dirname "$0")/.."
W="${LUPA_WORKSPACE:-$(cd .. && pwd)}"   # folder that holds the sibling Lupa repositories

ASM_VERSION=9.11.1
LIB_DIR="${ASM_DIR:-build/lib}"
mkdir -p build/lib

for artifact in asm asm-tree asm-commons; do
  jar_file="$LIB_DIR/$artifact-$ASM_VERSION.jar"
  if [ ! -f "$jar_file" ]; then
    echo "downloading $artifact $ASM_VERSION"
    path="org/ow2/asm/$artifact/$ASM_VERSION/$artifact-$ASM_VERSION.jar"
    # Maven Central answers 429 when many runners share an address: try each host with backoff.
    for base in https://repo.maven.apache.org/maven2 https://repo1.maven.org/maven2; do
      if curl -fsSL --connect-timeout 10 --retry 5 --retry-delay 5 --retry-max-time 60 --retry-all-errors \
        -o "$jar_file.tmp" "$base/$path"; then
        mv "$jar_file.tmp" "$jar_file"
        break
      fi
    done
    if [ ! -f "$jar_file" ]; then
      echo "FAILED: could not download $artifact $ASM_VERSION from Maven Central" >&2
      exit 1
    fi
  fi
done
ASM="$LIB_DIR/asm-$ASM_VERSION.jar"
TREE="$LIB_DIR/asm-tree-$ASM_VERSION.jar"
COMMONS="$LIB_DIR/asm-commons-$ASM_VERSION.jar"

rm -rf build/agent build/server build/demo build/edge build/tools
mkdir -p build/agent build/server build/demo build/edge

javac --release 17 -Xlint:all -cp "$ASM:$TREE:$COMMONS" -d build/agent \
  $W/lupa-protocol/src/main/java/dev/lupa/protocol/*.java $W/lupa-agent-java/src/main/java/dev/lupa/agent/*.java
(cd build/agent && unzip -qo "../../$ASM" 'org/*' && unzip -qo "../../$TREE" 'org/*' \
  && unzip -qo "../../$COMMONS" 'org/objectweb/asm/commons/JSRInlinerAdapter*')

# The agent shares a class path with the application, so its copy of ASM is moved to a private
# package. Otherwise an application with its own ASM would be handed the agent's version.
mkdir -p build/tools
javac --release 17 -cp "$ASM:$COMMONS" -d build/tools $W/lupa-agent-java/src/build/java/dev/lupa/build/Relocate.java
java -cp "$ASM:$COMMONS:build/tools" dev.lupa.build.Relocate build/agent

cat > build/manifest.txt <<'MANIFEST'
Premain-Class: dev.lupa.agent.LupaAgent
Agent-Class: dev.lupa.agent.LupaAgent
Main-Class: dev.lupa.agent.LupaCli
Can-Retransform-Classes: true
MANIFEST
jar cfm build/lupa-agent.jar build/manifest.txt -C build/agent .

# One agent for every language: a launcher, the part that lives in a JVM and the part that lives in Python.
rm -rf build/lupa-agent && mkdir -p build/lupa-agent/python
cp $W/lupa-agent-java/bin/lupa build/lupa-agent/lupa && chmod +x build/lupa-agent/lupa
cp build/lupa-agent.jar build/lupa-agent/lupa-agent.jar
cp -r $W/lupa-agent-python/lupa_agent build/lupa-agent/python/lupa_agent
find build/lupa-agent -name __pycache__ -type d -prune -exec rm -rf {} +
# the same Python part as one file, which is what is handed to a Python program that is already running
(cd build/lupa-agent/python && rm -f lupa-agent-python.zip && zip -qr lupa-agent-python.zip lupa_agent -x 'lupa_agent/boot/*')
(cd build && rm -f lupa-agent.zip && zip -qr lupa-agent.zip lupa-agent)

# The server needs nothing but the JDK.
javac --release 17 -Xlint:all -d build/server \
  $W/lupa-protocol/src/main/java/dev/lupa/protocol/*.java $(find $W/lupa-server/src/main/java -name '*.java')
cp -r $W/lupa-server/src/main/resources/. build/server/
# the server carries the agent, to connect programs running on its own machine from the web screen
mkdir -p build/server/dev/lupa/server/agent && cp build/lupa-agent.jar build/lupa-agent/python/lupa-agent-python.zip build/server/dev/lupa/server/agent/
printf 'Main-Class: dev.lupa.server.LupaServer\n' > build/server-manifest.txt
jar cfm build/lupa-server.jar build/server-manifest.txt -C build/server .

# -g keeps local variable names, which Lupa needs in order to show them.
javac --release 17 -g -d build/demo $W/lupa-examples/plain-demo/src/demo/*.java
javac --release 17 -g -d build/edge $W/lupa-examples/edge-cases/src/edge/*.java

echo "built build/lupa-agent.jar, build/lupa-server.jar and the demo in build/demo"
