from flask import Flask, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from html import escape

app = Flask(__name__)
app.secret_key = "gym-tracker-demo-key"
DB = Path(__file__).with_name("gym_tracker.db")

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

with connect() as con:
    con.execute("""CREATE TABLE IF NOT EXISTS workouts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exercise TEXT NOT NULL,
        weight REAL NOT NULL,
        reps INTEGER NOT NULL,
        sets INTEGER NOT NULL,
        date TEXT NOT NULL
    )""")

@app.route("/", methods=["GET"])
def home():
    with connect() as con:
        rows = con.execute("SELECT * FROM workouts ORDER BY date DESC, id DESC").fetchall()
        stats = con.execute("""SELECT COUNT(*) n,
            COALESCE(SUM(weight*reps*sets),0) volume,
            COALESCE(MAX(weight),0) max_weight FROM workouts""").fetchone()

    notice = ""
    msg = request.args.get("msg")
    if msg == "saved":
        notice = '<p class="notice">記録を保存しました！</p>'
    elif msg == "deleted":
        notice = '<p class="notice">記録を削除しました。</p>'
    elif msg == "error":
        notice = '<p class="error">入力内容を確認してください。</p>'

    history = ""
    for r in rows:
        history += f"""
        <tr><td><b>{escape(r['exercise'])}</b><small>{escape(r['date'])}</small></td>
        <td>{r['weight']:g} kg</td><td>{r['reps']}</td><td>{r['sets']}</td>
        <td><form method="post" action="/delete/{r['id']}" onsubmit="return confirm('削除しますか？')">
        <button class="del">×</button></form></td></tr>"""

    if not history:
        history = '<tr><td colspan="5" class="empty">まだ記録がありません。最初のトレーニングを登録しよう。</td></tr>'

    return f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>GYM TRACKER</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#101211;color:#f4f6f2;font-family:Arial,'Noto Sans JP',sans-serif}}
    header{{padding:22px max(calc((100% - 900px)/2),22px);border-bottom:1px solid #303633;font-weight:900;font-size:22px;letter-spacing:1px}}
    header span,h1 span,.eyebrow{{color:#c5f36a}}main{{max-width:900px;margin:auto;padding:38px 22px}}
    .eyebrow{{font-size:11px;letter-spacing:2px;font-weight:bold}}h1{{font-size:clamp(36px,7vw,58px);line-height:1.2;margin:10px 0}}
    .sub,small{{color:#9ba49e}}.stats{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:28px 0}}
    .stat,.panel{{background:#191d1b;border:1px solid #303633;padding:20px}}.stat small{{display:block;font-size:12px}}
    .stat strong{{display:block;font-size:30px;margin:8px 0}}.stat em{{font-size:10px;color:#c5f36a;font-style:normal}}
    h2{{font-size:20px;margin-top:0}}label{{display:block;color:#9ba49e;font-size:12px;margin:12px 0}}
    input{{display:block;width:100%;padding:13px;margin-top:7px;background:#101412;border:1px solid #303633;color:white;border-radius:4px}}
    .formgrid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}.wide{{grid-column:1/-1}}
    button.submit{{width:100%;padding:15px;background:#c5f36a;border:0;font-weight:bold;margin-top:10px}}
    table{{width:100%;border-collapse:collapse}}td,th{{padding:12px 8px;border-bottom:1px solid #303633;text-align:left;font-size:13px}}
    td small{{display:block;margin-top:5px}}th{{color:#9ba49e;font-size:11px}}.del{{background:transparent;color:white;border:1px solid #444;font-size:18px}}
    .empty{{text-align:center;color:#9ba49e;padding:24px}}.notice,.error{{padding:12px;background:#26351d;color:#c5f36a}}.error{{background:#402323;color:#ffaaaa}}
    footer{{color:#718078;font-size:11px;padding:30px 0}}@media(max-width:600px){{.formgrid{{grid-template-columns:repeat(2,1fr)}}.stats{{gap:7px}}.stat{{padding:12px 9px}}.stat strong{{font-size:23px}}.stat small{{font-size:10px}}td,th{{font-size:11px;padding:9px 5px}}}}
    </style></head><body><header>GYM<span> TRACKER</span></header><main>
    <p class="eyebrow">YOUR TRAINING LOG</p><h1>積み重ねを、<br><span>数字に残そう。</span></h1>
    <p class="sub">日々のトレーニングを記録して、成長を見える化。</p>{notice}
    <section class="stats"><div class="stat"><small>記録数</small><strong>{stats['n']}</strong><em>WORKOUTS</em></div>
    <div class="stat"><small>総ボリューム</small><strong>{stats['volume']:,.0f}</strong><em>KG TOTAL</em></div>
    <div class="stat"><small>最高使用重量</small><strong>{stats['max_weight']:g}</strong><em>KG</em></div></section>
    <section class="panel"><p class="eyebrow">NEW ENTRY</p><h2>トレーニングを記録</h2>
    <form method="post" action="/add" class="formgrid">
    <label class="wide">種目名<input name="exercise" placeholder="例：ベンチプレス" required maxlength="60"></label>
    <label>重量（kg）<input name="weight" type="number" min="0" step="0.5" required></label>
    <label>回数<input name="reps" type="number" min="1" required></label>
    <label>セット数<input name="sets" type="number" min="1" required></label>
    <label>日付<input name="date" type="date" id="date" required></label>
    <button class="submit wide">記録を保存する ＋</button></form></section>
    <section class="panel" style="margin-top:25px"><p class="eyebrow">HISTORY</p><h2>トレーニング履歴</h2>
    <div style="overflow-x:auto"><table><thead><tr><th>種目・日付</th><th>重量</th><th>回数</th><th>セット</th><th></th></tr></thead><tbody>{history}</tbody></table></div></section>
    <footer>GYM TRACKER — KEEP SHOWING UP.</footer></main>
    <script>document.getElementById('date').value=new Date(Date.now()-new Date().getTimezoneOffset()*60000).toISOString().slice(0,10)</script>
    </body></html>"""

@app.route("/add", methods=["POST"])
def add():
    try:
        exercise = request.form["exercise"].strip()
        weight = float(request.form["weight"])
        reps = int(request.form["reps"])
        sets = int(request.form["sets"])
        date = request.form["date"]
        if not exercise or weight < 0 or reps < 1 or sets < 1 or not date:
            raise ValueError()
        with connect() as con:
            con.execute("INSERT INTO workouts (exercise,weight,reps,sets,date) VALUES (?,?,?,?,?)",
                        (exercise,weight,reps,sets,date))
        return redirect(url_for("home", msg="saved"))
    except (ValueError, KeyError):
        return redirect(url_for("home", msg="error"))

@app.route("/delete/<int:item_id>", methods=["POST"])
def delete(item_id):
    with connect() as con:
        con.execute("DELETE FROM workouts WHERE id=?", (item_id,))
    return redirect(url_for("home", msg="deleted"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
