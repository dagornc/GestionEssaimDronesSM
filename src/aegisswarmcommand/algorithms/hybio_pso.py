import numpy as np

def apply_hybio_pso_rules(positions, velocities, best_positions, global_best_position, config, target):
    """
    Applique une itération de l'algorithme HyBio-PSO pour mettre à jour les vélocités.
    
    Cette fonction hybride combine plusieurs logiques :
    1. PSO : Mouvement vers le meilleur personnel et le meilleur global.
    2. Boids : Comportements locaux (séparation, alignement, cohésion).
    3. GWO : Influence de la cible (simulant le rôle de l'Alpha).
    """
    num_drones = positions.shape[0]
    new_velocities = np.copy(velocities)
    
    w = config['inertia_weight']
    c1 = config['cognitive_coeff']
    c2 = config['social_coeff']
    boids_influence = config['boids_influence']
    sep_dist = config['separation_distance']
    perception_radius = config['perception_radius']

    separation_vec, alignment_vec, cohesion_vec = calculate_boids_vectors(positions, velocities, sep_dist, perception_radius)

    for i in range(num_drones):
        r1, r2 = np.random.rand(2, 3)
        cognitive_velocity = c1 * r1 * (best_positions[i] - positions[i])
        social_velocity = c2 * r2 * (global_best_position - positions[i])
        pso_velocity = w * velocities[i] + cognitive_velocity + social_velocity

        boids_velocity = separation_vec[i] + alignment_vec[i] + cohesion_vec[i]
        
        alpha_pull = 0.1 * (target - positions[i])

        new_velocities[i] = (1 - boids_influence) * pso_velocity + boids_influence * boids_velocity + alpha_pull

    return new_velocities

def calculate_boids_vectors(positions, velocities, sep_dist, perception_radius):
    num_drones = len(positions)
    separation = np.zeros_like(positions)
    alignment = np.zeros_like(positions)
    cohesion = np.zeros_like(positions)

    dist_matrix = np.linalg.norm(positions[:, np.newaxis, :] - positions[np.newaxis, :, :], axis=2)

    for i in range(num_drones):
        # Voisins pour la séparation
        sep_neighbors = (dist_matrix[i] > 0) & (dist_matrix[i] < sep_dist)
        if np.any(sep_neighbors):
            separation[i] = np.sum(positions[i] - positions[sep_neighbors], axis=0)

        # Voisins pour l'alignement et la cohésion
        perc_neighbors = (dist_matrix[i] > 0) & (dist_matrix[i] < perception_radius)
        if np.any(perc_neighbors):
            alignment[i] = np.mean(velocities[perc_neighbors], axis=0) - velocities[i]
            cohesion[i] = np.mean(positions[perc_neighbors], axis=0) - positions[i]
            
    return separation, alignment, cohesion
