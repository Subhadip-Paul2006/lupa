# Changelog

All notable changes to Lupa are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [0.41.1] — 2026-12-14

### Changed
- **Clearer sign-in screens.** Creating the first account, signing in and using an access token now share one design.

### Fixed
- Reloading the page while signed in no longer shows the sign-in form for a moment. A short waiting screen is
  shown until the saved session is checked.

## [0.41.0] — 2026-12-14

### Added
- **A new web screen.** Your watches and the classes of the application are always on the left, the code is in
  the middle and the values are on the right. It shows which lines ran, what came in before the block, and the
  different ways your code went through it. There are separate pages for all watches and for requests, and it
  fits a phone. Its source is in [lupa-web](https://github.com/uselupa/lupa-web).
- **The server image also runs on ARM** (`linux/arm64`): Apple silicon, Graviton and other ARM servers.
  Thanks to @flaviomartil.
- `--allow-origin` (or `LUPA_ALLOW_ORIGIN`) lets a web page from another address use the server. It is off by default.
- A guide for [running the server on Kubernetes](docs/deploy.md#6-kubernetes), thanks to @flaviomartil.

### Changed
- The server image is published in a step of its own, so a problem with it does not hold up the rest of a release.

## [0.40.1] — 2026-12-13

### Added
- **A light theme for the web screen.** It follows the setting of your system, or choose light or dark in
  Settings. Thanks to @flaviomartil.
- **Change your password in the web screen.** Everyone can change their own, and an administrator can set a
  new one for someone else. The person's other sessions end.
- A [guide for Flask](docs/try-it-flask.md) and a Flask example, thanks to @flaviomartil.

### Changed
- The Spring Boot starter warns in the log when it fetches the agent over plain http from another machine.
- The Homebrew formula is updated soon after a release; it no longer waits for Maven Central.

### Fixed
- Kotlin: inside an inline function such as `map` or `let`, a capture no longer lists the compiler's helper
  variables (`$i$f$map`, `destination$iv$iv`), only the ones in your code.

## [0.40.0] — 2026-12-13

### Added
- **Install the launcher with Homebrew** on macOS and Linux: `brew tap uselupa/lupa https://github.com/uselupa/lupa.git`,
  then `brew install uselupa/lupa/lupa`. Thanks to @Subhadip-Paul2006.
- **A capture shows what its condition looked at.** With a Java watch such as "only when `order.total < 0`", each
  capture now also lists the value of `order.total`. A hidden name stays hidden.
- **A hint when a condition can never match**, for example because it names a variable that does not exist
  on that line (Java).
- The server image has a health check, so `docker ps` shows whether the server answers. Thanks to @Subhadip-Paul2006.
- Guides for [FastAPI](docs/try-it-fastapi.md) and [Django](docs/try-it-django.md), and a
  [troubleshooting page](docs/troubleshooting.md), thanks to @Subhadip-Paul2006.
- A Kotlin example, and a check that runs the Java agent on it.

### Changed
- The Spring Boot starter is compiled against Spring Boot 3.5 and Spring Framework 6.2.

### Fixed
- The body of a lambda was shown as run when only the line that creates the lambda had run. It is now
  reported only when the lambda is called, and the block view says whether it was.
- Variable names that contain characters with a meaning in regular expressions are handled correctly in
  the web screen.

### Security
- Wrong passwords are counted for a name together with the address they come from, so a stranger can no longer
  keep someone else locked out. Thirty wrong passwords from one address lock that address for a minute.
  Behind a reverse proxy every request has the proxy's address, so there the limits are shared by everyone who
  signs in through it: limit sign-in attempts in the proxy as well.
- Old wrong-password counters are forgotten, so they no longer grow without limit.
- The request body size limit now covers the connect endpoint too.

## [0.39.2] — 2026-12-12

### Changed
- **The Spring Boot starter is published to Maven Central** as `io.github.uselupa:lupa-spring-boot-starter`.
  If you installed it yourself before, change the group id in your build from `dev.lupa` to
  `io.github.uselupa`. The Java package names are the same.

### Fixed
- The "Connect an application" page showed an old version and group id for the Spring Boot starter.

## [0.39.1] — 2026-12-12

> **Before you upgrade the Spring Boot starter:** upgrade the server first. The starter now gets the agent
> from the server, and a server older than 0.39.1 does not offer it. The application still starts, but
> Lupa stays off and one log line says why.

### Changed
- **The Spring Boot starter no longer carries the agent.** It fetches it from your Lupa server at start-up,
  with the agent key, so the agent always matches the server's version and the starter is much smaller.
  The application runs what it fetches, so use an `https://` address when the server is on another machine.
  `lupa.agent-jar` still names an agent jar on disk to use instead.

### Added
- The server gives the agent jar to applications that send the agent key (`GET /agent/lupa-agent.jar`).

## [0.39.0] — 2026-12-12

> **Before you upgrade:** what is hidden is now decided on the server, and the list starts empty.
> Passwords, tokens, card numbers and e-mail addresses that earlier versions always masked are shown
> until you list their names on the Settings page. Fill it in before you connect real traffic.

### Added
- **Settings page.** The names whose values are hidden are edited in the web screen and reach every
  connected Java and Python agent within a few seconds, without a restart. Only someone who sees and
  may change every application can edit them, and changes are written to the history. People and their
  access are managed on the same page.
- **Variables panel.** Everything a capture holds, in a searchable tree beside the code: objects and
  collections open into their parts, and a name can be added to the hidden list from there.

### Changed
- **Masking goes by the Settings list.** It no longer hides values by built-in names or by shape once an
  agent has reached its server. Before that, or without a server, the built-in rules still apply.
  Request headers that carry credentials are still never stored, and query parameters named like a
  credential are still hidden.
- **Watches on Java programs show values in full**: up to 300 fields, 100 elements and three levels deep,
  and say how much was left out. Requests and errors recorded all the time keep the small limits.
- A watch now lasts 1000 hits at up to 100 a second by default (200 hits for an exception watch).
- Requests stored per application default to 1200 a minute (was 60).
- The side panels of the code page can be folded away.

## [0.33.0] — 2026-12-12

### Added
- **Flow.** Each stored request has a Flow tab: its log lines, database calls and calls to other
  services, in the order they happened, with the time since the request started and the line of code
  that made each one. Calls to other services are recorded from RestTemplate, Apache HttpClient 4 and 5
  and OkHttp, as `GET https://host/path` without the query, user name, headers or body.
- **Trace the next request like this one.** For the next request to the same endpoint (within two
  minutes), Lupa records which of your methods it went through and how long each took; **Lines** then
  records every line of one method, with its variables. Only that request and thread are changed, and
  the classes are put back right after. Starting a trace needs change rights and is audited.
- **Queries put together.** The same SQL across requests is grouped, with the endpoint shape and the
  place in the code that made it, so one-query-per-row patterns are easy to find.
- **Test data from stored requests (`Seed`).** Creates rows for the ids that stored requests used,
  without touching existing rows.
- **Privacy notes.** [docs/privacy.md](docs/privacy.md) describes what is stored, how it is masked, for
  how long, and who can see it.

### Changed
- "Send a request again" is hidden unless the web screen is opened with `?advanced`.

## [0.27.0] — 2026-12-12

### Added
- **Send a request again.** Open a stored request and send it to a test environment an administrator
  listed for the application; Lupa says whether the answer is the same, diverged, or the failure no
  longer happens. **Check a fix against real failures** does this for every failed request of the last
  days (up to 100). Requests that change data go only to targets with their own test data, and every
  send is audited.
- **Database calls.** The SQL each request ran, with its placeholders (bound values are never read),
  timings, rows changed, and N+1 queries flagged. Works with JDBC drivers and connection pools.
- **Log lines of a request.** The lines the application wrote while it served a failing request.
- **Values at the error, automatically.** After a failure in classes nobody watched, the agent watches
  them itself, so the next failure carries the variables of the method it left.
- **Request bodies, on request.** `lupa.capture.bodies=true` in the Spring Boot starter keeps request
  and response bodies, with sensitive values hidden. Off by default.
- **Slow and picked requests.** Requests over a threshold (default 800 ms) are marked; a picked request
  is kept past its expiry. Per-application limits on requests per minute and storage.
- **`lupa login`.** Save the server and key once per machine in `~/.lupa/config`, readable only by you.
  After that `lupa run java -jar my-app.jar` is enough; the application is named after the current
  folder unless `--app` is given.

## [0.26.1] — 2026-12-12

### Added
- **Requests.** The Java agent records every request a servlet application serves (Spring Boot,
  Tomcat, Jetty; javax and jakarta): method, address, status, time, a few headers and, for a failed
  request, the exception and stack. A new Requests screen in the server shows them.
- Server options `--request-days` (1–14, default 5) and `--keep-requests` (default 50000); an
  administrator can change the retention on the Requests screen.
- Agent option `lupa.requests.max-per-minute` (default 1200).
- `spring-web-demo` example and the `check-requests.sh` end-to-end check.

### Security
- Values of query parameters with a sensitive name are replaced by `***`; headers that carry
  credentials (authorization, cookies, tokens, keys, sessions) are never stored; request and
  response bodies are not stored. Reading requests is written to the history.

### Changed
- The project is split into separate repositories under [uselupa](https://github.com/uselupa);
  all of them carry version 0.26.1.

### Known limits
- Requests are recorded for servlet applications only (not Netty, Vert.x or Python yet).

[0.26.1]: https://github.com/uselupa/lupa/releases/tag/v0.26.1
