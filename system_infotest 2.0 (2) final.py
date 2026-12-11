import os
import platform
import psutil
import socket
import subprocess
from datetime import timedelta, datetime
from flask import Flask, render_template_string

# Initialisation de l'application Flask
app = Flask(__name__)


# --- TES FONCTIONS DE MONITORING ---

def cpu():
    threads = os.cpu_count()
    freq_cpu = psutil.cpu_freq()
    pourcent_use = psutil.cpu_percent()
    print(f'nombre de threads : {threads} \n frequence : {freq_cpu} \n % usage : {pourcent_use}')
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
    uptime = timedelta(seconds=secondes)
    demarrage = datetime.now() - uptime
    return demarrage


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
        /* STYLE GENERAL */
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

        /* EN-TETE */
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

        /* CONTENU PRINCIPAL */
        main {
            max-width: 1400px;
            margin: 30px auto;
            padding: 0 20px;
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 25px;
        }

        /* CARTES */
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

        /* TITRES */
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

        /* TEXTES */
        section p {
            color: #53617b;
            font-size: 14px;
            margin-bottom: 15px;
            line-height: 1.5;
        }

        /* BARRES DE PROGRESSION */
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

        /* CASES A COCHER */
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

        /* LISTE DES PROCESSUS */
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

        /* PIED DE PAGE */
        footer {
            background: #10172f;
            color: #b9c9e8;
            text-align: center;
            padding: 20px;
            margin-top: 35px;
            font-size: 13px;
        }

        /* TABLETTES */
        @media screen and (max-width: 900px) {
            main {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        /* TELEPHONES */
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

    <!-- EN-TÊTE -->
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

            <label>
                <input type="checkbox" class="tache" checked>
                Structure HTML
            </label>

            <label>
                <input type="checkbox" class="tache" checked>
                Sections HTML
            </label>

            <label>
                <input type="checkbox" class="tache" checked>
                Variables
            </label>

            <label>
                <input type="checkbox" class="tache" checked>
                Identifiants
            </label>

            <label>
                <input type="checkbox" class="tache" checked>
                Organisation
            </label>

            <label>
                <input type="checkbox" class="tache" checked>
                Vérification finale
            </label>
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
            <p>Fréquence : {{ freq_cpu }}</p>
            <p>Utilisation : {{ pourcent_use }} %</p>
        </section>


        <!-- MÉMOIRE RAM -->
        <section>
            <h2>Mémoire RAM</h2>

            <p>Total : {{ ram_total }} Go</p>
            <p>Utilisée : {{ ram_used }} Go</p>
            <p>Pourcentage : {{ pourcent_use }} %</p>

            <progress id="ram-progress" value="{{ pourcent_use }}" max="100"></progress>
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
            </div>
        </section>


        <!-- STATISTIQUES DES FICHIERS -->
        <section>
            <h2>Statistiques des fichiers</h2>

            <p>Total : {{ total }}</p>
            <p>.Python : {{ total_py }} ({{ pc_py }} %)</p>
            <p>.Txt : {{ total_txt }} ({{ pc_txt }} %)</p>
            <p>.Jpeg : {{ total_jpeg }} ({{ pc_jpeg }} %)</p>
            <p>.Pdf : {{ total_pdf }} ({{ pc_pdf }} %)</p>
        </section>

    </main>


    <!-- PIED DE PAGE -->
    <footer>
        <p>Généré par Python</p>
    </footer>


    <!-- JAVASCRIPT -->
    <script>
        // AFFICHER LA DATE ET L'HEURE
        function actualiserHeure() {
            const maintenant = new Date();
            document.getElementById("timestamp").textContent =
                maintenant.toLocaleString("fr-FR");
        }

        actualiserHeure();

        // CALCULER LA PROGRESSION HTML
        const taches = document.querySelectorAll(".tache");

        taches.forEach(function(tache) {
            tache.addEventListener("change", function() {
                const terminees =
                    document.querySelectorAll(".tache:checked").length;

                const progression = Math.round(terminees / 6 * 100);

                document.getElementById("barre").value = progression;
                document.getElementById("pourcentage").textContent =
                    progression + " %";
                document.getElementById("statut-progression").textContent =
                    terminees + " étape(s) terminée(s) sur 6";

                if (progression === 100) {
                    document.getElementById("statut-progression").textContent =
                        "Travail terminé !";
                }
            });
        });

        // ACTUALISER LA PAGE AU RETOUR SUR L'ONGLET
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


# --- ROUTES FLASK ---

@app.route("/")
def index():
    threads, freq_cpu, pourcent_use = cpu()
    ram_total, ram_usage, pourcent_ram_use = ram()
    name_machine, nb_users = user()
    top3_cpu, top3_ram = top3()

    return render_template_string(
        HTML_ACCUEIL,
        machine=name_machine,
        nb_users=nb_users,
        os_name=oss(),
        ip=adresse_ip(),
        boot_time=demarage(),
        uptime_sec=uptime(),
        threads=threads,
        freq=freq_cpu,
        cpu_pct=pourcent_use,
        ram_total=ram_total,
        ram_used=ram_usage,
        ram_pct=pourcent_ram_use,
        processes=last_process(),
        top3_cpu=top3_cpu,
        top3_ram=top3_ram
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