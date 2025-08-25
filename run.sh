#!/bin/bash

# Script robuste pour construire et lancer l'application AegisSwarmCommand via Docker.

# Variables
IMAGE_NAME="aegisswarmcommand"
CONTAINER_NAME="aegisswarmcommand_container"

# Met fin au script immédiatement si une commande échoue.
set -e

# Étape 1: Message de démarrage
echo "--- Lancement du processus de déploiement pour $IMAGE_NAME ---"

# Étape 2: Arrêter et supprimer tout conteneur actif du même nom
# Le '|| true' évite que le script ne s'arrête si le conteneur n'existe pas.
echo "--> Arrêt et suppression du conteneur existant ($CONTAINER_NAME)..."
docker stop $CONTAINER_NAME > /dev/null 2>&1 || true
docker rm $CONTAINER_NAME > /dev/null 2>&1 || true

# Étape 3: Supprimer l'ancienne image Docker
# Le '|| true' évite que le script ne s'arrête si l'image n'existe pas.
echo "--> Suppression de l'image Docker existante ($IMAGE_NAME)..."
docker rmi $IMAGE_NAME > /dev/null 2>&1 || true

# Étape 4: Construire la nouvelle image
echo "--> Construction de la nouvelle image Docker ($IMAGE_NAME)..."
docker build -t $IMAGE_NAME .

# Étape 5: Lancer le conteneur
echo "--> Lancement du nouveau conteneur ($CONTAINER_NAME)..."
# Nous utilisons '-d' pour le lancer en arrière-plan.
docker run -d --name $CONTAINER_NAME $IMAGE_NAME

echo "--- Déploiement terminé avec succès ! ---"
echo "Pour voir les logs, exécutez : docker logs -f $CONTAINER_NAME"
