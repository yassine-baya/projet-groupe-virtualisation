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
    freq_obj = psutil.cpu_freq()
    freq_cpu = round(freq_obj.current, 2) if freq_obj else "N/A"
    pourcent_use = psutil.cpu_percent(interval=0.2) # ici on donne a l'attribut interval = .2 sinon caa ffiche en instant et des fois ca montre 0 
    return threads, freq_cpu, pourcent_use


def ram():
    mem = psutil.virtual_memory()
    ram_usage = round(mem.used / (1024**3), 2)
    ram_total = round(mem.total / (1024**3), 2)
    pourcent_ram_use = round(mem.percent, 2)
    return ram_total, ram_usage, pourcent_ram_use


def user():
    name_machine = socket.gethostname()
    numb_users = len(psutil.users())+1 
    return name_machine, numb_users


def oss():
    return platform.system()


def last_process():
    txt = subprocess.run(["ps", "-eo", "pid,user,comm", "--sort=-pid"], capture_output=True, text=True)
    lignes = txt.stdout.splitlines()[:6]#sto
    return "\n".join(lignes)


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
    debut = datetime.now() - uptime_delta
    return debut


def uptime():
    with open("/proc/uptime") as f:
        secondes = int(float(f.read().split()[0]))
    return str(timedelta(seconds=secondes))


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


def top3():
    t = get_cpu_usage().splitlines()[1:4]
    r = get_ram_usage().splitlines()[1:4]
    top3_cpu = "\n".join(t)
    top3_ram = "\n".join(r)
    return top3_cpu, top3_ram


# --- GABARITS HTML ---

HTML_ACCUEIL = '''
<!DOCTYPE html>
<html lang="fr">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Challenge Triple A</title>

    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #10172f, #202b52);
            color: #26334d;
            min-height: 100vh;
        }

        header {
            background: linear-gradient(120deg, #5426c9, #176bdb, #00b8c8);
            color: white;
            text-align: center;
            padding: 30px 20px;
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.25);
        }

        header h1 {
            font-size: 32px;
            margin-bottom: 10px;
            letter-spacing: 1px;
        }

        header p {
            color: #e4faff;
            font-size: 14px;
        }

        main {
            max-width: 1400px;
            margin: 30px auto;
            padding: 0 20px;
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 25px;
        }

        section {
            background: #ffffff;
            padding: 25px;
            border-radius: 16px;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2);
            border-top: 5px solid #00c6d7;
            transition: transform 0.3s, box-shadow 0.3s;
        }

        section:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 30px rgba(0, 198, 215, 0.2);
        }

        section h2 {
            color: #5426c9;
            font-size: 21px;
            margin-bottom: 18px;
            padding-bottom: 12px;
            border-bottom: 3px solid #00c6d7;
        }

        section h3 {
            color: #176bdb;
            font-size: 25px;
            margin-bottom: 15px;
        }

        section p {
            color: #53617b;
            font-size: 14px;
            margin-bottom: 15px;
            line-height: 1.5;
        }

        progress {
            width: 100%;
            height: 13px;
            border: none;
            border-radius: 20px;
            overflow: hidden;
            margin: 10px 0 15px;
            accent-color: #00c6d7;
        }

        progress::-webkit-progress-bar {
            background: #e4e9f5;
            border-radius: 20px;
        }

        progress::-webkit-progress-value {
            background: linear-gradient(90deg, #5426c9, #00c6d7);
            border-radius: 20px;
        }

        progress::-moz-progress-bar {
            background: linear-gradient(90deg, #5426c9, #00c6d7);
            border-radius: 20px;
        }

        .progress-card label {
            display: block;
            margin: 13px 0;
            color: #34415d;
            cursor: pointer;
            font-size: 14px;
        }

        .progress-card input[type="checkbox"] {
            accent-color: #5426c9;
            margin-right: 8px;
            cursor: pointer;
        }

        #process-list {
            color: #53617b;
            font-size: 14px;
            line-height: 1.8;
        }

        #process-list pre {
            font-family: Consolas, monospace;
            font-size: 12px;
            background: #f4f7fc;
            padding: 8px 10px;
            border-radius: 8px;
            margin: 6px 0 12px;
            white-space: pre-wrap;
        }

        footer {
            background: #10172f;
            color: #b9c9e8;
            text-align: center;
            padding: 20px;
            margin-top: 35px;
            font-size: 13px;
        }

        @media screen and (max-width: 900px) {
            main {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media screen and (max-width: 600px) {
            main {
                grid-template-columns: 1fr;
                margin: 20px auto;
                padding: 0 12px;
                gap: 18px;
            }

            header h1 {
                font-size: 25px;
            }

            section {
                padding: 20px;
            }
        }
    </style>
</head>

<body>

    <header>
        <h1>Challenge Triple A</h1>
        <p>Dernière actualisation : <span id="timestamp"></span></p>
    </header>

    <main>

        <!-- PROGRESSION HTML -->
        <section class="progress-card">
            <h2>Progression de ma réalisation HTML</h2>

            <h3 id="pourcentage">100 %</h3>

            <progress id="barre" value="100" max="100"></progress>

            <p id="statut-progression">6 étapes terminées sur 6</p>

            <label><input type="checkbox" class="tache" checked> Structure HTML</label>
            <label><input type="checkbox" class="tache" checked> Sections HTML</label>
            <label><input type="checkbox" class="tache" checked> Variables</label>
            <label><input type="checkbox" class="tache" checked> Identifiants</label>
            <label><input type="checkbox" class="tache" checked> Organisation</label>
            <label><input type="checkbox" class="tache" checked> Vérification finale</label>
        </section>

        <!-- INFORMATIONS GÉNÉRALES -->
        <section>
            <h2>Informations générales</h2>
            <p>Nom : {{ name_machine }}</p>
            <p>Nombre d'utilisateurs : {{ numb_users }}</p>
            <p>Démarrage : {{ demarrage }}</p>
        </section>

        <!-- ÉTAT DU SYSTÈME -->
        <section>
            <h2>État du système</h2>
            <p style="color: #00a878; font-weight: bold; font-size: 18px;">● ON</p>
        </section>

        <!-- DÉTAILS DU SYSTÈME -->
        <section>
            <h2>Détails du système</h2>
            <p>Nom de l'ordinateur : {{ name_machine }}</p>
            <p>Système d'exploitation : {{ os_name }}</p>
            <p>Temps de fonctionnement : {{ secondes }}</p>
            <p>Utilisateurs : {{ numb_users }}</p>
        </section>

        <!-- PROCESSEUR -->
        <section>
            <h2>Processeur (CPU)</h2>
            <p>Nombre de cœurs : {{ threads }}</p>
            <p>Fréquence : {{ freq_cpu }} MHz</p>
            <p>Utilisation : {{ pourcent_use }} %</p>
            <progress value="{{ pourcent_use }}" max="100"></progress>
        </section>

        <!-- MÉMOIRE RAM -->
        <section>
            <h2>Mémoire RAM</h2>
            <p>Total : {{ ram_total }} Go</p>
            <p>Utilisée : {{ ram_used }} Go</p>
            <p>Pourcentage : {{ pourcent_ram_use }} %</p>
            <progress id="ram-progress" value="{{ pourcent_ram_use }}" max="100"></progress>
        </section>

        <!-- RÉSEAU -->
        <section>
            <h2>Réseau</h2>
            <p>Adresse IP : {{ ip }}</p>
        </section>

        <!-- PROCESSUS -->
        <section>
            <h2>Top 3 des processus</h2>
            <div id="process-list">
                <strong>Top 3 CPU :</strong>
                <pre>{{ top3_cpu }}</pre>
                <strong>Top 3 RAM :</strong>
                <pre>{{ top3_ram }}</pre>
                <strong>Derniers processus :</strong>
                <pre>{{ processes }}</pre>
            </div>
        </section>

        <!-- STATISTIQUES DES FICHIERS -->
        <section>
            <h2>Statistiques des fichiers ({{ dossier }})</h2>
            <p>Total : {{ total }}</p>
            <p>.Python : {{ total_py }} ({{ pc_py }} %)</p>
            <p>.Txt : {{ total_txt }} ({{ pc_txt }} %)</p>
            <p>.Jpeg : {{ total_jpeg }} ({{ pc_jpeg }} %)</p>
            <p>.Pdf : {{ total_pdf }} ({{ pc_pdf }} %)</p>
        </section>

    </main>

    <footer>
        <p>Généré par Python</p>
    </footer>

    <script>
        function actualiserHeure() {
            const maintenant = new Date();
            document.getElementById("timestamp").textContent =
                maintenant.toLocaleString("fr-FR");
        }
        actualiserHeure();

        const taches = document.querySelectorAll(".tache");
        taches.forEach(function(tache) {
            tache.addEventListener("change", function() {
                const terminees = document.querySelectorAll(".tache:checked").length;
                const progression = Math.round(terminees / 6 * 100);

                document.getElementById("barre").value = progression;
                document.getElementById("pourcentage").textContent = progression + " %";
                document.getElementById("statut-progression").textContent =
                    progression === 100 ? "Travail terminé !" : terminees + " étape(s) terminée(s) sur 6";
            });
        });

        let dejaVisible = true;
        document.addEventListener("visibilitychange", function() {
            if (document.visibilityState === "hidden") {
                dejaVisible = false;
            }
            if (document.visibilityState === "visible" && !dejaVisible) {
                dejaVisible = true;
                location.reload();
            }
        });
    </script>

</body>
</html>
'''

HTML_FICHIERS = '''
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <title>Fichiers - {{ dossier }}</title>
</head>
<body>
    <h1>Statistiques du dossier : {{ dossier }}</h1>
    <p>Total : {{ total }}</p>
    <p>.py : {{ total_py }} ({{ pc_py }} %)</p>
    <p>.txt : {{ total_txt }} ({{ pc_txt }} %)</p>
    <p>.jpeg/.jpg : {{ total_jpeg }} ({{ pc_jpeg }} %)</p>
    <p>.pdf : {{ total_pdf }} ({{ pc_pdf }} %)</p>
    <a href="/">Retour à l'accueil</a>
</body>
</html>
'''


# --- ROUTES FLASK ---

@app.route("/")
def index():
    dossier = request.args.get("dossier", "~")
    threads, freq_cpu, pourcent_use = cpu()
    ram_total, ram_usage, pourcent_ram_use = ram()
    name_machine, numb_users = user()
    top3_cpu, top3_ram = top3()
    total, total_py, total_jpeg, total_txt, total_pdf, pc_py, pc_jpeg, pc_txt, pc_pdf = analyse_compte_fichier(dossier)

    return render_template_string(
        HTML_ACCUEIL,
        name_machine=name_machine,
        numb_users=numb_users,
        os_name=oss(),
        ip=adresse_ip(),
        demarrage=demarage(),
        secondes=uptime(),
        threads=threads,
        freq_cpu=freq_cpu,
        pourcent_use=pourcent_use,
        ram_total=ram_total,
        ram_used=ram_usage,
        pourcent_ram_use=pourcent_ram_use,
        processes=last_process(),
        top3_cpu=top3_cpu,
        top3_ram=top3_ram,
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
