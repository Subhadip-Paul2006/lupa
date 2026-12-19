<p align="center">
  <a href="https://github.com/uselupa/lupa"><img alt="Lupa: watch any line of a running program. No redeploy, no restart. Latest release, build status, stars and license inside." src="https://raw.githubusercontent.com/uselupa/lupa/assets/hero.svg" width="960"></a>
</p>

<p align="center">
  <img alt="Demo: the log says the order was charged ok. In Lupa, open OrderService, drag over its lines, and the real values arrive: the discount goes from 16 to 80 on the line that multiplies by the quantity." src="docs/img/demo.gif" width="900">
</p>

<p align="center">
  <a href="https://github.com/uselupa/lupa#start-in-a-minute"><img alt="Quick start" src="docs/brand/buttons/quick-start.svg" height="40"></a>
  <a href="https://github.com/uselupa/lupa/releases/latest"><img alt="Download" src="docs/brand/buttons/download.svg" height="40"></a>
  <a href="https://github.com/uselupa/lupa/stargazers"><img alt="Star Lupa on GitHub" src="docs/brand/buttons/star.svg" height="40"></a>
  <a href="https://github.com/uselupa/lupa/blob/main/docs/try-it.md"><img alt="Docs" src="docs/brand/buttons/docs.svg" height="40"></a>
</p>

Production misbehaves and the logs do not say why. The usual answer is to add a log line, build,
deploy, wait, and hope the bug comes back. **Lupa skips all of that.** Open the class in your
browser, drag over the lines you suspect, and watch what every variable was on each run. The program
keeps running. Nothing is rebuilt, nothing is restarted, and when you stop watching the class goes
back to its original code.

## Contributors

The people who make Lupa. The empty place is yours.

<a href="https://github.com/uselupa/lupa/graphs/contributors"><img alt="The people who have contributed to Lupa" src="https://raw.githubusercontent.com/uselupa/lupa/community/wall.svg"></a>

**Want to join?** Comment on an issue and it is yours. You do not need to know the whole project.

| You know… | Start with |
|---|---|
| Nothing about Lupa yet | [Good first issues](https://github.com/search?q=org%3Auselupa+is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22good+first+issue%22&type=issues) |
| Java or Kotlin | [Server](https://github.com/search?q=org%3Auselupa+is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22area%3A+server%22&type=issues) · [Java agent](https://github.com/search?q=org%3Auselupa+is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22area%3A+java+agent%22&type=issues) |
| Python | [Python agent](https://github.com/search?q=org%3Auselupa+is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22area%3A+python+agent%22&type=issues) |
| HTML, CSS or JavaScript | [Web screen](https://github.com/search?q=org%3Auselupa+is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22area%3A+web+screen%22&type=issues) |
| Docker, CI or packaging | [Build and release](https://github.com/search?q=org%3Auselupa+is%3Aissue+is%3Aopen+no%3Aassignee+label%3A%22area%3A+build+and+release%22&type=issues) |

[Roadmap](https://github.com/orgs/uselupa/projects/2) · [How to contribute](https://github.com/uselupa/.github/blob/main/CONTRIBUTING.md) · [Slack](https://join.slack.com/t/uselupa/shared_invite/zt-4kc141ph1-OQWnCgz~rBDsYgsae9HKsw)

## Why Lupa

- **No redeploy.** Attach to a program that is already running and look inside it within seconds.
- **Built for any language.** Lupa speaks one language-neutral protocol, so every language can get
  an agent. Java and Python are supported today; more languages are on the way.
- **One agent for Java and Python.** The same server, the same screen and the same launcher for
  both. Kotlin is checked on every release; other JVM languages go through the same agent but are not tested yet.
- **Run by run.** See which lines ran, which did not, and what each variable was on every pass,
  not a pile of log lines to piece together.
- **Safe to point at real traffic.** Expressions are read-only, the names you list are masked before
  their values leave the program, every watch expires on its own, and an exception is never swallowed.
- **Yours.** Open source under Apache 2.0, one jar to run, your data stays on your machine.

## Start in a minute

```bash
java -jar lupa-server.jar
```

The server prints a setup code and the exact line that connects a program. Open
http://127.0.0.1:7400, create the first account, pick a running program from the list and press
Connect. To start a program already connected, log in once and put `lupa run` in front of the
command you use:

```bash
lupa login --server http://127.0.0.1:7400 --key KEY     # once per machine (~/.lupa/config, readable only by you)
lupa run java -jar my-app.jar                           # the app is named after the current folder
lupa run --app orders uvicorn main:app                  # or give it a name
```

The web screen has a "Connect an application" page where you choose the language, the framework
and where it runs (a machine, Docker, Compose, Kubernetes) and copy a line with the address and key
already filled in. More in [Install](#install), or run the bundled demo in
[two minutes](#try-it-in-two-minutes).

<p align="center">
  <img alt="The Connect screen: programs running on this machine, and a line to copy for every other case" src="docs/img/connect.png" width="900">
</p>

## What you can watch

| Watch | What it does |
|---|---|
| **Lines** | Name a line, or drag over a block, and see the variables there on every run |
| **Exceptions** | Watch a class: when an exception leaves one of its methods, you get the variables of every method it passed through |
| **Conditions** | Report a line only when a condition is true, for example `order.total < 0` |
| **Requests** | Java web applications on a servlet container (Spring Boot, Tomcat, Jetty): the address, result, time and, for a failed request, the exception and stack, kept for 5 days |
| **Many instances** | Every instance of an application joins under one name; see where each run happened |
| **Teams** | Accounts and roles: who may watch, who may only read |
| **Your editor** | An IntelliJ IDEA plugin and a Spring Boot starter |

## How it compares

| | Needs a redeploy | Stops the program | Shows variable values | Self-hosted |
|---|:---:|:---:|:---:|:---:|
| Add a log line | yes | no | only what you logged | n/a |
| Debugger with breakpoints | no | **yes** | yes | n/a |
| Logs, metrics and tracing | no | no | usually not | varies |
| **Lupa** | **no** | **no** | **yes, at the line you pick** | **yes** |

## Safe by default

A tool that touches running code has to be conservative, so Lupa is built to be:

- **Read-only.** Only variables and fields can be read. Method calls are rejected, so looking at a
  value can never run your code.
- **Hides what you tell it to.** The server starts with an empty list: until whoever runs it lists names on
  its Settings page (`password`, `token`, `cardNumber`, `email` and so on), captured values are shown as they
  are. Listed values are masked before they leave the program. Fill in the list before you watch real traffic.
- **Short-lived.** Every watch expires after a number of hits or a time limit.
- **Cheap.** An idle agent costs nothing measurable; a watched line adds about 60 nanoseconds per
  run until it expires. See [What it costs](#what-it-costs) and run `scripts/bench.sh` on your own
  hardware.
- **Reversible.** If instrumenting a class fails, the class keeps its original code, and an
  exception is always passed on exactly as it was.

The full list is in [Safety](#safety), and what Lupa cannot do yet is in [Known limits](#known-limits).

## How it works

```mermaid
flowchart LR
  you["Browser or IntelliJ"] --> server["Lupa server<br/>one jar"]
  appj["Your Java program<br/>+ Lupa agent"] -- "calls out" --> server
  appp["Your Python program<br/>+ Lupa agent"] -- "calls out" --> server
  host["lupa agent on a machine"] -. "finds programs,<br/>attaches without restart" .-> appj
  host -.-> appp
```

The agent asks the runtime to change the class that holds your line: a few instructions that copy
the variables in scope and hand them over. When you stop, the class is restored. Programs call
out to the server, so no port is opened on the machine that runs them.
Details in [How it works, in detail](#how-it-works-in-detail).

## Status

Early. It works on the included Java and Python examples and is tested on this repository's own
checks. It is not ready for production use yet: the Docker files have not been built on a real
Docker host, the IntelliJ plugin has not been built against the IDE yet, and macOS and Windows are untested. [Roadmap](#roadmap) and
[Known limits](#known-limits) say what is next and what is missing.

## Community

[Contributing](https://github.com/uselupa/.github/blob/main/CONTRIBUTING.md) ·
[Security](https://github.com/uselupa/.github/blob/main/SECURITY.md) ·
[Code of conduct](https://github.com/uselupa/.github/blob/main/CODE_OF_CONDUCT.md) ·
License: [Apache 2.0](LICENSE)

| I want to… | Go here |
|---|---|
| Report a bug | [New bug report](https://github.com/uselupa/lupa/issues/new?template=bug_report.yml) |
| Request a feature | [New feature request](https://github.com/uselupa/lupa/issues/new?template=feature_request.yml) |
| See what is reported and planned | [All issues](https://github.com/uselupa/lupa/issues) · [bugs](https://github.com/uselupa/lupa/issues?q=is%3Aissue+label%3Abug) · [features](https://github.com/uselupa/lupa/issues?q=is%3Aissue+label%3Aenhancement) |
| Ask a question or share an idea | [Discussions](https://github.com/uselupa/lupa/discussions) |
| Chat with us | [Join our Slack](https://join.slack.com/t/uselupa/shared_invite/zt-4kc141ph1-OQWnCgz~rBDsYgsae9HKsw) |
| Report a security problem | [Private report](https://github.com/uselupa/lupa/security/advisories/new), never a public issue |

---

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/uselupa/lupa)

**In the browser, with nothing to install:** the button opens a ready machine with Lupa running and a demo shop
connected to it. **On your own machine,** with git and a JDK 17 or newer, one command does the same:

```bash
git clone https://github.com/uselupa/lupa.git && cd lupa && ./scripts/try.sh
```

Then find the bug: VIP customers get too much discount. The steps below do it by hand.

You need a JDK, version 17 or newer, and the other Lupa repositories next to this one (see [Develop on all of Lupa](#develop-on-all-of-lupa)).

```bash
./scripts/build.sh        # builds build/lupa-server.jar, the agent in build/lupa-agent/ and a small demo

# terminal 1: the server, with the demo's source so the screen can show the code
java -jar build/lupa-server.jar --agent-key demo-key-1234567890 --sources ../lupa-examples/plain-demo

# terminal 2: the demo, a "service" that never stops, with the agent
./build/lupa-agent/lupa login --server http://127.0.0.1:7400 --key demo-key-1234567890
./build/lupa-agent/lupa run --app orders java -cp build/demo demo.DemoApp
```

The server prints a setup code. Open http://127.0.0.1:7400, create the first account with it, then:

1. Type `OrderService` in the search box and open the class.
2. Drag over lines 9 to 19 and press "Watch these lines".
3. Wait a few seconds. Each run of the method appears on the right; choose one and the code shows
   which lines ran and what every variable was. One of the paths shows the bug in the demo: VIP
   orders get a discount multiplied by the quantity.

Every sixth order fails with "unknown coupon", and the demo's own log does not say which coupon.
Open `CouponService`, press "Catch errors in this class", and the next failure arrives with the
variables of both methods it passed through: the code was typed with a letter O instead of a zero.

To try it on your own Spring Boot application, see [docs/try-it.md](docs/try-it.md).
If setup or connection fails, see [Troubleshooting](docs/troubleshooting.md).

### The same from a terminal

Without the server, the agent can be loaded into a running JVM and driven from the command line.
Start the demo alone with `java -cp build/demo demo.DemoApp`. It prints its process id. In a second terminal:

```bash
alias lupa='java -jar build/lupa-agent.jar'

lupa attach <pid>                                  # load the agent into the running JVM
lupa add demo.OrderService:17 subtotal,discount,order.quantity,order.customerId
```

Terminal 1 now shows the values each time line 17 runs, and with them the bug in the demo:
VIP orders get a discount multiplied by the quantity.

```bash
lupa list                                          # log points and how often they fired
lupa events                                        # captured values as JSON
lupa rm 1                                          # remove it; the original code is restored
```

Every sixth order in the demo fails with "unknown coupon", and the application's own log does not
say which coupon. Watch the class to find out:

```bash
lupa watch demo.CouponService
```

The next failure is printed with the variables of both methods it passed through: the code was
typed with a letter O instead of a zero.

## Install

**Homebrew (macOS and Linux):** install the launcher and its Java and Python runtimes:

```bash
brew tap uselupa/lupa https://github.com/uselupa/lupa.git
brew install uselupa/lupa/lupa
lupa --version
```

Then run `lupa login --server http://HOST:7400 --key KEY` and `lupa run <your command>`
or `lupa agent`. Upgrade with `brew update && brew upgrade uselupa/lupa/lupa`.
This repository doubles as the tap; each release updates `Formula/lupa.rb` with the
published agent archive's version and SHA-256. The server is installed separately below.

**The server** is one jar and needs no settings to start:

```bash
java -jar lupa-server.jar
```

It prints a setup code for the first account and the exact line that connects an application. The
agent key it makes is kept with the data, so it stays the same after a restart. With Docker:

```bash
docker compose up --build          # then: docker compose logs lupa-server
```

**On your own machine there is nothing else to do.** Open http://127.0.0.1:7400, create the first
account, and the screen lists the Java programs running on the machine. Give one a name, press
Connect, and it is connected as it runs: no restart, no file to copy, no setting. The server carries
the agent and loads it into the program you chose. This needs a full JDK for the server and works
for programs of the same user on the same machine; it is offered only while the server listens on
this machine alone, or with `--discover on`.

The same screen, under "Connect an application", gives the line to copy for every other case, with
the server's address and key already filled in:

| How it runs | What to do |
|---|---|
| Java programs already running on a machine | Log in once, then run the agent there: `lupa login --server http://HOST:7400 --key KEY` and `lupa agent`. It finds them, they appear in the web screen, you press Connect. No restart |
| Anything you start with a command: Java, Python, a script that starts both | `lupa login --server http://HOST:7400 --key KEY` once, then `lupa run <the command you already use>` (named after the folder, or `--app orders`) |
| Container or platform | Copy the `lupa-agent` folder into the image, set `LUPA_SERVER`, `LUPA_APP`, `LUPA_AGENT_KEY`, and start through `lupa run -- ...` |
| Already running Java, cannot restart | Pick it in the web screen, or `java -jar lupa-agent/lupa-agent.jar attach <pid>` on the same machine (needs a JDK) |
| Spring Boot 3, from the build | Add the starter and two settings, see [Spring Boot starter](#spring-boot-starter) |

`lupa agent` is the agent for a whole machine. It runs as one process, looks for the programs of
its own user every few seconds and tells the server, so the web screen shows one list per machine.
When you pick a program there, the agent loads itself into it, with no restart and no change to
how the program is started. It only calls out to the server, so no port is opened on the machine.
It needs a JDK and sees programs of the same user (all of them, also inside containers, when run
as root). It can join running Java programs, and running Python programs from Python 3.14 on, which
has an entry for debuggers; an older Python is listed and has to be started once through `lupa run`. Anyone who may change every
application in Lupa can connect any program that agent sees, so run it as the user whose programs
you mean to offer.

There is one agent for every language. `lupa-agent/` holds a small launcher and one part per
runtime: a jar the JVM loads and a package Python 3.12 or newer loads. `lupa run` hands both over
through the environment (`JAVA_TOOL_OPTIONS` and `PYTHONPATH`) and then starts your command as you
wrote it, so whichever runtime starts picks up its own part, and so do the processes it starts:
uvicorn or gunicorn workers, a JVM started from a shell script. If a setting is missing the program
is still started, without Lupa, and one line says why. Things to know: every JVM the command starts
connects, including short-lived ones such as a build tool; the JVM prints its own "Picked up
JAVA_TOOL_OPTIONS" line; the folder's path must not contain spaces; the launcher is a POSIX shell
script, so on Windows use WSL or the settings by hand ([lupa-agent-python](https://github.com/uselupa/lupa-agent-python)
and the `-javaagent` option below).

Several applications on one machine work side by side. Only the first gets the local command-line
endpoint on port 7070; give the others `port=<another>` if you want it there too.

## Usage

```
lupa attach <pid>                      load the agent into a running JVM
lupa add <Class:line> [expr,expr...]   add a log point (no expr = all local variables)
lupa watch <Class>                     capture variables when an exception leaves the class
lupa list                              show log points and watches
lupa rm <id>                           remove a log point or watch
lupa events                            show captured values

Options: --port N (default 7070), --max-hits N (default 50, watch 20), --ttl SECONDS (default 600)
With add: --when 'condition'   --rate N
With attach: --mask name,name   --show name,name   --quiet   --token T
```

A value is a variable or a path from one: fields (`order.customer.id`, `this.count`), positions in a
list or array (`items[0].price`), and five calls that cannot have side effects: `size()`,
`isEmpty()`, `length()`, `name()` and `ordinal()` (`items.size()`, `status.name()`).

Report only when something holds, and cap how fast a busy line may report:

```bash
lupa add com.acme.OrderService:42 total,order.id --when 'total > 100 && order.status == "PAID"'
lupa add com.acme.PriceService:17 sku --rate 5        # at most 5 hits a second (default 10)
```

A condition is one or more comparisons joined with `&&`; each compares a value with a number, a
quoted text, `true`, `false` or `null`. Hits left out by the rate limit do not use up `--max-hits`;
`lupa list` shows them as `skipped`.

Add names to hide for one program, on top of the server's Settings page, and keep captured values out of the application's standard
error so that they are only available through `lupa events`. An added name is matched word by word:
`phone` also hides `clientPhone`, `phone_number` and `emailOrPhone`, and `ip` hides `clientIp` but
not `zip`.

```bash
java -javaagent:lupa-agent.jar=mask=iban:salary,stderr=off -jar your-app.jar
java -javaagent:lupa-agent.jar=show=id:status:total -jar your-app.jar    # show only these names
lupa attach <pid> --mask iban,salary --quiet
```

## Many instances: the server

An application usually runs as several instances, and the bug shows up on whichever one takes the
request. The Lupa server lets you set a log point or a watch once for all of them, collects what
they capture, and records who did what.

```bash
java -jar build/lupa-server.jar --user aysel:a-long-secret-token --agent-key another-long-secret

# each instance of the application joins under a name
java -javaagent:lupa-agent.jar=server=http://127.0.0.1:7400,app=orders,key=another-long-secret -jar orders.jar
```

The same commands now go through the server:

```bash
export LUPA_SERVER=http://127.0.0.1:7400 LUPA_TOKEN=a-long-secret-token

lupa apps                                          # applications and their instances
lupa add demo.OrderService:17 subtotal --app orders
lupa watch demo.CouponService --app orders
lupa list                                          # each probe with the status on every instance
lupa events --app orders                           # what all instances captured
lupa rm p1                                         # removed from every instance
lupa audit                                         # who created, removed and read what
```

How it fits together:

- Agents call the server, never the other way round, so they work from containers and private
  networks. They report every two seconds and pick up changes on the same call.
- A request from the server goes through the same checks on the agent as a local one. The server
  cannot make an agent do anything the local endpoint would refuse.
- Values are masked on the agent before they are sent. The server stores what it receives.
- Every probe has a lifetime on the server too. An instance that starts later receives only probes
  that are still alive, with the time they have left.
- Reading captured values is written to the audit log, like creating and removing probes.
- The server keeps its data as plain files, one JSON object per line, in `lupa-data/`. It needs
  nothing but a JDK.

The server also has a web screen at its address (`http://127.0.0.1:7400/`). You sign in with a
name and a password. The first time, the screen asks you to create the first account, with a setup
code that the server prints when it starts; after that you add people on the People tab.

The class is the surface. You open a class, see its source, and put a watch on its lines.

- Home asks which class you suspect: search for it, or pick one you watched recently. Your own
  watches are listed beside it.
- In a class, click a line number to select it, shift-click another to select a block, and choose
  "Watch this line" or "Watch these lines". "Catch errors in this class" is at the top.
- A run through a block is laid over the code: the lines that ran are joined by a path, each value
  is shown at the end of the line that set it, and a value that was changed more than once in the
  same run is called out on the line where it happened. Runs are grouped by the path they took.
- "All watches" is built for an application with a thousand of them: filters by owner, state,
  class and person, grouping by class, and stopping many at once.
- Instances, History and People are behind the button at the top right.

To show source, start the server with `--sources /path/to/checkout` (several folders separated by
commas, or the LUPA_SOURCES environment variable). The server only reads `.java` files under those
folders. The screen compares the file with what the running application reports and says when the
two do not match, which usually means the checkout is at another commit than the one deployed.
Without `--sources` the screen still works, with line numbers and method names instead of code.

Tokens (`--user`, `--users-file`) remain for the command line and for scripts.

A user can be limited to some applications, or to reading:

```bash
java -jar build/lupa-server.jar \
  --user aysel:a-long-secret-token \              # everything, including the audit log
  --user murad:another-long-token:orders+billing \ # only these applications
  --user auditor:a-third-long-token:*:read         # sees everything, changes nothing
```

More that the server does:

- It can speak HTTPS itself: `--tls-keystore server.p12`, with the keystore password in
  `LUPA_TLS_PASSWORD`. Without it the server speaks plain HTTP and belongs behind a proxy.
- Users can live in a file, one per line, given with `--users-file`. The file is read again when
  it changes, so people are added and removed without a restart.
- A probe can go to chosen instances only: `--instance <id>` on the command line (ids are shown by
  `lupa apps`), or "Where" under "More options" on the web screen.
- The hit budget belongs to the probe as a whole. When the instances together have used it up, the
  probe ends everywhere. Instances report every two seconds, so the total can run slightly over.
- Agents tell the server the names of the application's own loaded classes, and the web screen
  offers them while you type. Only names are sent.
- `--keep-events 100000` is how many captured events stay on disk; older ones are dropped. The
  audit log is never trimmed.
- The web screen can filter what was captured, and copies a card's
  captures as text.
- Requests: an agent in a servlet application (javax or jakarta) reports every request it serves:
  method, address, status, time, a few headers and, when it threw, the exception and stack. They are
  kept for `--request-days 5` days (1 to 14; an administrator can change it on the Requests screen) and at most `--keep-requests 50000`. Values of query
  parameters named like a credential (password, token, key, secret, session) or on the Settings list are replaced by `***`, headers that carry credentials (authorization,
  cookies, tokens, keys, sessions) are never kept, and request and response bodies are not stored unless the application turns them on with `lupa.capture.bodies=true` (Spring Boot starter), in which case values under the names on the Settings list are hidden.
  The agent sends at most `lupa.requests.max-per-minute` (default 1200) per minute. Anyone who may
  change an application can stop storing for it on the Requests screen; what was stored stays until it
  is old enough. Reading requests is written to the history.
- Passwords are stored as salted PBKDF2 hashes in `accounts.jsonl`. A session lasts twelve hours;
  five wrong passwords in a row lock a name for a minute.
- A session survives a restart of the server. `sessions.jsonl` keeps the SHA-256 of each session
  token, never the token.
- Which version is running: the agent reports the commit the application was built from, taken from
  the `git.properties` file that the usual Git build plugins add, or from `commit=<sha>` in the agent
  options, the `lupa.commit` system property or `LUPA_COMMIT`. With `--sources` the web screen then
  says whether the source it shows and the running code are the same commit.
- Long lists: `GET /probes` takes `app`, `by`, `class`, `kind`, `state` (`running` or `finished`)
  and `q`; with `limit` and `offset` it answers one page, newest first, with the totals. Large
  answers are compressed, and one that has not changed since the last call is not sent again.
  Measured with 1,000 watches in one application: the full list is 485 KB, 26 KB on the wire, in
  about 30 ms; the server stays near 1% of a core and the watched demo near 3%.

The server listens on 127.0.0.1 unless you pass `--bind`. [docs/deploy.md](docs/deploy.md) covers a
team setup, including Docker.

## Running the agent

To have the agent in place from startup, which is the recommended setup:

```bash
java -javaagent:lupa-agent.jar -jar your-app.jar           # control endpoint on port 7070
java -javaagent:lupa-agent.jar=port=7171 -jar your-app.jar
```

Attaching to a JVM that is already running also works. JDK 21 and newer print a warning when an
agent is loaded this way; add `-XX:+EnableDynamicAgentLoading` to the application to allow it
explicitly.

## How it works, in detail

1. The agent keeps a list of log points and registers a class transformer with the JVM.
2. When a log point is added, the agent asks the JVM to retransform that class. The transformer
   inserts a few bytecode instructions at the start of the line: they copy the local variables in
   scope into an array and call the agent.
3. The agent reads the requested values, prints them and keeps the latest 200 for `lupa events`.
4. When the log point is removed or expires, the class is retransformed again without the extra
   instructions.

A watch works the same way with a different change: each method of the class is wrapped in a
catch-all handler that hands the exception and the method's variables to the agent and then throws
the same exception again. The handler is the last entry in the method's exception table, so the
method's own catch blocks still run first and an exception the method handles itself is not reported.

Classes are changed only through a retransform, never while they are first loading. On a
retransform the JVM verifies the new bytecode and keeps the old class if it rejects the new one.

## Safety

A tool that touches running code has to be conservative. In this version:

- Read-only expressions. Only variables and fields can be read; method calls are rejected, so
  reading a value cannot run application code or change state.
- No `toString()` on application objects. They are printed field by field through reflection.
- Collections and maps are opened only if they are the JDK's own (`ArrayList`, `HashMap`, `List.of`
  and the like): their size and first five elements are shown. Any other collection, such as a
  lazily loaded one from a persistence library, is shown as `(not read)` and never touched, because
  reading it could run a database query.
- Masking is what the server's owner lists on the Settings page: a variable or field with a listed name
  is shown as `***` and is not read. **Lupa starts with an empty list**, so add names such as `password`,
  `secret`, `token`, `apiKey`, `authorization`, `cardNumber`, `cvv` and `email` before you point it at
  real traffic. Connected agents pick up a change within a few seconds, and it is written to the history.
- Until an agent has reached the server for the first time, and when it is used without a server, it hides
  sensitive-looking names and shapes (card numbers, tokens, e-mail addresses, phone numbers) as a
  precaution. `pii=show` in the agent options leaves e-mail addresses and phone numbers out of that.
- For the strictest setups, `show=id:status:total` reverses the logic: only values with those names
  are shown and everything else is masked.
- Every log point expires, after a number of hits or a time limit, whichever comes first.
- The control endpoint listens on the loopback interface only.
- The agent catches its own failures. If instrumentation fails, the class keeps its original code.
- A watch never swallows or replaces an exception: the application receives the same object.
  Out-of-memory and stack-overflow errors are passed on without being reported.
- An exception's message is shown only when the JDK supplies it. A `getMessage()` written by the
  application is not called.

## What it costs

`scripts/bench.sh` calls one small method 20 million times per round and reports the median time
per call. On the machine this was developed on (JDK 21, two cores):

| Set-up | Time per call |
|--------|--------------:|
| No agent | 4.4 ns |
| Agent loaded, nothing set | 4.3 ns |
| Exception watch on the class | 4.3 ns |
| Log point whose condition is never true | 67 ns |
| Log point that every call wants to report (10 a second do) | 67 ns |
| The same log point after it expired | 4.3 ns |

In words: the agent costs nothing measurable until a log point is set, and an exception watch
costs nothing on the normal path. A log point adds about 60 nanoseconds to every run of its line,
whether or not that run is reported, because the variables are handed to the agent each time. On a
line that runs a million times a second that is about 6% of one core, until the log point expires
or is removed. Run the script on your own hardware before relying on these numbers.

## Known limits

- The application must be compiled with local variable names (`javac -g`). Maven and Gradle do
  this by default.
- If a line appears more than once in a method's bytecode, only its first occurrence is probed.
- JDK classes (`java.*`, `javax.*`, `jdk.*`, `sun.*`) cannot be probed or watched.
- A log point or watch added before its class is loaded is applied a moment after the class loads,
  so the very first execution can be missed.
- A watch shows variables as they are when the exception leaves the method, after any `finally`
  block has run, not at the instant of the throw.
- A watch leaves out a variable when the compiler reuses its slot for a different kind of value
  elsewhere in the method. Static initializers are not watched, nor are constructors that choose
  between several super constructors at run time (Groovy produces those).
- A watch may be refused if a class it refers to is missing from the class path. It is then marked
  FAILED and the class keeps its original code.
- A condition is evaluated on every run of its line, before the rate limit. On a very hot line that
  costs a few field reads each time.
- The agent's local control endpoint is open to any process on the same machine unless you give it a
  token: `token=...` in the agent options or `lupa attach <pid> --token ...`.
- The server has one shared key for all agents. Users are tokens in a file or on the command
  line; there is no single sign-on.
- The Docker files are written but have not been built yet; the tested way to run the server is the jar.
- Captured values are printed to the application's standard error stream unless `stderr=off` is set.
- Requests are recorded for servlet applications only (not Netty, Vert.x or Python yet). A request that
  fails in a servlet filter before the servlet is reached, or is handled asynchronously, may show a time
  that is shorter than the real one or not show at all.
- Masking goes by the names in the Settings list. A secret under a name that is not listed is shown as
  it is; add it there, or for one program with `mask=`.

## Requests: send again, database calls, slow requests

### Send a request again, and check a fix

This is not shown by default. Open the web screen with `?advanced` at the end of the address (for example `http://lupa.internal:7400/?advanced`) to see it.

Open a stored request and press **Send this request again**: Lupa sends it to a test environment an
administrator listed for the application and says how the answer compares with what happened the first time.

- **Exact**: same status (and same body, when both are known). For a request that failed, "Exact" means it still fails.
- **Diverged**: it answers, but differently.
- **Could not reproduce**: it failed before and does not now. This is what a fix looks like.
- Requests are sent only to listed addresses. An administrator adds one with its name, its address and a confirmation that it is a test environment; production is never on the list by accident.
- A request that changes data (POST, PUT, PATCH, DELETE) is sent only to a target marked as having its own test data, and only if its body was stored. Everything else is "Not sent", with the reason.
- Values hidden when the request was stored are sent as `***`, and the result says so.
- Every send is written to the audit log, and a target's token is never shown again.

**Check a fix against real failures** sends every request of the last days that ended in an exception (up to 100) and counts
how many are fixed, still wrong, diverged, or could not be checked.

A request that ran statements changing data last time (Lupa records them, see below) is not sent until
you confirm, and the confirmation names how many.

Not built: replaying with recorded database and HTTP answers instead of a live test environment. That means returning
stored result rows from inside the application under test, which needs the rows to be stored (they hold customer data)
and a wrapper around every result set; it is left out on purpose until that is decided.

What is stored, how it is masked, how long, and who can see it is written down for review in [docs/privacy.md](docs/privacy.md).

### What a request did, in order (Flow)

Each stored request has a **Flow** tab: its log lines, database calls and calls to other services, in the order they happened, each with
the time since the request started and the line of your code that made it. Calls to other services are taken from Spring's `RestTemplate`,
Apache HttpClient 4 and 5, and OkHttp; they are shown as `GET https://host/path`, without the query, the user name, headers or body. The JDK's
own `java.net.http` client and reactive `WebClient` are not covered yet. As with database calls, the first call that loads a client class is
watched only from the next one.

### Trace the next request like this one

On a stored request press **Trace the next one like this**. For the next request with the same endpoint (`GET /orders/{id}`), for at most two
minutes, Lupa records which methods of your application it went through and how long each took (the **Trace** tab). On a method in that tree,
**Lines** does the same for the next request, but records every line of that one method that ran, with the variables at that moment; with
`--sources` on the server the lines are shown on your code, the ones that did not run in grey (a line in a loop shows the last values and how many times it ran).

Only that one request, on its one thread, is recorded; the application's classes are changed for it and put back as soon as it has been served.
Methods of frameworks and libraries are left out, so are constructors and very small methods (getters and setters); a trace holds at most 3000
calls and 2000 lines, and it is cut where it gets longer. Variables are masked like any watch. A request that moves to another thread (`@Async`,
an executor) is recorded only on the thread that received it. Only someone who may change the application can start a trace, and it is written to the audit log.

### Database calls, slow and picked requests

- **Database tab:** the SQL each request ran, as the application wrote it with its placeholders, how long it took and how many
  rows an update changed. The values bound to the placeholders are never read. Five identical queries in one request are flagged
  as one query per row (N+1). Works with JDBC drivers and connection pools. The first request that loads a driver class is
  watched only from the next one.
- **Slow:** requests over a number of milliseconds (default 800, set per application) are marked and can be filtered.
- **Picked:** pick a request to keep it past the days it would expire after (up to 200 per application).
- **Limits per application:** requests stored per minute (default 1200) and megabytes (default 2048); the oldest go first, picked ones stay.

## Spring Boot starter

The starter supports **Spring Boot 3 only**. For Spring Boot 2 on Java 17 or newer, skip the
starter dependency and [start with the standalone Java agent](#many-instances-the-server)
instead.

One dependency and two settings connect a Spring Boot 3 application; there is no file to copy
and no start command to change:

```xml
<dependency>
  <groupId>io.github.uselupa</groupId>
  <artifactId>lupa-spring-boot-starter</artifactId>
  <version>0.41.1</version>
</dependency>
```

    lupa.server=https://lupa.internal:7400
    lupa.key=${LUPA_AGENT_KEY}
    # lupa.app defaults to spring.application.name

The starter holds no agent of its own. Once the application is ready, it fetches the agent from your Lupa server
(`/agent/lupa-agent.jar`, with the agent key), loads it into the running JVM and connects it, so the agent always
matches the server's version. That needs a full JDK and a server the application can reach at start-up; on a JRE, or
when you would rather have the agent from the first moment, start with `-javaagent:/path/to/lupa-agent.jar` (no
options needed) and the starter only hands it the settings. `lupa.agent-jar` names an agent jar on disk to load
instead, and `lupa.enabled=false` switches everything off. Whatever goes wrong, the application starts
normally and one log line says why Lupa is off.

[`lupa-examples/spring-demo`](https://github.com/uselupa/lupa-examples/tree/main/spring-demo) is a small Spring Boot 3.5 application that uses it: build it with
`mvn package` in that folder (it takes the starter from Maven Central; to try a local change, run `mvn install` in [lupa-spring-boot-starter](https://github.com/uselupa/lupa-spring-boot-starter) first). `scripts/check-starter.sh` tries the part that
does not need Spring.

## IntelliJ IDEA plugin

See [lupa-intellij-plugin](https://github.com/uselupa/lupa-intellij-plugin). First version, not yet built.

## Build

Quick build with only a JDK:

```bash
./scripts/build.sh
./scripts/check.sh        # optional: behaviour, leaks, server and feature checks, about two minutes
```

Both builds move the bundled ASM library to a private package, so it cannot clash with an
application that brings its own. Regular build with Maven:

```bash
mvn package        # in lupa-protocol, then lupa-agent-java, then lupa-server: target/lupa-agent.jar and target/lupa-server.jar
```

To see how Lupa copes with your own code before you trust it, point the stress check at your jars.
It puts a watch on every class and reports how many the JVM accepts; nothing in the jars is run.

```bash
./scripts/stress.sh path/to/app.jar path/to/lib/*.jar
```

Results on libraries that were at hand, on JDK 21 (compiled from Java, Kotlin and Groovy):

| Jars | Classes watched | Methods wrapped | Rejected |
|------|----------------:|----------------:|---------:|
| Guava, Groovy 3 | 6,093 | 50,794 | 0 |
| Kotlin standard library and reflection | 2,454 | 20,043 | 0 |
| Gradle 8 (60 core jars) | 3,963 | 22,296 | 0 |
| Maven 3 and its libraries | 4,902 | 38,866 | 0 |
| Jackson, Commons, HttpClient, Bouncy Castle, AWS and Google clients, Jetty | 9,290 | 73,161 | 0 |

Constructors are counted since version 0.6, and old bytecode that uses the JSR instruction is
rewritten first, so nothing is rejected any more. This check shows that the JVM accepts the instrumented
classes. It does not run them, so it says nothing about speed.

A stress run slows down as the number of classes grows; give it a few thousand classes at a time.

## Repository layout

```
lupa                       this repository: README, docs/, docker-compose.yml and scripts/ (the checks that run all parts together)
lupa-protocol              language-neutral description of probes, events and the HTTP interfaces (PROTOCOL.md), and the JSON reader and writer for Java
lupa-agent-java            the Java agent, the command line tool and the `lupa` launcher (bin/lupa)
lupa-agent-python          the Python agent, on the same protocol (Python 3.12 or newer, standard library only)
lupa-server                the server: agents, probes, events, audit, storage, the HTTP interface and the web screen
lupa-web                   the source of the web screen (React); its build is copied into lupa-server
lupa-spring-boot-starter   the Spring Boot starter
lupa-intellij-plugin       the IntelliJ IDEA plugin
lupa-examples              demo application, programs of hard-to-instrument methods, of secrets and of features, and a benchmark
```

Every repository is under https://github.com/uselupa/ and builds on its own; each one's README says what it needs.

## Develop on all of Lupa

The scripts in this repository (`scripts/build.sh`, `scripts/check*.sh`, `scripts/test.sh`) build and
try all the parts together, so they expect the other repositories in the same folder as this one:

```bash
mkdir lupa-workspace && cd lupa-workspace
for repo in lupa lupa-protocol lupa-agent-java lupa-server lupa-web lupa-spring-boot-starter lupa-agent-python lupa-intellij-plugin lupa-examples; do
  git clone https://github.com/uselupa/$repo.git
done
cd lupa
./scripts/test.sh && ./scripts/build.sh && ./scripts/check.sh
```

`scripts/workspace.sh` does the same clone (or a pull, if the repositories are already there).
To keep the repositories somewhere else, set `LUPA_WORKSPACE` to the folder that holds them.


## Roadmap

- Recordings and replay: keep a request and the values it produced, step through them, and re-run it on
  a test environment to find the first line where a value differs (designed, not built yet)
- Compare two runs side by side
- Show what a condition evaluated to on each run
- Single sign-on for the server
- A Lupa image for Docker and Kubernetes, and a launcher for Windows
- Python versions before 3.12
- Agents for more languages on the same protocol

## License

Apache License 2.0, see [LICENSE](LICENSE).
