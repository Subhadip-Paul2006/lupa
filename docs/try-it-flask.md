# Guide: try Lupa on a Flask app

This takes about ten minutes and uses the small Flask service in
[lupa-examples](https://github.com/uselupa/lupa-examples/tree/main/flask-demo). It has a bug on
purpose: VIP customers get far too much discount. You will find it by watching the running
service, without adding a print line. The same steps work on your own Flask app; see the end.

You need Python 3.12 or newer, a JDK 17 or newer for the server, and the package from the
[latest release](https://github.com/uselupa/lupa/releases/latest): `lupa-server.jar` and the
folder `lupa-agent/`.

## 1. Start the server

```bash
java -jar lupa-server.jar
```

It prints a setup code and the line that connects an application, with its key. Open
http://127.0.0.1:7400 in a browser and create your account with the setup code.

Before you capture anything, open Settings and list the names to hide (`password`, `token`,
`email`, `authorization`). The list starts empty on purpose: you decide what is sensitive.

## 2. Start the service through Lupa

```bash
git clone https://github.com/uselupa/lupa-examples
cd lupa-examples/flask-demo
pip install flask

/path/to/lupa-agent/lupa login --server http://127.0.0.1:7400 --key THE-KEY-THE-SERVER-PRINTED
/path/to/lupa-agent/lupa run --app shop flask --app app run --port 8000
```

`lupa login` is needed once per machine. `lupa run` is your usual command with `lupa run` in
front; `--app shop` is the name the application gets in the web screen.

## 3. Watch the endpoint

In the web screen, open the application `shop`, search for the module `app` and open it. Drag
over the lines of `create_order`, from `data = request.get_json(force=True)` to
`return jsonify(id=number, total=order.total)`, and press Watch.

Now make that code run, in a second terminal:

```bash
curl -X POST localhost:8000/orders -H 'content-type: application/json' \
     -d '{"customer_id": "VIP-7", "unit_price": 40, "quantity": 5, "email": "a@example.com"}'
```

The answer is `{"id": 1, "total": 80.0}`. Choose the run on the right. You see the request
body as the `data` value and the `Order` it became, with `email` hidden as `***` if you listed
it in step 1, and the total it computed. The order is 5 pieces at 40, so you would expect 200
minus the discount. Watch the lines of `price` too and send the same request again: the
discount line multiplies by the quantity, which is the bug.

## 4. Catch the error that does not say enough

Press "Catch errors in this class" on `app` and send an order with a coupon that does not
exist:

```bash
curl -X POST localhost:8000/orders -H 'content-type: application/json' \
     -d '{"customer_id": "A-1", "unit_price": 10, "quantity": 1, "email": "a@example.com", "coupon": "WELC0ME5"}'
```

The answer is only `{"error": "unknown coupon"}` (status 422). Lupa shows the exception with
the variables of the function it passed through, including `code="WELC0ME5"`: a zero
instead of an O.

## On your own Flask app

Put `lupa run` in front of the command you already start it with (`flask --app app run` or
`python app.py`). Search for the module of your application instead of
`app`. A watch stops after ten minutes or after 50 captures on a line, and removing it
restores the original code.

If something does not work, open an issue and say which command you used and what the program
printed.
