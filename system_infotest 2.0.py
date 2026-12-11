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
    threads=os.cpu_count()
    freq_cpu=psutil.cpu_freq()
    pourcent_use=psutil.cpu_percent()
    print(f'nombre de threads : {threads} \n frequence : {freq_cpu} \n % usage : {pourcent_use}')
    return threads,freq_cpu,pourcent_use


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


def  demarage():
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