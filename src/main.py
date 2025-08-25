import time
import numpy as np

from aegisswarmcommand.utils.config_loader import load_config
from aegisswarmcommand.utils.logger import setup_logging
from aegisswarmcommand.core.swarm import Swarm
from aegisswarmcommand.core.mission_planner import MissionPlanner

def main():
    """
    Point d'entrée principal de l'application de simulation d'essaim.
    """
    # 1. Chargement et initialisation
    config = load_config('config.toml')
    log = setup_logging(config['system']['log_level'])
    log.info("AegisSwarmCommand Initializing...", config=config)

    # Extraction des configurations spécifiques
    sim_config = config['simulation']
    swarm_config = config['swarm']
    mission_config = config['mission']
    
    bounds = np.array(sim_config['environment_bounds'])
    
    # 2. Création des objets principaux
    swarm = Swarm(swarm_config, config['swarm']['algorithms']['hybio_pso'], bounds)
    log.info(f"Swarm '{swarm.name}' created with {swarm.size} drones.")
    
    mission_planner = MissionPlanner(mission_config)
    log.info(f"Mission planner initialized for mission: '{mission_planner.mission_type}'")

    # 3. Préparation de la boucle de simulation
    duration = sim_config['duration_seconds']
    dt = 1 / sim_config['steps_per_second']
    num_steps = int(duration / dt)

    log.info("Starting simulation loop...", duration=f"{duration}s", steps=num_steps, dt=f"{dt}s")

    # 4. Exécution de la boucle de simulation principale
    for step in range(num_steps):
        current_time = step * dt
        
        # Le planificateur de mission détermine la cible actuelle en fonction de la mission active.
        # On lui passe 'dt' pour les missions qui impliquent un mouvement (ex: escort).
        target = mission_planner.get_current_target(swarm.get_center_of_mass(), dt)
        
        # L'essaim met à jour la position de tous ses drones en fonction de la cible.
        swarm.update(dt, target)
        
        # Log périodique pour suivre l'état de la simulation.
        if step % (sim_config['steps_per_second'] * 5) == 0: # Log toutes les 5 secondes
            log.info(
                "Simulation heartbeat",
                time=f"{current_time:.1f}s",
                mission_type=mission_planner.mission_type,
                swarm_center=np.round(swarm.get_center_of_mass(), 1).tolist(),
                current_target=np.round(target, 1).tolist()
            )
        
        # Pause pour simuler le passage du temps réel.
        time.sleep(dt)

    log.info("Simulation finished.")


if __name__ == "__main__":
    main()
