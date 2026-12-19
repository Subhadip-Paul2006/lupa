# Trying Lupa on your own application

Thank you for trying an early version. This takes about fifteen minutes. Please use a staging or
local environment, not production: Lupa reads the variables of running code, it hides only the
names you list on the server's Settings page (the list starts empty, so add `password`, `token`, `email`
and the like first), and it has not had an outside security review yet.

## What you need

- An application you can restart once: Java on JDK 17 or newer (Spring Boot or plain), or Python 3.12 or newer (Django, FastAPI, Flask, a script)
- A JDK 17 or newer for the server
- From this package: `lupa-server.jar` and the folder `lupa-agent/` (one agent for Java and Python)

## 1. Start the server

On any machine your application can reach:

```bash
java -jar lupa-server.jar --sources /path/to/your/checkout
```

It prints a setup code for your account and the line that connects an application, with its key.

`--sources` is optional; with it the web screen shows your code. Check out the commit that is
deployed. The server prints a setup code and listens on http://127.0.0.1:7400; add `--bind 0.0.0.0`
to reach it from other machines, and put it behind your VPN.

## 2. Connect your application

Unpack this package on the machine where your application runs and start the agent there once, as
the same user as the application (it needs a JDK):

```bash
./lupa-agent/lupa login --server http://SERVER:7400 --key THE-KEY-THE-SERVER-PRINTED   # once per machine
./lupa-agent/lupa agent
```

Open the server's address in a browser and create your account. The first screen lists the Java
programs running on that machine. Give yours a name and press Connect. It is connected as it runs:
no restart, no change to its start command. If the application runs on the same machine as the
server you do not even need the agent: the server lists the programs itself.

If your programs run in Docker, the server (or the agent, run with sudo) can find them inside their
containers and connect them the same way; the few lines of setup are in the project's
`docs/deploy.md`, under "Programs in Docker containers".

A running Python program appears in the same list and is connected the same way from Python 3.14
on. For an older Python (3.12 or 3.13), or to watch a program from its very first moment, put
`lupa run` in front of the command you already use instead:

```bash
./lupa-agent/lupa run python manage.py runserver          # named after the folder; --app my-app to choose

# the same for anything else:
#   ... -- java -jar my-app.jar
#   ... -- uvicorn main:app --workers 4
#   ... -- ./start.sh
```

The three settings can also come from the environment (`LUPA_SERVER`, `LUPA_APP`,
`LUPA_AGENT_KEY`), which is the easy way in a container: copy the `lupa-agent` folder into the image
and start through `lupa run -- ...`. A Spring Boot 3 application can use the starter jar instead:
add it as a dependency and set `lupa.server` and `lupa.key`. Spring Boot 2 applications on Java 17
or newer can use the [standalone Java agent](../README.md#many-instances-the-server) instead,
without the starter.

Nothing changes in the application until you set a watch. Removing a watch restores the original
code. If a setting is missing, your program is still started, without Lupa, and one line says why.

Connected under the wrong name, or picked the wrong program? Press "+ Connect" at the top of the
web screen: every connected program has a Disconnect button there, and you can connect it again
under another name. The lists on that screen show the server's own machine and every machine where
`lupa agent` runs, and only programs of the same user; a program in a container is connected with
`lupa run`.

For Python, search for a module such as `orders.views` where the steps below say class. The Python
part is newer than the Java one: it is checked with FastAPI on uvicorn, Django on gunicorn and Flask, not
yet with Celery or a large real project. Step-by-step guides with a demo that has a bug on purpose: [FastAPI](try-it-fastapi.md), [Django](try-it-django.md) and [Flask](try-it-flask.md). If it misbehaves in yours, that is exactly what we
want to hear. The launcher is a shell script: on Windows, use WSL.

## 3. Watch something

Open the server's address in a browser, create your account with the setup code, and:

1. Search for a class you suspect and open it.
2. Click a line, or drag over several, and press Watch.
3. Make that code run: call the endpoint, press the button.
4. Choose a run on the right and read which lines ran and what the values were.

"Catch errors in this class" reports every exception thrown through the class, with the variables
at each method it passed.

## Limits you should know

- A watch stops by itself: after ten minutes, or after 50 captures on a line, 300 on a block, 20
  errors on a class.
- A block is at most 60 lines.
- Values are captured as text, cut at 200 characters.
- Kotlin works (data classes, objects, `when`, `map` and `let` are checked on every release), with one blemish up to 0.40.0: inside an inline function such as `map`, the compiler's own helper variables (such as `$i$f$map`) are listed too. JDK versions below 17 and native images have not been tested.

## What we would like to hear

1. Where did you get stuck during setup, and for how long?
2. What did you try to watch first, and did you get the answer you were after?
3. Was any captured value wrong, missing, or something that should have been masked?
4. Would you leave the agent on in staging? In production? What stops you?
5. What do you use today for this, and what would make you switch?

A screenshot of anything confusing helps more than a description.
