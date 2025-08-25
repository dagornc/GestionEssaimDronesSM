import numpy as np
import structlog

# Initialize a logger for this module.
log = structlog.get_logger()

class MissionPlanner:
    """
    Manages the mission logic, such as patrol waypoints, moving an escorted target, 
    exploring a zone, or searching for and destroying a target.
    """
    def __init__(self, mission_config):
        self.mission_type = mission_config.get('default_mission_type', 'patrol')
        self.waypoint_threshold = 20.0  # Generic distance threshold for reaching a target.

        # --- Initialize for 'patrol' mission ---
        patrol_config = mission_config.get('patrol', {})
        self.patrol_waypoints = np.array(patrol_config.get('waypoints', []))
        self.current_patrol_waypoint_index = 0

        # --- Initialize for 'escort' mission ---
        escort_config = mission_config.get('escort', {})
        self.vip_waypoints = np.array(escort_config.get('vip_waypoints', []))
        self.vip_speed = escort_config.get('vip_speed', 5.0)
        self.current_vip_waypoint_index = 0
        self.vip_position = self.vip_waypoints[0] if len(self.vip_waypoints) > 0 else np.zeros(3)

        # --- Initialize for 'recon' mission ---
        recon_config = mission_config.get('recon', {})
        self.recon_zone_center = np.array(recon_config.get('zone_center', [250, 250, 100]))
        self.recon_zone_radius = recon_config.get('zone_radius', 100.0)
        self.recon_exploration_points = recon_config.get('exploration_points', 5)
        self.recon_phase = "TRANSIT"  # Phases: TRANSIT -> EXPLORING
        self.current_recon_target = self.recon_zone_center
        self.recon_points_visited = 0

        # --- Initialize for 'search_destroy' mission ---
        search_config = mission_config.get('search_destroy', {})
        self.search_area_center = np.array(search_config.get('search_area_center', [250, 250, 100]))
        self.search_area_radius = search_config.get('search_area_radius', 150.0)
        self.hidden_target_position = np.array(search_config.get('hidden_target_position', [400, 400, 150]))
        self.detection_radius = search_config.get('detection_radius', 50.0)
        self.search_phase = "TRANSIT" # Phases: TRANSIT -> SEARCHING -> DESTROY
        self.current_search_target = self.search_area_center
        self.target_found = False


    def get_current_target(self, swarm_center_of_mass, dt: float):
        """Determines the current target for the swarm based on the active mission."""
        if self.mission_type == 'patrol':
            return self._update_patrol_target(swarm_center_of_mass)
        elif self.mission_type == 'escort':
            return self._update_escort_target(dt)
        elif self.mission_type == 'recon':
            return self._update_recon_target(swarm_center_of_mass)
        elif self.mission_type == 'search_destroy':
            return self._update_search_destroy_target(swarm_center_of_mass)
        else:
            # Default target if mission type is not recognized
            return np.array([250, 250, 100])

    def _update_patrol_target(self, swarm_center_of_mass):
        """Logic for the patrol mission."""
        if len(self.patrol_waypoints) == 0:
            return np.array([250, 250, 100])
        
        target_waypoint = self.patrol_waypoints[self.current_patrol_waypoint_index]
        if np.linalg.norm(swarm_center_of_mass - target_waypoint) < self.waypoint_threshold:
            self.current_patrol_waypoint_index = (self.current_patrol_waypoint_index + 1) % len(self.patrol_waypoints)
        return self.patrol_waypoints[self.current_patrol_waypoint_index]

    def _update_escort_target(self, dt: float):
        """Logic for the escort mission."""
        if len(self.vip_waypoints) < 2:
            return self.vip_position

        target_waypoint = self.vip_waypoints[self.current_vip_waypoint_index]
        direction_vector = target_waypoint - self.vip_position
        distance_to_target = np.linalg.norm(direction_vector)

        if distance_to_target < 1.0:
            self.current_vip_waypoint_index = (self.current_vip_waypoint_index + 1) % len(self.vip_waypoints)
            # Recalculate after updating the waypoint
            target_waypoint = self.vip_waypoints[self.current_vip_waypoint_index]
            direction_vector = target_waypoint - self.vip_position
            distance_to_target = np.linalg.norm(direction_vector)
        
        movement_this_step = self.vip_speed * dt
        if distance_to_target > 0:
            self.vip_position += (direction_vector / distance_to_target) * min(movement_this_step, distance_to_target)
        return self.vip_position

    def _generate_random_point_in_sphere(self, center, radius):
        """Helper function to generate a random point within a sphere."""
        vec = np.random.randn(3)
        if np.linalg.norm(vec) > 0:
            vec /= np.linalg.norm(vec)
        # Use cube root of random number for uniform distribution within the sphere
        random_radius = radius * np.random.rand() ** (1/3)
        return center + vec * random_radius

    def _update_recon_target(self, swarm_center_of_mass):
        """Logic for the reconnaissance mission."""
        if self.recon_phase == "TRANSIT":
            if np.linalg.norm(swarm_center_of_mass - self.recon_zone_center) < self.waypoint_threshold:
                log.info("Swarm has reached the recon zone. Starting exploration phase.")
                self.recon_phase = "EXPLORING"
                self.current_recon_target = self._generate_random_point_in_sphere(self.recon_zone_center, self.recon_zone_radius)
                log.info("New recon point generated", target=np.round(self.current_recon_target, 1).tolist())

        if self.recon_phase == "EXPLORING":
            if self.recon_points_visited >= self.recon_exploration_points:
                # Recon mission is complete, hold the last position.
                return self.current_recon_target

            if np.linalg.norm(swarm_center_of_mass - self.current_recon_target) < self.waypoint_threshold:
                self.recon_points_visited += 1
                if self.recon_points_visited < self.recon_exploration_points:
                    self.current_recon_target = self._generate_random_point_in_sphere(self.recon_zone_center, self.recon_zone_radius)
                    log.info("New recon point generated", target=np.round(self.current_recon_target, 1).tolist(), points_visited=self.recon_points_visited)
                else:
                    log.info("Reconnaissance mission complete. All points visited.")
        return self.current_recon_target

    def _update_search_destroy_target(self, swarm_center_of_mass):
        """Logic for the search and destroy mission."""
        # If the target is found, the mission is simple: converge and destroy.
        if self.search_phase == "DESTROY":
            return self.hidden_target_position

        # Phase 1: Transit to the search area
        if self.search_phase == "TRANSIT":
            if np.linalg.norm(swarm_center_of_mass - self.search_area_center) < self.waypoint_threshold:
                log.info("Swarm has reached the search area. Beginning SEARCH phase.")
                self.search_phase = "SEARCHING"
                # Generate the first random point to start the search.
                self.current_search_target = self._generate_random_point_in_sphere(self.search_area_center, self.search_area_radius)

        # Phase 2: Search the area
        if self.search_phase == "SEARCHING":
            # Check for target detection at every step of the search.
            distance_to_hidden_target = np.linalg.norm(swarm_center_of_mass - self.hidden_target_position)
            if distance_to_hidden_target < self.detection_radius:
                log.warning(
                    "*** ENEMY TARGET DETECTED! ***",
                    target_location=np.round(self.hidden_target_position, 1).tolist(),
                    detection_distance=f"{distance_to_hidden_target:.1f}m"
                )
                self.search_phase = "DESTROY"
                return self.hidden_target_position

            # If target not found, continue exploring the search area.
            if np.linalg.norm(swarm_center_of_mass - self.current_search_target) < self.waypoint_threshold:
                self.current_search_target = self._generate_random_point_in_sphere(self.search_area_center, self.search_area_radius)
                log.info("Continuing search, moving to new random point.", target=np.round(self.current_search_target, 1).tolist())

        return self.current_search_target
