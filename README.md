# AegisSwarmCommand

## Description pour Débutants

AegisSwarmCommand est un système intelligent conçu pour contrôler un groupe (un "essaim") de drones sous-marins de combat. Imaginez un banc de poissons ou une volée d'oiseaux qui se déplacent de manière coordonnée sans chef visible : ce système utilise des principes similaires, inspirés de la nature, pour permettre aux drones de collaborer sur des missions complexes comme la reconnaissance ou la patrouille, même dans l'environnement difficile des fonds marins où les communications sont limitées.

## Description Technique pour Experts

AegisSwarmCommand est un système de contrôle backend modulaire et conteneurisé pour la coordination d'essaims de drones sous-marins autonomes. Il est développé en Python 3.12 et conçu pour un déploiement robuste via Docker.

### Vision Architecturale

L'architecture est conçue pour la modularité, la performance et la maintenabilité, en s'articulant autour d'un moteur central (`core`) qui orchestre la logique de mission et l'état de l'essaim.

- **Configuration Centralisée (`config.toml`) :** Tous les paramètres opérationnels, des coefficients algorithmiques aux configurations réseau, sont gérés dans un unique fichier TOML. Cela permet une reconfiguration rapide du système sans modification du code source. Un module utilitaire dédié (`utils.config_loader`) assure le chargement et la validation de cette configuration au démarrage.

- **Moteur Principal (`src/aegisswarmcommand/core`) :**
  - `Drone`: Modélise l'état individuel d'un drone (position, vélocité, statut).
  - `Swarm`: Gère la collection de drones, agrège leurs états et applique les mises à jour de manière globale.
  - `MissionPlanner`: Interprète les objectifs de mission (ex: `patrol`, `search_destroy`) et les traduit en vecteurs de destination et en contraintes pour l'algorithme.

- **Intelligence d'Essaim (`src/aegisswarmcommand/algorithms`) :** Le cœur de la logique de coordination est encapsulé dans le module des algorithmes. L'implémentation principale est **HyBio-PSO (Hybrid Biological Particle Swarm Optimization)**, un algorithme hybride qui fusionne :
  - **PSO (Particle Swarm Optimization)** pour la convergence vers des objectifs globaux.
  - **Règles de Boids (Séparation, Alignement, Cohésion)** pour les comportements locaux anti-collision et de formation.
  - **Hiérarchie GWO (Grey Wolf Optimizer)** pour structurer l'essaim avec des leaders (Alpha, Beta), améliorant l'efficacité de la prise de décision.

- **Logging Structuré (`utils.logger`) :** Le système utilise `structlog` pour générer des logs au format JSON, facilitant l'analyse, le monitoring et l'intégration avec des plateformes d'observabilité modernes.

- **Simulation et Point d'Entrée (`main.py`) :** Le point d'entrée `main.py` orchestre le cycle de vie de l'application : il initialise les composants, charge la configuration, lance la boucle de simulation principale et met à jour l'état de l'essaim à chaque itération.
