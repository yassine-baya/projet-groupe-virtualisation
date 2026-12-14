# Challenge Triple A - Dashboard de Monitoring

## Description

**Challenge Triple A** est une application web légère de supervision système en temps réel développée en **Python (Flask)** avec une interface **HTML5 / CSS3 / JavaScript**. Déployée au sein d'une machine virtuelle **Ubuntu 26.10** sous **VMware Workstation**, elle permet de surveiller l'état matériel, réseau et logiciel d'un poste Linux directement depuis un navigateur web.

## Prérequis

* **Système d'exploitation :** Linux (testé sur Ubuntu 26.10 *Stonking Stingray* via VMware Workstation)
* **Langage :** Python 3.8 ou supérieur
* **Bibliothèques Python :** `Flask`, `psutil`
* **Outils système :** `pip` ou `pipx`, navigateur web moderne

## Installation

```bash
# Commandes pour installer les dépendances
sudo apt update
sudo apt install -y python3 python3-pip pipx
pip install flask psutil
```

## Utilisation

```bash
# Comment lancer le script
python3 FINAL.py

# Ouvrir l'interface dans le navigateur (générée dynamiquement par Flask, équivalent de index.html)
# Accès local : http://127.0.0.1:5000/
# Accès depuis l'hôte VMware : http://<IP_DE_LA_VM>:5000/
```

> **Note :** Bien que le template HTML soit intégré directement dans `FINAL.py` via `render_template_string` (route `/`), il joue le rôle de page d'accueil (`index.html`). Une route dédiée à l'analyse de dossiers est également accessible via `http://localhost:5000/fichiers?dossier=~/Documents`.

## Fonctionnalités

* **Informations générales & Système :** Affichage du nom de la machine (`socket`), du système d'exploitation (`platform`), du nombre d'utilisateurs connectés, de la date de démarrage et du temps d'activité (*uptime* via `/proc/uptime`).
* **Monitoring Processeur (CPU) :** Suivi du nombre de cœurs/threads, de la fréquence actuelle (MHz) et du pourcentage d'utilisation avec jauge HTML5 dynamique.
* **Monitoring Mémoire (RAM) :** Affichage de la mémoire totale, utilisée (en Go) et du taux d'occupation en temps réel.
* **Réseau :** Récupération automatique de l'adresse IP locale de la machine (`hostname -I`).
* **Surveillance des processus :**
  * Top 3 des processus les plus gourmands en **CPU** (`ps --sort=-pcpu`).
  * Top 3 des processus les plus gourmands en **RAM** (`ps --sort=-pmem`).
  * Liste des 5 derniers processus lancés (`ps --sort=-pid`).
* **Statistiques de fichiers (`os.walk`) :** Parcours récursif d'un répertoire pour compter et calculer la répartition en pourcentage des fichiers `.py`, `.txt`, `.jpg`/`.jpeg` et `.pdf`.
* **Interactivité & Actualisation :** Checklist de progression en JavaScript et rechargement automatique des métriques au retour sur l'onglet (`visibilitychange`).

## Captures d'écran

*(Emplacement prévu pour les captures d'écran de votre environnement VMware et du tableau de bord)*

* **Installation & VM Ubuntu 26.10 :** Configuration de la machine virtuelle sous VMware Workstation et installation de `pipx`.
* **Tableau de bord principal (`/`) :** Vue en grille 3 colonnes affichant les 9 cartes de métriques système.
* **Vue statistiques fichiers (`/fichiers`) :** Synthèse dédiée au comptage d'extensions d'un dossier cible.

## Difficultés rencontrées

* **Syntaxe des variables Jinja2 :** Correction des balises invalides `{{%name_machine}}` en `{{ name_machine }}` afin d'éviter les erreurs de rendu côté serveur.
* **Exposition réseau du serveur Flask :** Remplacement de l'appel inexistant `app.root()` et de l'IP tronquée `"0.0.0."` par `app.run(host="0.0.0.0", port=5000, debug=True)` pour rendre le dashboard accessible depuis la machine hôte.
* **Mesure instantanée du CPU à 0 % :** Ajout d'un intervalle d'échantillonnage `psutil.cpu_percent(interval=0.2)` pour obtenir une valeur réelle.
* **Mise en page CSS :** Correction du sélecteur de réinitialisation `- {` par le sélecteur universel `* {` pour assurer le bon affichage de la grille responsive.

## Améliorations possibles

* **Portabilité multiplateforme (100 % `psutil`) :** Remplacer les commandes Linux (`ps`, `hostname -I`) et la lecture directe de `/proc/uptime` par des fonctions natives `psutil` afin de rendre le script compatible Windows et macOS.
* **Actualisation asynchrone (API JSON) :** Créer une route `/api/metrics` et utiliser `fetch()` en JavaScript pour mettre à jour les barres de progression sans recharger toute la page.
* **Filtrage des fichiers cachés :** Ignorer automatiquement les répertoires système ou cachés (`.git`, `.cache`, etc.) lors de l'analyse récursive `os.walk()`.

## Auteur

* **Groupe :** Max • Farouk • Yassine.B
