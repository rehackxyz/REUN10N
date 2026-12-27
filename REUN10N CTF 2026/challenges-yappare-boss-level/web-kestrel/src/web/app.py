import os

import psycopg2
from flask import Flask, Response, request

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "db")
DB_NAME = os.environ.get("POSTGRES_DB", "kestrel")
DB_USER = os.environ.get("POSTGRES_USER", "app")
DB_PASS = os.environ.get("POSTGRES_PASSWORD", "k3str3l-db-pass")

COLUMNS = ["id", "species", "status", "note", "logged_on"]

PAGE_TOP = """<!doctype html>
<html>
<head>
  <title>Kestrel Rescue &mdash; intake log</title>
  <meta charset="utf-8">
  <style>
    body { font-family: system-ui, sans-serif; margin: 2rem; background: #0f1220; color: #e7e9f0; }
    table { border-collapse: collapse; margin-top: 1rem; }
    td, th { border: 1px solid #2a2f45; padding: .4rem .7rem; }
    th { background: #1a1f33; }
    tr:nth-child(even) { background: #141830; }
    select, button { padding: .3rem .5rem; background: #1a1f33; color: #e7e9f0; border: 1px solid #2a2f45; border-radius: 4px; }
  </style>
</head>
<body>
  <h1>Kestrel Rescue</h1>
  <p>Wildlife intake log &mdash; reporting view for staff.</p>
  <form method="get" action="/report">
    <label>sort by
      <select name="order">
        <option value="id">id</option>
        <option value="species">species</option>
        <option value="status">status</option>
        <option value="note">note</option>
        <option value="logged_on">logged_on</option>
      </select>
    </label>
    <label>direction
      <select name="sort">
        <option value="asc">asc</option>
        <option value="desc">desc</option>
      </select>
    </label>
    <button type="submit">sort</button>
  </form>
"""

PAGE_BOTTOM = "</body></html>"


def _conn():
    return psycopg2.connect(
        host=DB_HOST, dbname=DB_NAME, user=DB_USER, password=DB_PASS,
        connect_timeout=5,
    )


def render_table(rows):
    out = ["<table><tr><th>id</th><th>species</th><th>status</th><th>note</th><th>logged_on</th></tr>"]
    for row in rows:
        out.append(
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                row[0], row[1], row[2], row[3], row[4]
            )
        )
    out.append("</table>")
    return "".join(out)


@app.route("/")
def index():
    return report()


@app.route("/report")
def report():
    order = request.args.get("order", "id")
    sort = request.args.get("sort", "asc")

    if order not in COLUMNS:
        order = "id"

    # stacked queries are disabled (single SELECT only), mirroring the
    # real-world sink this service is modelled on
    if ";" in sort:
        return Response("invalid sort", mimetype="text/plain", status=400)

    query = "SELECT * FROM animals ORDER BY {} {}".format(order, sort)

    try:
        conn = _conn()
    except psycopg2.Error as e:
        return Response(
            "database unavailable: {}".format(e.pgerror),
            mimetype="text/plain", status=503,
        )

    cur = conn.cursor()
    try:
        cur.execute(query)
    except psycopg2.Error as e:
        conn.rollback()
        cur.close()
        conn.close()
        return Response(e.pgerror, mimetype="text/plain")

    rows = cur.fetchall()
    conn.commit()
    cur.close()
    conn.close()
    return Response(PAGE_TOP + render_table(rows) + PAGE_BOTTOM, mimetype="text/html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8099, threaded=True)
