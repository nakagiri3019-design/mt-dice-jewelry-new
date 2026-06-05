from flask import Flask, request, redirect, url_for, session, Response, send_file, render_template_string
from datetime import datetime
import sqlite3, os, csv, io

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "mtdice-demo-secret")
DB_PATH = os.environ.get("DB_PATH", "data.db")
DEMO_USER = os.environ.get("DEMO_USER", "admin")
DEMO_PASS = os.environ.get("DEMO_PASS", "demo1234")

STATUSES = ["預り", "加工中", "納品準備", "納品済", "請求済"]

BASE_CSS = r'''
<style>
:root{--bg:#f4f6f9;--nav:#1f2937;--primary:#2563eb;--text:#0f172a;--muted:#64748b;--line:#d8dee8;--card:#fff;--soft:#f8fafc;--ok:#16a34a;--warn:#f59e0b;--danger:#dc2626;--shadow:0 10px 28px rgba(15,23,42,.06)}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans JP",sans-serif}.layout{display:grid;grid-template-columns:245px 1fr;min-height:100vh}.side{background:var(--nav);color:#fff;padding:28px 18px}.logo{font-size:20px;font-weight:900;line-height:1.35;margin-bottom:28px}.menu{display:grid;gap:8px}.menu a{color:#fff;text-decoration:none;padding:12px 14px;border-radius:10px;font-weight:800}.menu a.active,.menu a:hover{background:#374151}.main{padding:42px 46px}.top{display:flex;justify-content:space-between;align-items:center;gap:14px;margin-bottom:22px}h1{margin:0;font-size:30px}h2{margin:0;font-size:20px}.sub{color:var(--muted);font-size:13px}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px}.card,.panel{background:#fff;border:1px solid var(--line);border-radius:16px;box-shadow:var(--shadow)}.card{padding:18px}.card .num{font-size:28px;font-weight:900;margin-top:6px}.panel{padding:20px;margin-bottom:18px}.panel-head{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px}.buttons,.actions,.tabs{display:flex;gap:8px;flex-wrap:wrap}.btn,button{display:inline-block;border:1px solid #cfd7e3;background:#fff;color:#1f2937;border-radius:10px;padding:9px 13px;text-decoration:none;font-weight:800;font-size:13px;cursor:pointer}.primary{background:var(--primary)!important;color:#fff!important;border-color:var(--primary)!important}.danger{color:#b91c1c;border-color:#fecaca;background:#fff}.ok{color:#166534;border-color:#bbf7d0;background:#f0fdf4}.warn{color:#92400e;border-color:#fed7aa;background:#fffbeb}.table-wrap{overflow:auto;border:1px solid #e5eaf1;border-radius:12px}table{width:100%;border-collapse:collapse;background:#fff;min-width:900px}th,td{padding:11px 10px;border-bottom:1px solid #e5eaf1;text-align:left;font-size:13px;vertical-align:top}th{background:#f8fafc;color:#475569;font-weight:900}.num{text-align:right}.status{display:inline-block;border-radius:999px;padding:4px 9px;font-weight:900;font-size:12px;background:#eef2ff;color:#3730a3}.s加工中{background:#fff7ed;color:#9a3412}.s納品準備{background:#fffbeb;color:#92400e}.s納品済,.s請求済{background:#f0fdf4;color:#166534}.s預り{background:#f1f5f9;color:#334155}.form-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.form-grid.three{grid-template-columns:repeat(3,1fr)}.field label{display:block;font-size:13px;font-weight:900;margin-bottom:6px;color:#334155}input,select,textarea{width:100%;border:1px solid #cfd7e3;border-radius:10px;padding:10px 11px;font:inherit;background:#fff}textarea{min-height:90px}.wide{grid-column:1/-1}.mail-list{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:var(--shadow)}.mailrow{display:grid;grid-template-columns:88px 1fr 150px;gap:16px;text-decoration:none;color:var(--text);padding:16px 18px;border-bottom:1px solid #e5eaf1;align-items:start}.mailrow:hover{background:#f8fafc}.badge{display:inline-block;font-size:12px;border-radius:999px;padding:4px 10px;font-weight:900}.received{background:#ecfeff;color:#0e7490;border:1px solid #a5f3fc}.sent{background:#eff6ff;color:#1d4ed8;border:1px solid #bfdbfe}.subject{font-size:16px;font-weight:900;margin-bottom:5px}.meta{font-size:13px;color:var(--muted);margin-bottom:7px}.preview{font-size:14px;color:#334155;line-height:1.45;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.right{text-align:right;font-size:12px;color:#64748b}.pager{display:flex;justify-content:center;gap:8px;margin-top:22px}.pager a,.pager span{padding:9px 13px;border-radius:10px;border:1px solid #cfd7e3;background:#fff;color:#0f172a;text-decoration:none;font-weight:900}.pager .active{background:#2563eb;color:#fff;border-color:#2563eb}.thread{max-width:980px;margin:0 auto}.bubble{background:#fff;border:1px solid var(--line);border-radius:16px;margin-bottom:14px;box-shadow:var(--shadow);overflow:hidden}.bubble.sent{margin-left:80px}.bubble.received{margin-right:80px}.bubble-head{padding:12px 16px;background:#f8fafc;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;gap:10px}.bubble-body{padding:16px;white-space:pre-wrap;line-height:1.75}.reply{background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px;box-shadow:var(--shadow);margin-top:18px}.login-wrap{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px}.login-card{width:100%;max-width:420px;background:#fff;border:1px solid var(--line);border-radius:18px;padding:28px;box-shadow:var(--shadow)}
@media(max-width:1200px){
  body{background:#f4f6f9;}
  .layout{display:block;min-height:100vh;}
  .side{position:sticky;top:0;z-index:20;width:auto;padding:12px 12px 10px;background:#1f2937;box-shadow:0 4px 16px rgba(15,23,42,.16);}
  .logo{font-size:15px;line-height:1.25;margin:0 0 10px 0;white-space:nowrap;}
  .menu{display:flex;gap:7px;overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;padding-bottom:3px;}
  .menu a{white-space:nowrap;padding:9px 11px;font-size:13px;border-radius:999px;margin:0;}
  .main{padding:18px 12px 32px;}
  h1{font-size:22px;margin-bottom:14px;}
  .top{align-items:flex-start;flex-direction:column;gap:10px;margin-bottom:14px;}
  .tabs,.buttons{display:flex;gap:7px;overflow-x:auto;flex-wrap:nowrap;padding-bottom:4px;-webkit-overflow-scrolling:touch;}
  .tabs .btn,.buttons .btn{white-space:nowrap;}
  .cards{grid-template-columns:1fr;gap:10px;}
  .card{padding:16px;border-radius:14px;}
  .card .value{font-size:30px;}
  .panel{padding:14px;border-radius:14px;margin-bottom:14px;}
  .form-grid,.form-grid.three{grid-template-columns:1fr;}
  .table-wrap table{min-width:760px;}
  .mail-list{background:transparent;border:0;border-radius:0;box-shadow:none;display:grid;gap:10px;overflow:visible;}
  .mailrow{display:block;background:#fff;border:1px solid #dbe3ef;border-radius:14px;padding:13px 14px;color:var(--text);box-shadow:0 8px 20px rgba(15,23,42,.06);}
  .mailrow>div:first-child{margin-bottom:8px;}
  .subject{font-size:15px;line-height:1.35;margin:0 0 6px 0;}
  .meta{font-size:11px;line-height:1.45;white-space:normal;word-break:break-word;margin-bottom:8px;}
  .preview{font-size:13px;line-height:1.55;white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;}
  .right{display:flex;justify-content:space-between;align-items:center;gap:8px;text-align:left;margin-top:10px;font-size:11px;color:#64748b;}
  .badge{font-size:11px;padding:3px 9px;}
  .status{font-size:11px;padding:4px 8px;}
  .pager{position:sticky;bottom:0;background:rgba(244,246,249,.96);padding:10px 0;margin-top:14px;}
  .pager a,.pager span{padding:9px 12px;font-size:13px;}
  .thread{max-width:none;}
  .bubble.sent,.bubble.received{margin-left:0;margin-right:0;}
  .bubble-head{display:block;font-size:12px;}
  .bubble-body{font-size:14px;line-height:1.7;}
  textarea{min-height:150px;}
}
@media(max-width:520px){
  .main{padding:16px 10px 30px;}
  .btn,button{font-size:13px;padding:9px 11px;}
  .panel{padding:13px;}
  input,select,textarea{font-size:16px;}
}
</style>
'''

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def yen(v):
    try: return "¥{:,.0f}".format(int(v or 0))
    except Exception: return "¥0"
app.jinja_env.filters['yen'] = yen

def init_db():
    con = db(); c=con.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE, date TEXT, client TEXT, item TEXT, material TEXT, qty INTEGER, work TEXT, due TEXT, amount INTEGER, status TEXT, checker TEXT, memo TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, person TEXT, email TEXT, phone TEXT, closing_day TEXT, payment_site TEXT, memo TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, client TEXT, kind TEXT, subject TEXT, person TEXT, body TEXT, attachment_name TEXT, related_code TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS mail_threads(id INTEGER PRIMARY KEY AUTOINCREMENT, client TEXT, contact_name TEXT, contact_email TEXT, subject TEXT, related_code TEXT, status TEXT, updated_at TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS mail_messages(id INTEGER PRIMARY KEY AUTOINCREMENT, thread_id INTEGER, direction TEXT, sent_at TEXT, sender_name TEXT, sender_email TEXT, recipient_name TEXT, recipient_email TEXT, body TEXT, attachment_name TEXT)")
    con.commit()
    if c.execute("SELECT COUNT(*) FROM clients").fetchone()[0]==0:
        c.executemany("INSERT INTO clients(name,person,email,phone,closing_day,payment_site,memo) VALUES(?,?,?,?,?,?,?)",[
            ("ソラボルジュエリー","金","taku@soraboljewelry.com","","月末","翌月末","K18・Pt900・SV925加工"),
            ("リベルタ","井上","ayaka@libertaty.jp","","月末","翌月末","18K/SV925/PT900パーツ"),
            ("URUOI商事","綾田","tayata@uluoi.com","","月末","翌月15日","OEM・CAD・石留め加工"),
        ])
    if c.execute("SELECT COUNT(*) FROM items").fetchone()[0]==0:
        items=[
            ("MTD-202605-001","2026/05/08","ソラボルジュエリー","K18ブレスレット用パーツ","K18",1,"クリップ・プレート・丸カン・クラスプ加工","2026/05/15",620000,"請求済","野口修造","発注書SBJ-20260508-001"),
            ("MTD-202605-002","2026/05/08","ソラボルジュエリー","Pt900リング・ペンダント製品","Pt900",3,"石留め・仕上げ・検品","2026/05/15",660000,"請求済","野口修造","納品済み"),
            ("MTD-202605-003","2026/05/08","ソラボルジュエリー","SV925ネックレスクロストップ","SV925",5,"ロジウムメッキ・いぶし加工","2026/05/15",360000,"請求済","野口修造","検品確認書あり"),
            ("MTD-202605-004","2026/05/13","リベルタ","18kパーツ","18K",6,"パーツ加工・仕上げ","2026/06/30",220000,"加工中","野口修造","D011請求対象"),
            ("MTD-202605-005","2026/05/14","リベルタ","SV925パーツ","SV925",10,"研磨・検品","2026/06/30",30000,"加工中","野口修造","D011請求対象"),
            ("MTD-202605-006","2026/05/16","リベルタ","PT900パーツ","PT900",4,"成形・仕上げ","2026/06/30",110000,"納品準備","野口修造","D011請求対象"),
            ("MTD-202605-007","2026/05/10","URUOI商事","K18YGダイヤモンドリング","K18YG",1,"CAD・原型・石留め","2026/06/15",880000,"納品済","野口修造","INV-202605-01"),
            ("MTD-202605-008","2026/05/10","URUOI商事","Pt900ルビーペンダントトップ","Pt900",1,"中枠加工・石留め・研磨","2026/06/15",760000,"納品済","野口修造","画像確認済み"),
            ("MTD-202605-009","2026/05/10","URUOI商事","SV925 OEM製造","SV925",12,"OEM製造・検品・梱包","2026/06/15",967000,"納品済","野口修造","請求書送付済み"),
        ]
        c.executemany("INSERT INTO items(code,date,client,item,material,qty,work,due,amount,status,checker,memo) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",items)
    if c.execute("SELECT COUNT(*) FROM messages").fetchone()[0]==0:
        msgs=[
            ("2026/05/08 10:15","ソラボルジュエリー","発注","発注書SBJ-20260508-001の確認","金","発注書を添付。納品日は5月15日希望。","発注書PDF","MTD-202605-001"),
            ("2026/05/15 15:08","ソラボルジュエリー","納品","納品書・検品確認書の送付","金","納品書、納品明細、検品仕上げ確認書を送付。","納品書PDF","MTD-202605-001"),
            ("2026/05/18 11:20","ソラボルジュエリー","請求","請求書B021の送付","金","請求金額1,903,000円、支払期日2026/06/30。","請求書PDF","MTD-202605-001"),
            ("2026/05/29 13:40","リベルタ","請求","D011 請求書送付の件","井上","18k/SV925/PT900パーツ加工分。請求金額2,060,000円。","請求書PDF","MTD-202605-004"),
            ("2026/05/10 14:25","URUOI商事","請求","INV-202605-01 請求書送付","綾田","OEM・CAD・石留め加工分。請求金額2,607,000円。","請求書PDF","MTD-202605-007"),
        ]
        c.executemany("INSERT INTO messages(date,client,kind,subject,person,body,attachment_name,related_code) VALUES(?,?,?,?,?,?,?,?)",msgs)
    if c.execute("SELECT COUNT(*) FROM mail_threads").fetchone()[0] < 20:
        c.execute("DELETE FROM mail_messages"); c.execute("DELETE FROM mail_threads")
        base=[]
        names=[("ソラボルジュエリー","金","taku@soraboljewelry.com","SBJ"),("リベルタ","井上","ayaka@libertaty.jp","LBT"),("URUOI商事","綾田","tayata@uluoi.com","ULU")]
        subjects=["K18チャーム追加分の概算について","SV925パーツ再加工の相談","OEM追加ロットの件","納品書の控えについて","18kパーツ次回数量について","ルビーペンダントトップ画像の件","検品確認書の記載について","PT900パーツ写真確認","3D CADデータ確認日程","雑談：工具店の件","請求書D011の社内確認","次回OEMの石違い案","SV925クロスチャーム次回分","加工スケジュールの確認","仕上げ加工の追加相談","K18製作用パーツ・Pt900/SV925製品の件","請求書B021の送付","納品書・検品仕上げ確認書の送付","D011 請求書送付の件","INV-202605-01 請求書送付","PT900リング製品のサイズ確認","CADデザイン修正の件","GW明けの納品について","雑談：御徒町の件","B021支払予定の確認"]
        for i,subj in enumerate(subjects,1):
            client,person,email,prefix=names[i%3]
            day=min(28, 1+i)
            updated=f"2026/05/{day:02d} {9+i%10:02d}:{(i*7)%60:02d}"
            status=["未対応","確認中","返信済み"][i%3]
            code=f"{prefix}-202605-{i:03d}"
            cur=c.execute("INSERT INTO mail_threads(client,contact_name,contact_email,subject,related_code,status,updated_at) VALUES(?,?,?,?,?,?,?)",(client,person,email,subj,code,status,updated))
            tid=cur.lastrowid
            body=f"野口様\n\nお世話になっております。{client}の{person}です。\n\n{subj}について確認をお願いいたします。\n加工品・納品書・請求書の内容もあわせて確認したいです。\n\nよろしくお願いいたします。"
            c.execute("INSERT INTO mail_messages(thread_id,direction,sent_at,sender_name,sender_email,recipient_name,recipient_email,body,attachment_name) VALUES(?,?,?,?,?,?,?,?,?)",(tid,"received",updated,person,email,"野口","volca7000@gmail.com",body,""))
            if status=="返信済み":
                reply=f"{client}\n{person}様\n\nお世話になっております。\n株式会社M.T DICEの野口です。\n\n内容確認いたしました。\n引き続きよろしくお願いいたします。"
                c.execute("INSERT INTO mail_messages(thread_id,direction,sent_at,sender_name,sender_email,recipient_name,recipient_email,body,attachment_name) VALUES(?,?,?,?,?,?,?,?,?)",(tid,"sent",updated,"野口","volca7000@gmail.com",person,email,reply,""))
        con.commit()
    con.close()
init_db()

def logged_in(): return session.get('logged_in') is True

def layout(content, active="dashboard"):
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>M.T DICE</title>{BASE_CSS}</head><body><div class="layout"><aside class="side"><div class="logo">M.T DICE<br>Jewelry Manager</div><nav class="menu"><a class="{'active' if active=='dashboard' else ''}" href="/dashboard">ダッシュボード</a><a class="{'active' if active=='ledger' else ''}" href="/dashboard#ledger">預り品・加工品</a><a class="{'active' if active=='clients' else ''}" href="/dashboard#clients">取引先</a><a href="/payment_schedule">入金予定</a><a href="/report">帳票</a><a class="{'active' if active=='mail' else ''}" href="/mail">メール</a><a href="/mail/compose">新規メール</a><a href="/logout">ログアウト</a></nav></aside><main class="main">{content}</main></div></body></html>'''

@app.route('/', methods=['GET','POST'])
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        if request.form.get('username')==DEMO_USER and request.form.get('password')==DEMO_PASS:
            session['logged_in']=True
            return redirect(url_for('dashboard'))
        err='<div class="danger" style="padding:10px;border-radius:10px;margin-bottom:12px">ユーザー名またはパスワードが違います</div>'
    else: err=''
    if logged_in(): return redirect(url_for('dashboard'))
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ログイン</title>{BASE_CSS}</head><body><div class="login-wrap"><div class="login-card"><h1>M.T DICE</h1><p class="sub">ジュエリー加工管理システム</p>{err}<form method="post" action="/login"><div class="field"><label>ID</label><input name="username" value="admin"></div><div class="field" style="margin-top:12px"><label>パスワード</label><input name="password" type="password" value="demo1234"></div><button class="primary" style="width:100%;margin-top:18px">ログイン</button></form><p class="sub">ID：admin / PW：demo1234</p></div></div></body></html>'''

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('login'))

@app.route('/health')
def health(): return {'ok': True, 'version': 'single-file-full-v2-mobile-mail'}

@app.route('/dashboard')
def dashboard():
    if not logged_in(): return redirect(url_for('login'))
    con=db(); q=request.args.get('q','').strip(); st=request.args.get('status','').strip(); client=request.args.get('client','').strip()
    sql="SELECT * FROM items WHERE 1=1"; params=[]
    if q:
        sql += " AND (code LIKE ? OR client LIKE ? OR item LIKE ? OR work LIKE ?)"; like=f"%{q}%"; params += [like]*4
    if st: sql += " AND status=?"; params.append(st)
    if client: sql += " AND client=?"; params.append(client)
    sql += " ORDER BY id DESC"
    items=con.execute(sql,params).fetchall(); clients=con.execute("SELECT * FROM clients ORDER BY name").fetchall(); messages=con.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 20").fetchall()
    total=con.execute("SELECT COUNT(*) FROM items").fetchone()[0]; progress=con.execute("SELECT COUNT(*) FROM items WHERE status='加工中'").fetchone()[0]; done=con.execute("SELECT COUNT(*) FROM items WHERE status IN ('納品済','請求済')").fetchone()[0]; amount=con.execute("SELECT COALESCE(SUM(amount),0) FROM items").fetchone()[0]
    con.close()
    content=render_template_string('''<div class="top"><div><h1>ダッシュボード</h1><div class="sub">ジュエリー加工管理・メール管理システム</div></div><div class="buttons"><a class="btn primary" href="/mail">メールを開く</a><a class="btn" href="/payment_schedule">入金予定</a><a class="btn" href="/report">帳票</a></div></div>
<div class="cards"><div class="card"><div class="sub">預り件数</div><div class="num">{{total}}</div></div><div class="card"><div class="sub">加工中</div><div class="num">{{progress}}</div></div><div class="card"><div class="sub">納品済/請求済</div><div class="num">{{done}}</div></div><div class="card"><div class="sub">請求予定額</div><div class="num">{{amount|yen}}</div></div></div>
<section class="panel"><div class="panel-head"><h2>検索・絞り込み</h2></div><form method="get" action="/dashboard" class="form-grid"><div class="field"><label>キーワード</label><input name="q" value="{{q}}"></div><div class="field"><label>ステータス</label><select name="status"><option value="">全て</option>{% for s in statuses %}<option {% if st==s %}selected{% endif %}>{{s}}</option>{% endfor %}</select></div><div class="field"><label>取引先</label><select name="client"><option value="">全て</option>{% for c in clients %}<option value="{{c.name}}" {% if client==c.name %}selected{% endif %}>{{c.name}}</option>{% endfor %}</select></div><div class="field"><label>&nbsp;</label><button class="primary">検索</button></div></form></section>
<section class="panel" id="ledger"><div class="panel-head"><h2>預り品・加工進捗台帳</h2><a class="btn primary" href="#add">新規登録へ</a></div><div class="table-wrap"><table><thead><tr><th>管理番号</th><th>預り日</th><th>取引先</th><th>品目</th><th>素材</th><th>数量</th><th>加工内容</th><th>予定納品日</th><th>請求予定額</th><th>状態</th><th>操作</th></tr></thead><tbody>{% for x in items %}<tr><td>{{x.code}}</td><td>{{x.date}}</td><td>{{x.client}}</td><td>{{x.item}}</td><td>{{x.material}}</td><td>{{x.qty}}</td><td>{{x.work}}</td><td>{{x.due}}</td><td class="num">{{x.amount|yen}}</td><td><span class="status s{{x.status}}">{{x.status}}</span></td><td><div class="actions"><a class="btn" href="/status/{{x.code}}/加工中">加工中</a><a class="btn" href="/status/{{x.code}}/納品済">納品済</a><a class="btn ok" href="/status/{{x.code}}/請求済">請求済</a><a class="btn" href="/document/invoice/{{x.code}}">請求書</a><a class="btn" href="/document/delivery/{{x.code}}">納品書</a></div></td></tr>{% endfor %}</tbody></table></div></section>
<section class="panel" id="add"><div class="panel-head"><h2>新規預り登録</h2></div><form method="post" action="/add_item" class="form-grid"><div class="field"><label>取引先</label><input name="client" value="ソラボルジュエリー"></div><div class="field"><label>品目</label><input name="item" value="K18チャーム"></div><div class="field"><label>素材</label><input name="material" value="K18"></div><div class="field"><label>数量</label><input name="qty" type="number" value="1"></div><div class="field"><label>加工内容</label><input name="work" value="加工・仕上げ"></div><div class="field"><label>予定納品日</label><input name="due" value="2026/06/30"></div><div class="field"><label>金額</label><input name="amount" type="number" value="100000"></div><div class="field"><label>状態</label><select name="status">{% for s in statuses %}<option>{{s}}</option>{% endfor %}</select></div><div class="field wide"><label>メモ</label><input name="memo"></div><div class="field"><button class="primary">登録</button></div></form></section>
<section class="panel" id="clients"><div class="panel-head"><h2>取引先マスター</h2></div><div class="table-wrap"><table><thead><tr><th>取引先</th><th>担当者</th><th>メール</th><th>締日</th><th>入金サイト</th><th>メモ</th></tr></thead><tbody>{% for c in clients %}<tr><td>{{c.name}}</td><td>{{c.person}}</td><td>{{c.email}}</td><td>{{c.closing_day}}</td><td>{{c.payment_site}}</td><td>{{c.memo}}</td></tr>{% endfor %}</tbody></table></div></section>
<section class="panel"><div class="panel-head"><h2>メール・連絡履歴</h2><a class="btn" href="/mail">スレッドメールへ</a></div><div class="table-wrap"><table><thead><tr><th>日時</th><th>取引先</th><th>分類</th><th>件名</th><th>担当者</th><th>内容</th><th>添付</th></tr></thead><tbody>{% for m in messages %}<tr><td>{{m.date}}</td><td>{{m.client}}</td><td>{{m.kind}}</td><td>{{m.subject}}</td><td>{{m.person}}</td><td>{{m.body}}</td><td>{{m.attachment_name}}</td></tr>{% endfor %}</tbody></table></div></section>''', total=total, progress=progress, done=done, amount=amount, items=items, clients=clients, messages=messages, statuses=STATUSES, q=q, st=st, client=client)
    return layout(content,'dashboard')

@app.route('/add_item', methods=['POST'])
def add_item():
    if not logged_in(): return redirect(url_for('login'))
    con=db(); count=con.execute("SELECT COUNT(*) FROM items").fetchone()[0]+1; code=request.form.get('code') or f"MTD-202606-{count:03d}"
    con.execute("INSERT OR REPLACE INTO items(code,date,client,item,material,qty,work,due,amount,status,checker,memo) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(code,datetime.now().strftime('%Y/%m/%d'),request.form.get('client'),request.form.get('item'),request.form.get('material'),int(request.form.get('qty') or 0),request.form.get('work'),request.form.get('due'),int(request.form.get('amount') or 0),request.form.get('status') or '預り','野口修造',request.form.get('memo','')))
    con.commit(); con.close(); return redirect(url_for('dashboard'))

@app.route('/status/<code>/<status>')
def status(code,status):
    if not logged_in(): return redirect(url_for('login'))
    con=db(); con.execute("UPDATE items SET status=? WHERE code=?",(status,code)); con.commit(); con.close(); return redirect(url_for('dashboard'))

@app.route('/payment_schedule')
def payment_schedule():
    if not logged_in(): return redirect(url_for('login'))
    con=db(); rows=con.execute("SELECT due, client, code, item, amount, status FROM items ORDER BY due, client").fetchall(); total=con.execute("SELECT COALESCE(SUM(amount),0) FROM items").fetchone()[0]; con.close()
    content=render_template_string('''<div class="top"><h1>入金・支払予定</h1><a class="btn" href="/dashboard">戻る</a></div><section class="panel"><div class="panel-head"><h2>予定一覧</h2><div class="num">合計 {{total|yen}}</div></div><div class="table-wrap"><table><thead><tr><th>予定日</th><th>取引先</th><th>管理番号</th><th>品目</th><th>金額</th><th>状態</th></tr></thead><tbody>{% for r in rows %}<tr><td>{{r.due}}</td><td>{{r.client}}</td><td>{{r.code}}</td><td>{{r.item}}</td><td class="num">{{r.amount|yen}}</td><td>{{r.status}}</td></tr>{% endfor %}</tbody></table></div></section>''', rows=rows,total=total)
    return layout(content,'dashboard')

@app.route('/report')
def report():
    if not logged_in(): return redirect(url_for('login'))
    con=db(); items=con.execute("SELECT * FROM items ORDER BY id").fetchall(); messages=con.execute("SELECT * FROM messages ORDER BY id DESC").fetchall(); con.close()
    content=render_template_string('''<div class="top"><h1>帳票・バックアップ</h1><div class="buttons"><a class="btn" href="/csv/items">台帳CSV</a><a class="btn" href="/csv/messages">連絡履歴CSV</a><a class="btn" href="/dashboard">戻る</a></div></div><section class="panel"><h2>預り品台帳</h2><div class="table-wrap"><table><thead><tr><th>管理番号</th><th>取引先</th><th>品目</th><th>金額</th><th>状態</th></tr></thead><tbody>{% for x in items %}<tr><td>{{x.code}}</td><td>{{x.client}}</td><td>{{x.item}}</td><td>{{x.amount|yen}}</td><td>{{x.status}}</td></tr>{% endfor %}</tbody></table></div></section>''', items=items, messages=messages)
    return layout(content,'dashboard')

@app.route('/csv/items')
def csv_items():
    if not logged_in(): return redirect(url_for('login'))
    con=db(); rows=con.execute("SELECT code,date,client,item,material,qty,work,due,amount,status,checker,memo FROM items ORDER BY id").fetchall(); con.close(); out=io.StringIO(); w=csv.writer(out); w.writerow(["管理番号","預り日","取引先","品目","素材","数量","加工内容","予定納品日","金額","状態","確認者","メモ"]); [w.writerow(list(r)) for r in rows]; return Response('\ufeff'+out.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=items.csv'})
@app.route('/csv/messages')
def csv_messages():
    if not logged_in(): return redirect(url_for('login'))
    con=db(); rows=con.execute("SELECT date,client,kind,subject,person,body,attachment_name,related_code FROM messages ORDER BY id").fetchall(); con.close(); out=io.StringIO(); w=csv.writer(out); w.writerow(["日時","取引先","分類","件名","担当者","内容","添付","関連番号"]); [w.writerow(list(r)) for r in rows]; return Response('\ufeff'+out.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=messages.csv'})

@app.route('/document/<doc_type>/<code>')
def document(doc_type,code):
    if not logged_in(): return redirect(url_for('login'))
    con=db(); item=con.execute("SELECT * FROM items WHERE code=?",(code,)).fetchone(); con.close(); title='納品書' if doc_type=='delivery' else '請求書'
    content=render_template_string('''<div class="top"><h1>{{title}}</h1><button onclick="window.print()">印刷</button></div><section class="panel" style="max-width:760px"><h2>株式会社M.T DICE</h2><p>宛先：{{item.client}} 御中</p><hr><p>管理番号：{{item.code}}</p><p>品目：{{item.item}}</p><p>素材：{{item.material}}</p><p>数量：{{item.qty}}</p><p>加工内容：{{item.work}}</p><p>予定日：{{item.due}}</p><h2>金額：{{item.amount|yen}}</h2></section>''', item=item,title=title)
    return layout(content,'dashboard')

@app.route('/mail')
def mail_list():
    if not logged_in(): return redirect(url_for('login'))
    box=request.args.get('box','inbox'); page=max(1, int(request.args.get('page',1))); per=10; off=(page-1)*per
    con=db(); where=''; title='すべてのメール'
    if box=='inbox': where="WHERE EXISTS(SELECT 1 FROM mail_messages m WHERE m.thread_id=t.id AND m.direction='received')"; title='受信箱'
    elif box=='sent': where="WHERE EXISTS(SELECT 1 FROM mail_messages m WHERE m.thread_id=t.id AND m.direction='sent')"; title='送信済み'
    elif box=='open': where="WHERE t.status IN ('未対応','確認中')"; title='未対応'
    elif box=='replied': where="WHERE t.status='返信済み'"; title='返信済み'
    total=con.execute("SELECT COUNT(*) FROM mail_threads t "+where).fetchone()[0]; pages=max(1,(total+per-1)//per)
    rows=con.execute(f"""SELECT t.*, lm.body latest_body, lm.direction latest_direction, lm.sent_at latest_sent_at FROM mail_threads t LEFT JOIN mail_messages lm ON lm.id=(SELECT id FROM mail_messages m2 WHERE m2.thread_id=t.id ORDER BY id DESC LIMIT 1) {where} ORDER BY t.updated_at DESC LIMIT ? OFFSET ?""",(per,off)).fetchall(); con.close()
    content=render_template_string('''<div class="top"><h1>{{title}}</h1><a class="btn primary" href="/mail/compose">＋ 新規メール</a></div><div class="tabs"><a class="btn {% if box=='inbox' %}primary{% endif %}" href="/mail?box=inbox">受信箱</a><a class="btn {% if box=='sent' %}primary{% endif %}" href="/mail?box=sent">送信済み</a><a class="btn {% if box=='all' %}primary{% endif %}" href="/mail?box=all">すべて</a><a class="btn {% if box=='open' %}primary{% endif %}" href="/mail?box=open">未対応</a><a class="btn {% if box=='replied' %}primary{% endif %}" href="/mail?box=replied">返信済み</a></div><p class="sub">全{{total}}件 / {{page}}ページ目（全{{pages}}ページ）</p><div class="mail-list">{% for r in rows %}<a class="mailrow" href="/mail/thread/{{r.id}}"><div>{% if r.latest_direction=='sent' %}<span class="badge sent">送信</span>{% else %}<span class="badge received">受信</span>{% endif %}</div><div><div class="subject">{{r.subject}}</div><div class="meta">{{r.client}} ｜ {{r.contact_name}} &lt;{{r.contact_email}}&gt; ｜ 関連番号：{{r.related_code}}</div><div class="preview">{{r.latest_body}}</div></div><div class="right"><div>{{r.latest_sent_at or r.updated_at}}</div><span class="status">{{r.status}}</span></div></a>{% endfor %}</div>{% if pages>1 %}<div class="pager">{% if page>1 %}<a href="/mail?box={{box}}&page={{page-1}}">前へ</a>{% else %}<span>前へ</span>{% endif %}{% for p in range(1,pages+1) %}{% if p==page %}<span class="active">{{p}}</span>{% else %}<a href="/mail?box={{box}}&page={{p}}">{{p}}</a>{% endif %}{% endfor %}{% if page<pages %}<a href="/mail?box={{box}}&page={{page+1}}">次へ</a>{% else %}<span>次へ</span>{% endif %}</div>{% endif %}''', rows=rows,title=title,box=box,total=total,page=page,pages=pages)
    return layout(content,'mail')

@app.route('/mail/thread/<int:thread_id>', methods=['GET','POST'])
def mail_thread(thread_id):
    if not logged_in(): return redirect(url_for('login'))
    con=db()
    if request.method=='POST':
        body=request.form.get('body','').strip()
        if body:
            thread=con.execute("SELECT * FROM mail_threads WHERE id=?",(thread_id,)).fetchone(); now=datetime.now().strftime('%Y/%m/%d %H:%M')
            con.execute("INSERT INTO mail_messages(thread_id,direction,sent_at,sender_name,sender_email,recipient_name,recipient_email,body,attachment_name) VALUES(?,?,?,?,?,?,?,?,?)",(thread_id,'sent',now,'野口','volca7000@gmail.com',thread['contact_name'],thread['contact_email'],body,''))
            con.execute("UPDATE mail_threads SET status=?, updated_at=? WHERE id=?",('返信済み',now,thread_id)); con.commit()
        con.close(); return redirect(url_for('mail_thread',thread_id=thread_id))
    thread=con.execute("SELECT * FROM mail_threads WHERE id=?",(thread_id,)).fetchone(); msgs=con.execute("SELECT * FROM mail_messages WHERE thread_id=? ORDER BY id ASC",(thread_id,)).fetchall(); con.close()
    content=render_template_string('''<div class="top"><div><h1>{{thread.subject}}</h1><div class="sub">{{thread.client}} ｜ {{thread.contact_name}} ｜ {{thread.contact_email}} ｜ {{thread.related_code}}</div></div><a class="btn" href="/mail">戻る</a></div><div class="thread"><section class="panel"><div class="buttons"><strong>ステータス：{{thread.status}}</strong><a class="btn" href="/mail/thread/{{thread.id}}/status/未対応">未対応にする</a><a class="btn warn" href="/mail/thread/{{thread.id}}/status/確認中">確認中にする</a><a class="btn ok" href="/mail/thread/{{thread.id}}/status/返信済み">返信済みにする</a></div></section>{% for m in msgs %}<div class="bubble {{m.direction}}"><div class="bubble-head"><strong>{% if m.direction=='sent' %}送信{% else %}受信{% endif %}　{{m.sent_at}}</strong><span class="meta">{{m.sender_name}} &lt;{{m.sender_email}}&gt; → {{m.recipient_name}} &lt;{{m.recipient_email}}&gt;</span></div><div class="bubble-body">{{m.body}}</div></div>{% endfor %}<section class="reply"><h2>メール返信</h2><form method="post"><textarea name="body" rows="7" placeholder="返信内容を入力してください"></textarea><p><button class="primary">送信する</button></p></form></section></div>''', thread=thread,msgs=msgs)
    return layout(content,'mail')

@app.route('/mail/thread/<int:thread_id>/status/<status>')
def mail_status(thread_id,status):
    if not logged_in(): return redirect(url_for('login'))
    con=db(); con.execute("UPDATE mail_threads SET status=?, updated_at=? WHERE id=?",(status,datetime.now().strftime('%Y/%m/%d %H:%M'),thread_id)); con.commit(); con.close(); return redirect(url_for('mail_thread',thread_id=thread_id))

@app.route('/mail/compose', methods=['GET','POST'])
def mail_compose():
    if not logged_in(): return redirect(url_for('login'))
    if request.method=='POST':
        con=db(); now=datetime.now().strftime('%Y/%m/%d %H:%M');
        cur=con.execute("INSERT INTO mail_threads(client,contact_name,contact_email,subject,related_code,status,updated_at) VALUES(?,?,?,?,?,?,?)",(request.form.get('client'),request.form.get('contact_name'),request.form.get('contact_email'),request.form.get('subject'),request.form.get('related_code'),'送信済み',now)); tid=cur.lastrowid
        con.execute("INSERT INTO mail_messages(thread_id,direction,sent_at,sender_name,sender_email,recipient_name,recipient_email,body,attachment_name) VALUES(?,?,?,?,?,?,?,?,?)",(tid,'sent',now,'野口','volca7000@gmail.com',request.form.get('contact_name'),request.form.get('contact_email'),request.form.get('body'),'')); con.commit(); con.close(); return redirect(url_for('mail_thread',thread_id=tid))
    content='''<div class="top"><h1>新規メール作成</h1><a class="btn" href="/mail">戻る</a></div><section class="panel"><form method="post" class="form-grid"><div class="field"><label>宛先会社名</label><input name="client" value="ソラボルジュエリー"></div><div class="field"><label>担当者名</label><input name="contact_name" value="金"></div><div class="field"><label>メールアドレス</label><input name="contact_email" value="taku@soraboljewelry.com"></div><div class="field"><label>関連番号</label><input name="related_code" value="MTD-202606-001"></div><div class="field wide"><label>件名</label><input name="subject" value="加工品確認の件"></div><div class="field wide"><label>本文</label><textarea name="body" rows="10">ソラボルジュエリー株式会社\n金様\n\nお世話になっております。\n株式会社M.T DICEの野口です。\n\n下記加工品につきまして、内容をご確認いただけますでしょうか。\n\nよろしくお願いいたします。</textarea></div><div class="field"><button class="primary">送信済みとして保存</button></div></form></section>'''
    return layout(content,'mail')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT',8300)), debug=False)
