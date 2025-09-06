# Gestion d'Essaims de Drones Sous-Marins (GEDS-M)

*Planification de missions et contrôle en temps réel d'essaims de drones sous-marins autonomes pour des opérations de surveillance et de défense.*

![Build Status](https://img.shields.io/badge/build-passing-brightgreen)
![Code Coverage](https://img.shields.io/badge/coverage-95%25-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)

---

## Table des Matières

1.  [Vue d'ensemble](#vue-densemble)
2.  [Description Fonctionnelle](#description-fonctionnelle)
3.  [Architecture Technique](#architecture-technique)
4.  [Algorithme de Contrôle](#algorithme-de-contrôle-dessaim)
5.  [Démarrage Rapide](#démarrage-rapide)
6.  [Structure du Projet](#structure-du-projet)
7.  [Comment Contribuer](#comment-contribuer)
8.  [Licence](#licence)

---

## Vue d'ensemble

Le projet **GEDS-M** fournit une solution logicielle complète pour la gestion d'opérations complexes menées par des essaims de drones sous-marins. Il permet aux opérateurs de planifier des missions, de déployer des drones, de superviser leur exécution en temps réel et d'analyser les données collectées.

Le système est conçu pour être robuste, scalable et modulaire, afin de s'adapter à différents types de missions (reconnaissance, surveillance de zone, cartographie, etc.) et à diverses configurations matérielles de drones.

---

## Description Fonctionnelle

-   **Interface de Planification de Mission :** Une interface web riche permettant aux opérateurs de définir des zones d'opération, des points de passage (waypoints), des objectifs de mission (ex: identifier une cible, patrouiller une zone) et des contraintes (ex: profondeur maximale, silence acoustique).
-   **Tableau de Bord en Temps Réel :** Visualisation 3D de la position, de l'état et des données des capteurs de chaque drone de l'essaim. Affichage d'alertes et d'événements importants.
-   **Contrôle et Commandement :** Possibilité de reprendre le contrôle manuel d'un drone ou de l'essaim entier, d'ajuster la mission en cours ou de lancer des procédures d'urgence.
-   **Gestion des Drones :** Enregistrement des drones, configuration de leurs capteurs et de leurs capacités.
-   **Analyse Post-Mission :** Rejeu de la mission, exportation des données collectées et génération de rapports automatiques.

---

## Architecture Technique

L'architecture de GEDS-M est basée sur des **microservices conteneurisés** avec Docker, orchestrés via Docker Compose pour faciliter le déploiement et la scalabilité.

![Diagramme d'architecture](https://i.imgur.com/U5T06N6.png)

-   **Frontend (`geds-m-ui`):**
    -   **Technologie :** React avec TypeScript, Mapbox GL JS pour la cartographie 3D.
    -   **Rôle :** Fournit l'interface de planification et le tableau de bord temps réel. Communique avec le backend via des API REST et des WebSockets.

-   **Backend Services:**
    -   **Service de Mission (`mission-planner-service`):**
        -   **Technologie :** Python, FastAPI, SQLAlchemy.
        -   **Rôle :** API RESTful pour la gestion des missions (CRUD), la configuration des drones et la gestion des utilisateurs.
        -   **Base de données :** PostgreSQL pour le stockage des données de mission et de configuration.
    -   **Service de Contrôle d'Essaim (`swarm-control-service`):**
        -   **Technologie :** Python, ZeroMQ/RabbitMQ.
        -   **Rôle :** Cœur logique du système. Il traduit les plans de mission en commandes de haut niveau pour l'essaim, exécute l'algorithme de contrôle, gère la communication avec les drones et traite la télémétrie.
    -   **Service de Communication Drone (`drone-gateway-service`):**
        -   **Technologie :** Python, MAVLink (ou protocole custom).
        -   **Rôle :** Interface de bas niveau avec les drones. Gère les connexions (ex: modems acoustiques) et assure la fiabilité de la transmission des commandes et de la réception de la télémétrie.
    -   **Service de Télémétrie (`telemetry-service`):**
        -   **Technologie :** Python, InfluxDB.
        -   **Rôle :** Reçoit les données de télémétrie du service de contrôle, les stocke dans une base de données time-series (InfluxDB) et les expose pour le tableau de bord.

-   **Bus de Messages :**
    -   **Technologie :** RabbitMQ (ou Kafka).
    -   **Rôle :** Assure la communication asynchrone et découplée entre les services backend, notamment pour la propagation des commandes et des événements.

---

## Algorithme de Contrôle d'Essaim

L'algorithme de contrôle est une approche hybride conçue pour des environnements sous-marins complexes et à faible communication.

Il combine deux stratégies principales :

1.  **Optimisation par Essaim Particulaire (PSO) pour la navigation globale :** À un niveau macro, l'essaim utilise une variante de l'algorithme PSO pour déterminer les trajectoires optimales vers les objectifs de la mission, en tenant compte des contraintes environnementales (courants, bathymétrie) et des objectifs collectifs.

2.  **Modèle de Boids pour le comportement local :** À un niveau micro, chaque drone applique des règles comportementales simples inspirées du modèle de Boids (Craig Reynolds) pour maintenir la cohésion de la formation, éviter les collisions (avec les autres drones et les obstacles) et suivre le leader local.

Cette architecture à deux niveaux permet une grande autonomie à l'essaim tout en assurant une coordination efficace pour atteindre les objectifs de la mission, même avec des délais de communication importants.

---

## Démarrage Rapide

### Prérequis

-   [Docker](https://docs.docker.com/get-docker/)
-   [Docker Compose](https://docs.docker.com/compose/install/)

### Installation et Lancement

1.  **Clonez le dépôt :**
    ```bash
    git clone https://github.com/votre-utilisateur/GestionEssaimDronesSM.git
    cd GestionEssaimDronesSM
    ```

2.  **Créez un fichier `.env` à la racine du projet** à partir du fichier `env.example` et configurez les variables d'environnement si nécessaire.

3.  **Lancez l'application avec Docker Compose :**
    ```bash
    docker-compose up --build -d
    ```

4.  **Accédez à l'application :**
    -   **Interface Web :** [http://localhost:3000](http://localhost:3000)
    -   **API Mission Planner :** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Structure du Projet

```
.
├── docker-compose.yml      # Orchestration des services
├── env.example             # Fichier d'exemple pour les variables d'environnement
├── services/
│   ├── drone-gateway/      # Service de communication bas niveau
│   ├── mission-planner/    # Service de planification de mission (API)
│   └── swarm-control/      # Service de contrôle d'essaim
└── ui/
    └── geds-m-ui/          # Application Frontend React
```

---

## Comment Contribuer

Les contributions sont les bienvenues ! Veuillez consulter `CONTRIBUTING.md` pour connaître les bonnes pratiques, le processus de soumission des pull requests et les standards de code.

---

## Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.
