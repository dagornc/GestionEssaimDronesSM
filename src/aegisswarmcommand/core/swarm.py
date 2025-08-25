import numpy as np
from .drone import Drone
from ..algorithms.hybio_pso import apply_hybio_pso_rules

class Swarm:
    """Gère l'ensemble de l'essaim de drones."""
    def __init__(self, swarm_config, algo_config, bounds):
        self.name = swarm_config['name']
        self.size = algo_config['population_size']
        self.algo_config = algo_config
        self.bounds = bounds
        
        self.drones = self._create_drones()
        
        self.global_best_position = self.get_center_of_mass()
        self.global_best_fitness = float('inf')

    def _create_drones(self):
        return [
            Drone(
                i, 
                np.random.rand(3) * self.bounds, 
                (np.random.rand(3) - 0.5) * 5, 
                self.bounds
            ) for i in range(self.size)
        ]

    def get_center_of_mass(self):
        if not self.drones:
            return np.zeros(3)
        return np.mean([d.position for d in self.drones], axis=0)

    def update(self, dt, target):
        for drone in self.drones:
            drone.update_fitness(target)
            if drone.personal_best_fitness < self.global_best_fitness:
                self.global_best_fitness = drone.personal_best_fitness
                self.global_best_position = np.copy(drone.personal_best_position)
        
        positions = np.array([d.position for d in self.drones])
        velocities = np.array([d.velocity for d in self.drones])
        best_positions = np.array([d.personal_best_position for d in self.drones])
        
        new_velocities = apply_hybio_pso_rules(
            positions, velocities, best_positions, self.global_best_position, self.algo_config, target
        )

        for i, drone in enumerate(self.drones):
            drone.velocity = new_velocities[i]
            drone.update(dt)
