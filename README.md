# 🌊 GestionEssaimDronesSM – Essaims de drones sous-marins de combat

> Plateforme de **planification de missions et contrôle d’essaims de drones sous-marins** (UUV) orientée vers le contexte de la défense et des opérations navales complexes.

## 🎯 Objectif

Le projet **GestionEssaimDronesSM** est un simulateur et orchestrateur conçu pour gérer des essaims de drones sous-marins autonomes. Il permet de modéliser des comportements collectifs dans un environnement sous-marin contraint, où la discrétion et la résilience des communications sont primordiales.

### Missions types :
- **Patrouille & Surveillance** : Couverture optimisée d'une zone maritime.
- **Escorte & Protection** : Accompagnement de bâtiments de surface ou sous-marins.
- **Reconnaissance discrète** : Investigation de zones hostiles avec signature sonar réduite.

---

## ⚓ Spécificités du domaine sous-marin

Contrairement aux essaims aériens, ce système intègre les contraintes critiques du milieu marin :
- **Communications dégradées** : Modélisation de la latence, du débit réduit et des pertes de signal.
- **Contraintes Physiques** : Gestion de la profondeur, des courants et de l'évitement du relief.
- **Discrétion Acoustique** : Algorithmes de déplacement minimisant la signature sonar de l'essaim.

---

## 🏗️ Architecture du système

```mermaid
flowchart TD
    M[🎯 Objectifs Mission] --> P[📋 Planificateur Central]
    P --> E[🌊 Essaim d'UUV]
    E --> D1[Drone 1]
    E --> D2[Drone 2]
    E --> Dn[Drone n]
    
    D1 <--> D2
    D2 <--> Dn
    D1 -.->|Comm limitée| P
```

---

## ⚙️ Stack technique

- **Langage** : Python 3.9+
- **Bibliothèques clés** : 
  - `numpy`, `scipy` (Calculs physiques et trajectoires)
  - `matplotlib` (Visualisation des simulations)
  - `networkx` (Topologie de l'essaim et graphes de mission)
- **Qualité** : `pytest` (Tests de comportement et validation des trajectoires)

---

## 📦 Installation

```bash
# Cloner le dépôt
git clone https://github.com/dagornc/GestionEssaimDronesSM.git
cd GestionEssaimDronesSM

# Installer les dépendances
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## ▶️ Utilisation rapide

```python
from gestion_essaim_drones_sm.core import Swarm, Mission

# Configuration d'une mission de patrouille
mission = Mission(type=\"patrol\", area=[(0,0), (1000,0), (1000,1000), (0,1000)])

# Initialisation de l'essaim (8 drones)
swarm = Swarm(size=8, max_depth=300)

# Exécution
swarm.execute_mission(mission)
```

---

## 🗺️ Roadmap

- [ ] Visualisation interactive 3D des trajectoires (via Plotly/PyVista).
- [ ] Modèle de consommation d'énergie et gestion du retour à la base (RTL).
- [ ] Intégration de comportements inspirés de la *Swarm Intelligence* (Boids, etc.).
- [ ] Scénarios de réaction dynamique face à des menaces extérieures.

---

## 📄 Licence

Ce projet est sous licence **MIT**.
