import tomli
import os

def load_config(path: str = 'config.toml') -> dict:
    """
    Charge et parse le fichier de configuration TOML.
    Vérifie si le fichier existe avant de tenter de l'ouvrir.
    """
    if not os.path.exists(path):
        print(f"Erreur: Le fichier de configuration '{path}' est introuvable.")
        # Dans un vrai conteneur, le programme devrait s'arrêter ici.
        # Pour la simulation, on pourrait retourner un dict vide ou une config par défaut.
        raise FileNotFoundError(f"Configuration file not found at {path}")
    
    try:
        with open(path, "rb") as f:
            return tomli.load(f)
    except tomli.TOMLDecodeError as e:
        print(f"Erreur: Le fichier de configuration '{path}' est mal formé. {e}")
        raise
