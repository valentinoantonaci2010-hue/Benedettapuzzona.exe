import os
import sqlite3
import hashlib
from datetime import datetime
from functools import wraps
from flask import (
    Flask, request, render_template_string,
    session, redirect, url_for, send_from_directory
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "chiave-segreta-benedetta-2027")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Valeanto2010!")
DB_NAME = "utenti_sito.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS utenti (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                data_iscrizione TEXT NOT NULL
            )
        """)

def solo_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("login_admin"))
        return f(*args, **kwargs)
    return decorated

@app.route("/foto/<path:filename>")
def foto(filename):
    return send_from_directory(".", filename)

CSS_BASE = """
<style>
@import url('https://googleapis.com');

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: 'Poppins', sans-serif;
    min-height: 100vh;
    color: #38243e;
    background:
        radial-gradient(circle at 10% 10%, #ffd7e9, transparent 40%),
        radial-gradient(circle at 90% 90%, #dcd0ff, transparent 40%),
        #fff8fc;
    padding: 25px;
}

.container {
    max-width: 760px;
    margin: 65px auto;
}

.logo {
    text-align: center;
    font-size: clamp(30px, 7vw, 48px);
    font-weight: 800;
    letter-spacing: -2px;
    background: linear-gradient(90deg, #f05b9e, #9272ed);
    color: transparent;
    background-clip: text;
    -webkit-background-clip: text;
    margin-bottom: 8px;
}

.subtitle {
    text-align: center;
    color: #8d7b91;
    margin-bottom: 28px;
}

.card {
    background: rgba(255,255,255,.88);
    border: 1px solid white;
    border-radius: 25px;
    padding: 35px;
    box-shadow: 0 20px 60px rgba(100,50,100,.10);
}

h1, h2 {
    margin-bottom: 15px;
}

p {
    line-height: 1.7;
    margin-bottom: 16px;
}

input {
    width: 100%;
    padding: 15px;
    border: 1px solid #eadbea;
    border-radius: 13px;
    margin: 10px 0;
    font: inherit;
    outline: none;
}

input:focus {
    border-color: #b28ae9;
}

button, .button {
    display: block;
    width: 100%;
    padding: 15px;
    border: 0;
    border-radius: 13px;
    background: linear-gradient(100deg, #f36ba9, #a18af0);
    color: white;
    font: inherit;
    font-weight: 700;
    cursor: pointer;
    text-align: center;
    text-decoration: none;
    margin-top: 15px;
}

.error {
    color: #d32f65;
    margin: 10px 0;
    font-weight: 600;
}

.gallery {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
    margin: 22px 0;
}

.gallery-item {
    background: #fff5fa;
    border: 1px solid #f5dce8;
    border-radius: 18px;
    padding: 10px;
    text-align: center;
}

.gallery-item img {
    width: 100%;
    height: 170px;
    object-fit: cover;
    border-radius: 12px;
    display: block;
    margin-bottom: 8px;
}

.gallery-item span {
    font-weight: 600;
    font-size: 14px;
    color: #5c3a66;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 20px;
    font-size: 13px;
}

th, td {
    border-bottom: 1px solid #eee2ef;
    padding: 12px 8px;
    text-align: left;
    overflow-wrap: anywhere;
}

th {
    color: #9266b4;
}

@media(max-width:600px) {
    .container { margin: 25px auto; }
    .card { padding: 22px; }
    .gallery { grid-template-columns: 1fr; }
    .gallery-item img { height: 210px; }
    table { font-size: 11px; }
}
</style>
"""

HTML_INDEX = f"""
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Benedetta puzzona.exe</title>
    {CSS_BASE}
</head>
<body>
<div class="container">
    <div class="logo">Benedetta puzzona.exe</div>
    <div class="subtitle">Il sistema operativo di Benedetta 💗</div>

    <div class="card">
        <h1>Accesso speciale ✨</h1>
        <p>Un piccolo mondo creato apposta per te.</p>

        {{% if errore %}}
            <p class="error">{{{{ errore }}}}</p>
        {{% endif %}}

        <form method="POST">
            <input type="email" name="email" placeholder="Email" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Entra nella sorpresa 💗</button>
        </form>
    </div>
</div>
</body>
</html>
"""

HTML_SURPRISE = f"""
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>La sorpresa di Benedetta</title>
    {CSS_BASE}
</head>
<body>
<div class="container">
    <div class="logo">Benedetta 💗</div>
    <div class="card">
        <h1>Benvenuta nel tuo mondo! 🧸</h1>
        <p>Questo sito è stato creato apposta per te.</p>
        <p>🍣 Sushi, 🎧 Shiva e 🧸 peluche: il tuo universo personale.</p>

        <div class="gallery">
            <div class="gallery-item">
                <img src="{{{{ img_shiva }}}}" alt="Shiva Concerto">
                <span>🎧 Shiva</span>
            </div>
            <div class="gallery-item">
                <img src="{{{{ img_sushi }}}}" alt="Sushi">
                <span>🍣 Sushi</span>
            </div>
            <div class="gallery-item">
                <img src="{{{{ img_peluche }}}}" alt="Peluche">
                <span>🧸 Peluche</span>
            </div>
        </div>

        <p>Non dimenticare mai quanto può essere importante
           la tua gentilezza.</p>
        <h2>Sei unica nel tuo modo di essere. ♡</h2>
    </div>
</div>
</body>
</html>
"""

HTML_ADMIN_LOGIN = f"""
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Admin</title>
    {CSS_BASE}
</head>
<body>
<div class="container">
    <div class="logo">Area riservata</div>
    <div class="card">
        <h1>Pannello amministratore 🔐</h1>

        {{% if errore %}}
            <p class="error">{{{{ errore }}}}</p>
        {{% endif %}}

        <form method="POST">
            <input type="password" name="password" placeholder="Password amministratore" required>
            <button type="submit">Accedi</button>
        </form>
    </div>
</div>
</body>
</html>
"""

HTML_ADMIN = f"""
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Pannello amministratore</title>
    {CSS_BASE}
</head>
<body>
<div class="container">
    <div class="logo">Benedetta puzzona.exe</div>
    <div class="card">
        <h1>Pannello di controllo 🔐</h1>
        <p>Registrazioni ricevute: {{{{ utenti|length }}}}</p>

        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Email</th>
                    <th>Hash SHA-256</th>
                    <th>Data e ora</th>
                </tr>
            </thead>
            <tbody>
                {{% for u in utenti %}}
                <tr>
                    <td>{{{{ u[0] }}}}</td>
                    <td>{{{{ u[1] }}}}</td>
                    <td style="font-family: monospace; font-size: 11px;">{{{{ u[2] }}}}</td>
                    <td>{{{{ u[3] }}}}</td>
                </tr>
                {{% endfor %}}
            </tbody>
        </table>

        <a class="button" href="{{{{ url_for('logout') }}}}">Esci</a>
    </div>
</div>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def registrazione():
    errore = None

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            errore = "Inserisci sia l'email che la password."
        else:
            hash_sha256 = hashlib.sha256(password.encode("utf-8")).hexdigest()
            data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

            try:
                with sqlite3.connect(DB_NAME) as conn:
                    conn.execute(
                        "INSERT INTO utenti (email, password_hash, data_iscrizione) VALUES (?, ?, ?)",
                        (email, hash_sha256, data)
                    )
                return redirect(url_for("sorpresa"))
            except sqlite3.IntegrityError:
                errore = "Email già registrata."

    return render_template_string(HTML_INDEX, errore=errore)

@app.route("/sorpresa")
def sorpresa():
    files = os.listdir(".")
    img_shiva = next(("/foto/" + f for f in files if f.startswith("ab676")), "/foto/images.jpeg")
    img_sushi = next(("/foto/" + f for f in files if "sushi" in f.lower()), "/foto/images.jpeg")
    img_peluche = "/foto/images.jpeg"
    return render_template_string(HTML_SURPRISE, img_shiva=img_shiva, img_sushi=img_sushi, img_peluche=img_peluche)

@app.route("/login-admin", methods=["GET", "POST"])
def login_admin():
    errore = None

    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["is_admin"] = True
            return redirect(url_for("admin"))
        errore = "Password non corretta."

    return render_template_string(HTML_ADMIN_LOGIN, errore=errore)

@app.route("/admin")
@solo_admin
def admin():
    with sqlite3.connect(DB_NAME) as conn:
        utenti = conn.execute(
            "SELECT id, email, password_hash, data_iscrizione FROM utenti ORDER BY id DESC"
        ).fetchall()

    return render_template_string(HTML_ADMIN, utenti=utenti)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("registrazione"))

init_db()

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=porta, debug=True)
