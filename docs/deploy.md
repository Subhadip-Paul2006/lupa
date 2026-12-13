# Running Lupa for a team

This page takes you from the built jars to a server that several people use against several
instances of an application. For a first try on one machine, the README is enough.

## 1. Start the server

With a JDK, `java -jar lupa-server.jar --data /var/lib/lupa` is enough: people then create accounts
in the web screen, starting with the setup code the server prints, and the server makes an agent key
and keeps it in the data folder. To set people and the key yourself:

```bash
export LUPA_USERS='aysel:a-long-secret-token,murad:another-long-token:orders+billing,auditor:a-third-long-token:*:read'
export LUPA_AGENT_KEY='a-long-secret-shared-with-agents'
java -jar lupa-server.jar --data /var/lib/lupa
```

Or with Docker, from the repository root after `scripts/build.sh`:

```bash
docker compose up --build          # LUPA_USERS and LUPA_AGENT_KEY are optional
```

The server listens on `127.0.0.1:7400`. Open that address in a browser for the web screen, or use
the command line. Check it with `curl http://127.0.0.1:7400/health`.

## 2. People and tokens

People sign in to the web screen with a name and a password. Open the server's address; the first
time it asks for a setup code, which the server prints when it starts with no account yet. The
first account can do everything and adds the others on the People tab.

Tokens are for the command line and scripts. A token user is `name:token[:apps[:read]]`.

| Entry | Meaning |
|-------|---------|
| `aysel:TOKEN` | Sees and changes every application, and reads the audit log. |
| `murad:TOKEN:orders+billing` | Sees and changes only `orders` and `billing`. No audit log. |
| `auditor:TOKEN:*:read` | Sees every application and the audit log; cannot create or remove probes. |

Tokens need at least 16 characters. Generate them, for example with `openssl rand -hex 24`.

Put the users in a file, one per line, and start the server with `--users-file /etc/lupa/users`.
The server reads the file again when it changes: adding or removing a line takes effect within a
few seconds, without a restart. Keep the file readable by the server's user only.

## 3. Connect the application's instances

Add the agent to each instance, with the same application name on all of them:

```bash
java -javaagent:/opt/lupa/lupa-agent.jar=server=https://lupa.internal.example,app=orders,stderr=off \
     -jar orders.jar
```

Where the start command is fixed, as in most container platforms, put the same option in the
`JAVA_TOOL_OPTIONS` environment variable: `-javaagent:/opt/lupa/lupa-agent.jar=server=...,app=orders`.
A Spring Boot application can use the starter instead and needs no option at all.

Pass the agent key through the environment (`LUPA_AGENT_KEY`) rather than on the command line,
where other users of the machine could read it. `stderr=off` keeps captured values out of the
application's own logs; they are then only available through the server.

Other useful agent options: `mask=iban:salary` adds names whose values are never shown, and
`token=...` (or `LUPA_LOCAL_TOKEN`) protects the agent's local control endpoint.

## 4. Reaching the server from other machines

Give the server a certificate and it speaks HTTPS itself:

```bash
LUPA_TLS_PASSWORD=... java -jar lupa-server.jar --bind 0.0.0.0 --tls-keystore /etc/lupa/server.p12
```

The keystore is PKCS12. If the certificate comes from a private authority, the application's JVM
must trust it (`-Djavax.net.ssl.trustStore=...`), or the agent cannot connect.

Without `--tls-keystore` the server speaks plain HTTP. Then do not expose it directly: put a reverse
proxy in front that terminates TLS, and let both people and agents use the `https://` address. With nginx:

```nginx
server {
    listen 443 ssl;
    server_name lupa.internal.example;
    ssl_certificate     /etc/ssl/lupa.crt;
    ssl_certificate_key /etc/ssl/lupa.key;
    location / { proxy_pass http://127.0.0.1:7400; }
}
```

## 5. Data and backup

Everything is in the data directory as plain text, one JSON object per line:

| File | Content |
|------|---------|
| `probes.jsonl` | Probes that exist now. |
| `events.jsonl` | Captured values. The server keeps the newest 100,000 (`--keep-events`) and drops older ones. |
| `requests.jsonl` | Web requests that applications reported. Kept 5 days by default (`--request-days`, or set by an administrator on the Requests screen), newest 50,000 (`--keep-requests`). |
| `request-settings.jsonl` | Days requests are kept, and which applications have request storing switched off. |
| `masking-settings.jsonl` | The names whose values are hidden, as set on the Settings page. Starts empty. |
| `audit.jsonl` | Who created, removed and read what. Only ever appended. |
| `accounts.jsonl` | People of the web screen, with password hashes. Keep it private. |

Copying the directory is a complete backup. The server keeps the latest 5,000 events and 2,000
audit entries in memory and serves those; older lines stay in the files.

## What this setup does not give you yet

- Single sign-on. Users are tokens.
- High availability. One server process; agents keep retrying while it is down and lose nothing
  they are still holding in memory (the latest 200 events each).

## 6. Kubernetes

Deploy the server into a Kubernetes cluster with a Deployment, Service, PersistentVolumeClaim for the
data folder, and a Secret for the agent key:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: lupa
---
apiVersion: v1
kind: Secret
metadata:
  name: lupa-agent-key
  namespace: lupa
type: Opaque
data:
  key: <base64-encoded-agent-key>
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: lupa-data
  namespace: lupa
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: lupa-server
  namespace: lupa
spec:
  replicas: 1
  strategy:
    type: Recreate
  selector:
    matchLabels:
      app: lupa-server
  template:
    metadata:
      labels:
        app: lupa-server
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 999
        runAsGroup: 999
        fsGroup: 999
      containers:
        - name: lupa-server
          image: ghcr.io/uselupa/lupa-server:v0.40.0
          env:
            - name: LUPA_AGENT_KEY
              valueFrom:
                secretKeyRef:
                  name: lupa-agent-key
                  key: key
          ports:
            - containerPort: 7400
          livenessProbe:
            httpGet:
              path: /health
              port: 7400
            initialDelaySeconds: 5
            periodSeconds: 10
          readinessProbe:
            httpGet:
              path: /health
              port: 7400
            initialDelaySeconds: 5
            periodSeconds: 10
          volumeMounts:
            - name: lupa-data
              mountPath: /home/lupa/data
      volumes:
        - name: lupa-data
          persistentVolumeClaim:
            claimName: lupa-data
---
apiVersion: v1
kind: Service
metadata:
  name: lupa-server
  namespace: lupa
spec:
  selector:
    app: lupa-server
  ports:
    - name: http
      port: 7400
      targetPort: 7400
  type: ClusterIP
```

The server is reachable at `lupa-server.lupa.svc.cluster.local:7400` from any pod in the cluster, in any namespace.
With this manifest the server speaks plain HTTP inside the cluster.

No `LUPA_USERS` is set, so no tokens are in the Deployment. The first account is created in the web screen
with the setup code the server prints when it starts with no account yet; read it with
`kubectl logs -n lupa deployment/lupa-server`.

The image runs as the non-root `lupa` user (uid and gid 999 in `v0.40.0`). A fresh volume is often owned by
root, so the pod sets `fsGroup: 999`: the kubelet makes the data volume writable by that group before the
server starts. One replica with `strategy: Recreate` keeps two pods from sharing the data folder.

Agents are started with the same agent key, as `key=...` in the javaagent option or through the
`LUPA_AGENT_KEY` environment variable in the application's pod:

```bash
java -javaagent:/opt/lupa/lupa-agent.jar=server=http://lupa-server.lupa.svc.cluster.local:7400,app=orders,key=<key-from-secret>,stderr=off \
     -jar orders.jar
```

or, without changing the start command, in the container of the application's Deployment:

```yaml
env:
  - name: LUPA_AGENT_KEY
    valueFrom:
      secretKeyRef:
        name: lupa-agent-key
        key: key
  - name: JAVA_TOOL_OPTIONS
    value: "-javaagent:/opt/lupa/lupa-agent.jar=server=http://lupa-server.lupa.svc.cluster.local:7400,app=orders,stderr=off"
```

A pod can only read a Secret of its own namespace, so an application outside `lupa` needs a copy of
`lupa-agent-key` in its namespace. In both cases `lupa-agent.jar` has to be in the application's container.

Check connectivity with:

```bash
curl http://lupa-server.lupa.svc.cluster.local:7400/health
```

Traffic from outside the cluster should go through an Ingress with TLS: the Ingress terminates TLS and
forwards plain HTTP to the Service. Agents outside the cluster cannot resolve the `.svc.cluster.local`
name, so they use that Ingress address (`https://...`) instead; for a quick try,
`kubectl port-forward -n lupa svc/lupa-server 7400:7400` and `http://127.0.0.1:7400` works too.

`LUPA_DISCOVER` is not covered by this setup: it finds programs in other containers on a single Docker
host, as below. In Kubernetes, start the agent in the application's own pod, as above.

## Programs in Docker containers

A container has its own process numbers and its own files, so a program in one is not seen from
another container, and the agent's file is not there to be loaded. Lupa gets past both when it is
allowed to see the whole machine: it finds the Java programs in every container, puts the agent
into the chosen container's `/tmp` and loads it into the running program. The other containers are
not changed and not restarted.

If the Lupa server itself runs in Docker, give its container that view. In its compose file:

```yaml
services:
  lupa-server:
    pid: host            # see every process on the machine
    privileged: true     # look into the other containers
    user: root
    environment:
      LUPA_DISCOVER: "on"
      LUPA_PUBLIC_URL: http://172.17.0.1:7400   # how the other containers reach this one
    ports:
      - "127.0.0.1:7400:7400"     # for you, through an SSH tunnel or a proxy
      - "172.17.0.1:7400:7400"    # for the other containers on this machine
```

`172.17.0.1` is Docker's bridge address on most machines; check with `ip -4 addr show docker0`.
The image needs a full JDK, not a JRE. Then open the web screen: the programs are listed with the
container they run in, and Connect does the rest.

If the server runs elsewhere, run `sudo ./lupa-agent/lupa agent --server URL --key KEY` on the
Docker machine instead, with an address the containers can reach.

Python programs in containers are found and connected the same way when they run Python 3.14 or
newer and have not switched off remote debugging; the Lupa image then also needs `nsenter`
(util-linux), which the usual base images have.

What it needs from the program: a normal JVM (attach not switched off, the `java.instrument`
module present) and a writable `/tmp`. What it means for security: that container can enter every
process on the machine, and whoever may change every application in Lupa can put the agent into
any Java program there. Use it where that is acceptable, such as a staging machine. Where it is
not, start the program with the agent instead: mount `lupa-agent.jar` into the container and set
`JAVA_TOOL_OPTIONS=-javaagent:/lupa/lupa-agent.jar=server=URL,app=NAME,key=KEY,stderr=off`.

Checked with the kernel's namespaces standing in for a container (`scripts/check-container.sh`),
including a program running as another user. Not yet checked on a real Docker machine.
