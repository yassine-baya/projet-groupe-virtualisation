import os
import platform
import psutil
import socket
import subprocess
from datetime import timedelta, datetime
from flask import Flask, render_template_string, request

# Initialisation de l'application Flask
app = Flask(__name__)


# --- TES FONCTIONS DE MONITORING ---

def cpu():
    threads = os.cpu_count()
    freq_info = psutil.cpu_freq()
    freq_cpu = round(freq_info.current, 2) if freq_info else "N/A"
    pourcent_use = psutil.cpu_percent(interval=0.5)
    return threads, freq_cpu, pourcent_use


def ram():
    Ram = psutil.virtual_memory()
    ram_usage = round(Ram.used / (1024**3), 2)
    ram_Total = round(Ram.total / (1024**3), 2)
    pourcent_ram_use = round((ram_usage / ram_Total) * 100, 2)
    return ram_Total, ram_usage, pourcent_ram_use


def user():
    name_machine = socket.gethostname()
    numb_users = len(psutil.users())
    return name_machine, numb_users


def oss():
    os_name = platform.system()
    return os_name


def last_process():
    txt = subprocess.run(['ps aux | tail -n 5'], shell=True, capture_output=True, text=True)
    return txt.stdout


def adresse_ip():
    try:
        ip = subprocess.check_output(["hostname", "-I"], text=True).split()[0]
    except Exception:
        ip = socket.gethostbyname(socket.gethostname())
    return ip


def demarage():
    with open("/proc/uptime") as f:
        secondes = int(float(f.read().split()[0]))
    uptime_delta = timedelta(seconds=secondes)
    demarrage = datetime.now() - uptime_delta
    return demarrage.strftime("%Y-%m-%d %H:%M:%S")


def uptime():
    with open("/proc/uptime") as f:
        secondes = int(float(f.read().split()[0]))
    return secondes


def get_cpu_usage():
    return subprocess.check_output(["ps", "-eo", "pid,pcpu,comm", "--sort=-pcpu"], text=True)


def get_ram_usage():
    return subprocess.check_output(["ps", "-eo", "pid,pmem,comm", "--sort=-pmem"], text=True)


def analyse_compte_fichier(dossier):
    dossier = os.path.expanduser(dossier)

    total = 0
    total_py = 0
    total_pdf = 0
    total_jpeg = 0
    total_txt = 0

    for root, dirs, files in os.walk(dossier):
        for e in files:
            total += 1
            name = e.lower()
            if name.endswith(".txt"):
                total_txt += 1
            elif name.endswith(".jpeg") or name.endswith(".jpg"):
                total_jpeg += 1
            elif name.endswith(".py"):
                total_py += 1
            elif name.endswith(".pdf"):
                total_pdf += 1

    if total > 0:
        pc_txt = round((total_txt / total) * 100, 2)
        pc_py = round((total_py / total) * 100, 2)
        pc_jpeg = round((total_jpeg / total) * 100, 2)
        pc_pdf = round((total_pdf / total) * 100, 2)
    else:
        pc_txt = pc_py = pc_jpeg = pc_pdf = 0.0

    return total, total_py, total_jpeg, total_txt, total_pdf, pc_py, pc_jpeg, pc_txt, pc_pdf


# --- GABARITS HTML ---

HTML_ACCUEIL = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Monitoring Système - {{ machine }}</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; color: #333; margin: 40px; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 20px; }
        h1 { color: #2c3e50; }
        h2 { color: #2980b9; margin-top: 0; }
        pre { background: #272822; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto; }
        a.btn { display: inline-block; background: #2980b9; color: white; padding: 10px 15px; text-decoration: none; border-radius: 5px; margin-bottom: 20px; }
    </style>
</head>
<body>
    <h1>Tableau de bord : {{ machine }} ({{ os_name }})</h1>
    <a class="btn" href="/fichiers">Aller à l'analyse des fichiers</a>

    <div class="card">
        <h2>Réseau & Système</h2>
        <p><strong>Adresse IP :</strong> {{ ip }}</p>
        <p><strong>Utilisateurs connectés :</strong> {{ nb_users }}</p>
        <p><strong>Démarrage :</strong> {{ boot_time }} (Uptime : {{ uptime_sec }} secondes)</p>
    </div>

    <div class="card">
        <h2>Processeur (CPU)</h2>
        <p><strong>Threads :</strong> {{ threads }} | <strong>Fréquence :</strong> {{ freq }} MHz | <strong>Utilisation :</strong> {{ cpu_pct }} %</p>
    </div>

    <div class="card">
        <h2>Mémoire (RAM)</h2>
        <p><strong>Utilisée :</strong> {{ ram_used }} Go / {{ ram_total }} Go ({{ ram_pct }} %)</p>
    </div>

    <div class="card">
        <h2>5 derniers processus</h2>
        <pre>{{ processes }}</pre>
    </div>
</body>
</html>
"""

HTML_FICHIERS = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Analyse des fichiers</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; color: #333; margin: 40px; }
        .card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); margin-bottom: 20px; }
        h1 { color: #2c3e50; }
        table { width: 100%; border-collapse: collapse; margin-top: 15px; }
        th, td { padding: 10px; border-bottom: 1px solid #ddd; text-align: left; }
        th { background: #2980b9; color: white; }
        a.btn { display: inline-block; background: #7f8c8d; color: white; padding: 10px 15px; text-decoration: none; border-radius: 5px; margin-bottom: 20px; }
        input[type="text"] { padding: 8px; width: 300px; border: 1px solid #ccc; border-radius: 4px; }
        button { padding: 8px 15px; background: #2980b9; color: white; border: none; border-radius: 4px; cursor: pointer; }
    </style>
</head>
<body>
    <h1>Analyse des fichiers</h1>
    <a class="btn" href="/">Retour au tableau de bord</a>

    <div class="card">
        <form method="get" action="/fichiers">
            <label><strong>Dossier à analyser :</strong></label>
            <input type="text" name="dossier" value="{{ dossier }}">
            <button type="submit">Analyser</button>
        </form>
        <p><strong>Total de fichiers trouvés :</strong> {{ total }}</p>

        <table>
            <tr>
                <th>Type de fichier</th>
                <th>Nombre</th>
                <th>Pourcentage</th>
            </tr>
            <tr>
                <td>Python (.py)</td>
                <td>{{ total_py }}</td>
                <td>{{ pc_py }} %</td>
            </tr>
            <tr>
                <td>Images (.jpeg / .jpg)</td>
                <td>{{ total_jpeg }}</td>
                <td>{{ pc_jpeg }} %</td>
            </tr>
            <tr>
                <td>Texte (.txt)</td>
                <td>{{ total_txt }}</td>
                <td>{{ pc_txt }} %</td>
            </tr>
            <tr>
                <td>PDF (.pdf)</td>
                <td>{{ total_pdf }}</td>
                <td>{{ pc_pdf }} %</td>
            </tr>
        </table>
    </div>
</body>
</html>
"""


# --- ROUTES FLASK ---

@app.route("/")
def index():
    threads, freq, cpu_pct = cpu()
    ram_total, ram_used, ram_pct = ram()
    machine, nb_users = user()

    return render_template_string(
        HTML_ACCUEIL,
        machine=machine,
        nb_users=nb_users,
        os_name=oss(),
        ip=adresse_ip(),
        boot_time=demarage(),
        uptime_sec=uptime(),
        threads=threads,
        freq=freq,
        cpu_pct=cpu_pct,
        ram_total=ram_total,
        ram_used=ram_used,
        ram_pct=ram_pct,
        processes=last_process()
    )


@app.route("/fichiers")
def fichiers():
    dossier = request.args.get("dossier", "~")
    total, total_py, total_jpeg, total_txt, total_pdf, pc_py, pc_jpeg, pc_txt, pc_pdf = analyse_compte_fichier(dossier)

    return render_template_string(
        HTML_FICHIERS,
        dossier=dossier,
        total=total,
        total_py=total_py,
        total_jpeg=total_jpeg,
        total_txt=total_txt,
        total_pdf=total_pdf,
        pc_py=pc_py,
        pc_jpeg=pc_jpeg,
        pc_txt=pc_txt,
        pc_pdf=pc_pdf
    )


# --- LANCEMENT DU SERVEUR ---

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)