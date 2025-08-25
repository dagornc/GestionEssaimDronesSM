import numpy as np

class Drone:
    """Représente un unique drone au sein de l'essaim."""
    def __init__(self, drone_id, initial_position, initial_velocity, bounds):
        self.id = drone_id
        self.position = np.array(initial_position, dtype=float)
        self.velocity = np.array(initial_velocity, dtype=float)
        self.bounds = np.array(bounds, dtype=float)
        self.max_speed = 10.0  # m/s

        self.personal_best_position = np.copy(self.position)
        self.personal_best_fitness = float('inf')

    def update(self, dt):
        """Met à jour la position du drone en fonction de sa vélocité."""
        speed = np.linalg.norm(self.velocity)
        if speed > self.max_speed:
            self.velocity = (self.velocity / speed) * self.max_speed
        
        self.position += self.velocity * dt
        
        for i in range(3):
            if not (0 <= self.position[i] <= self.bounds[i]):
                self.velocity[i] *= -0.9 # Rebond avec perte d'énergie
                self.position[i] = np.clip(self.position[i], 0, self.bounds[i])

    def update_fitness(self, target):
        """Met à jour la fitness (performance) du drone et sa meilleure position."""
        current_fitness = np.linalg.norm(self.position - target)
        if current_fitness < self.personal_best_fitness:
            self.personal_best_fitness = current_fitness
            self.personal_best_position = np.copy(self.position)
