# === STAGE 1: Builder ===
# Objectif : Installer les dépendances dans un environnement de construction propre.
# Utilise une image Python complète pour s'assurer que les outils de construction sont disponibles.
FROM python:3.12-slim as builder

# Définit le répertoire de travail dans le conteneur.
WORKDIR /app

# Met à jour les paquets et installe les dépendances système si nécessaire.
# Ceci est une bonne pratique pour éviter les problèmes avec les paquets obsolètes.
RUN apt-get update && apt-get install -y --no-install-recommends gcc

# Copie le fichier des dépendances dans le conteneur.
COPY requirements.txt .

# Installe les dépendances Python.
RUN pip install --no-cache-dir -r requirements.txt

# === STAGE 2: Final Image ===
# Objectif : Créer une image de production légère et sécurisée.
# Utilise une image slim pour minimiser la surface d'attaque et la taille de l'image.
FROM python:3.12-slim

# Crée un utilisateur non-root pour exécuter l'application.
# C'est une mesure de sécurité cruciale pour éviter l'exécution de processus en tant que root.
RUN useradd --create-home --shell /bin/bash appuser
WORKDIR /home/appuser/app

# Copie les dépendances installées depuis le stage 'builder'.
# C'est le cœur de l'optimisation multi-stage.
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copie le code source et le fichier de configuration dans le conteneur.
COPY --chown=appuser:appuser src/ config.toml .

# Change l'utilisateur pour l'utilisateur non-root.
# Toutes les commandes suivantes s'exécuteront avec cet utilisateur.
USER appuser

# Définit la commande par défaut à exécuter lorsque le conteneur démarre.
# L'option -u désactive le buffering de la sortie de Python, essentiel pour voir les logs en temps réel.
CMD ["python", "-u", "main.py"]
