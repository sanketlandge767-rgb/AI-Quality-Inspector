import io, os, sqlite3, uuid
from contextlib import closing
from datetime import datetime

import cv2
import numpy as np
from flask import Flask, abort, redirect, render_template, request, send_file, url_for
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from detector import inspect

BASE = os.path.dirname(os.path.abspath(__file__))
UPLOADS = os.path.join(BASE, "static", "uploads")
DB = os.path.join(BASE, "inspections.db")
os.makedirs(UPLOADS, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024


def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        cur = con.execute(sql, args)
        return cur.fetchall() if cur.description else cur.lastrowid


query("""CREATE TABLE IF NOT EXISTS inspections(id INTEGER PRIMARY KEY, product TEXT, filename TEXT,
         result TEXT, score REAL, category TEXT, area REAL, regions INTEGER, created TEXT)""")


def page(name, **data):
    return render_template("index.html", page=name, **data)


def record(item_id):
    rows = query("SELECT * FROM inspections WHERE id=?", (item_id,))
    return rows[0] if rows else abort(404)


@app.route("/")
def dashboard():
    s = query("SELECT COUNT(*) total, COALESCE(SUM(result='DEFECTIVE'),0) bad FROM inspections")[0]
    days = query("""SELECT substr(created,1,10) d, SUM(result!='DEFECTIVE') good, SUM(result='DEFECTIVE') bad
                    FROM inspections GROUP BY d ORDER BY d DESC LIMIT 7""")
    return page("dashboard", total=s["total"], bad=s["bad"], days=[dict(r) for r in days][::-1],
                rows=query("SELECT * FROM inspections ORDER BY id DESC LIMIT 5"))


@app.route("/inspect", methods=["GET", "POST"])
def inspect_page():
    if request.method == "GET":
        return page("inspect")
    f = request.files.get("image")
    name = request.form.get("product", "").strip()[:80] or "Unnamed product"
    if not f or not f.filename.lower().endswith((".jpg", ".jpeg", ".png")):
        return page("inspect", error="Choose a JPG, JPEG or PNG image."), 400
    data = np.frombuffer(f.read(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None
    if img is None or min(img.shape[:2]) < 100:
        return page("inspect", error="The image is unreadable or smaller than 100 pixels."), 400
    out, result, score, category, area, regions = inspect(img)
    filename = uuid.uuid4().hex + ".jpg"
    cv2.imwrite(os.path.join(UPLOADS, filename), out)
    new_id = query("INSERT INTO inspections VALUES(NULL,?,?,?,?,?,?,?,?)",
                   (name, filename, result, score, category, area, regions,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    return redirect(url_for("report", item_id=new_id))


@app.route("/history")
@app.route("/reports", endpoint="reports")
def history():
    q = request.args.get("q", "").strip()
    result = request.args.get("result", "")
    rows = query("SELECT * FROM inspections WHERE product LIKE ? AND (?='' OR result=?) ORDER BY id DESC",
                 (f"%{q}%", result, result))
    return page("reports" if request.path == "/reports" else "history", rows=rows, q=q, result=result)


@app.route("/report/<int:item_id>")
def report(item_id):
    return page("report", r=record(item_id))


@app.route("/report/<int:item_id>/pdf")
def pdf(item_id):
    r = record(item_id)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, 790, "AI Quality Inspector - Inspection Report")
    c.setFont("Helvetica", 11)
    lines = [f"Report ID: {r['id']}", f"Product: {r['product']}", f"Result: {r['result']}",
             f"Category (shape-based estimate): {r['category']}", f"Anomaly score: {r['score']} / 100",
             f"Anomalous area: {r['area']}% in {r['regions']} region(s)", f"Inspected: {r['created']}",
             "Method: OpenCV heuristic, not a trained model. The score is not a probability."]
    for i, line in enumerate(lines):
        c.drawString(50, 755 - i * 20, line)
    path = os.path.join(UPLOADS, r["filename"])
    if os.path.exists(path):
        c.drawImage(path, 50, 150, width=495, height=420, preserveAspectRatio=True)
    c.save()
    buf.seek(0)
    return send_file(buf, mimetype="application/pdf", as_attachment=True,
                     download_name=f"inspection_{item_id}.pdf")


@app.route("/about")
def about():
    return page("about")


@app.errorhandler(413)
def too_large(_):
    return page("inspect", error="File is over 8 MB. Choose a smaller image."), 413


@app.errorhandler(404)
def missing(_):
    return page("missing"), 404


if __name__ == "__main__":
    app.run(debug=False)
