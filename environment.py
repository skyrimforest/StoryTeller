"""
Environment module - AI-ready simulation interface.

Provides a standard interface for external AI systems (RL, LLM) to:
- Observe world state
- Take actions
- Get rewards
"""

from world.world import World
from pawn.pawn import Pawn
from storyteller.storyteller import Storyteller
from log.narrative_logger import NarrativeLogger
from ai.utility_ai import UtilityAI


class PawnObservation:
    """Observation state of a single pawn."""
    
    def __init__(self, pawn_id: int, role: str, position: tuple, 
                 needs: dict, current_job: str = None, traits: dict = None):
        """
        Initialize pawn observation.
        
        Args:
            pawn_id: Unique pawn identifier
            role: 'student' or 'teacher'
            position: (x, y) tuple
            needs: Dictionary of need values
            current_job: Current job name or None
            traits: Dictionary of traits
        """
        self.pawn_id = pawn_id
        self.role = role
        self.position = position
        self.needs = needs
        self.current_job = current_job
        self.traits = traits or {}
    
    def to_dict(self) -> dict:
        """Convert observation to dictionary format."""
        return {
            'pawn_id': self.pawn_id,
            'role': self.role,
            'position': self.position,
            'needs': self.needs,
            'current_job': self.current_job,
            'traits': self.traits,
        }


class WorldObservation:
    """Complete world state observation."""
    
    def __init__(self, tick: int, day: int, pawn_observations: list, 
                 global_metrics: dict, world_parameters: dict = None):
        """
        Initialize world observation.
        
        Args:
            tick: Current tick number
            day: Current day number
            pawn_observations: List of PawnObservation objects
            global_metrics: Dictionary of global metrics
            world_parameters: Dictionary of world parameters
        """
        self.tick = tick
        self.day = day
        self.pawn_observations = pawn_observations
        self.global_metrics = global_metrics
        self.world_parameters = world_parameters or {}
    
    def to_dict(self) -> dict:
        """Convert observation to dictionary format."""
        return {
            'tick': self.tick,
            'day': self.day,
            'pawns': [obs.to_dict() for obs in self.pawn_observations],
            'global_metrics': self.global_metrics,
            'world_parameters': self.world_parameters,
        }


class SimulationEnvironment:
    """AI-ready simulation environment interface."""
    
    def __init__(self, width: int = 10, height: int = 10, enable_logging: bool = True):
        """
        Initialize the simulation environment.
        
        Args:
            width: World width
            height: World height
            enable_logging: Whether to enable narrative logging
        """
        self.world = World(width=width, height=height)
        self.storyteller = Storyteller()
        self.logger = NarrativeLogger() if enable_logging else None
        self.enable_logging = enable_logging
        
        # Track override decisions
        self.decision_overrides = {}  # {pawn_id: job_instance}
        self.max_steps = 0
        self.current_step = 0
    
    def reset(self, pawn_configs: list = None) -> WorldObservation:
        """
        Reset the environment for a new episode.
        
        Args:
            pawn_configs: List of dicts with pawn configuration
                         Each dict: {'role': 'student'|'teacher', 'x': int, 'y': int, 'traits': dict}
            
        Returns:
            Initial world observation
        """
        self.world = World(width=self.world.width, height=self.world.height)
        self.storyteller = Storyteller()
        if self.enable_logging:
            self.logger = NarrativeLogger()
        self.decision_overrides = {}
        self.current_step = 0
        
        # Create pawns
        if pawn_configs is None:
            # Default: 8 pawns
            pawn_configs = [
                {'role': 'student', 'x': 0, 'y': 0, 'traits': {}},
                {'role': 'student', 'x': 1, 'y': 0, 'traits': {}},
                {'role': 'student', 'x': 2, 'y': 0, 'traits': {}},
                {'role': 'student', 'x': 3, 'y': 0, 'traits': {}},
                {'role': 'student', 'x': 4, 'y': 0, 'traits': {}},
                {'role': 'student', 'x': 5, 'y': 0, 'traits': {}},
                {'role': 'teacher', 'x': 6, 'y': 0, 'traits': {}},
                {'role': 'teacher', 'x': 7, 'y': 0, 'traits': {}},
            ]
        
        for config in pawn_configs:
            pawn = Pawn(
                role=config.get('role', 'student'),
                x=config.get('x', 0),
                y=config.get('y', 0),
                traits=config.get('traits', {})
            )
            self.world.add_pawn(pawn)
        
        return self.observe()
    
    def observe(self) -> WorldObservation:
        """
        Observe the current world state.
        
        Returns:
            WorldObservation containing all relevant state information
        """
        # Get pawn observations
        pawn_observations = []
        for pawn in self.world.pawns:
            needs_dict = {
                'stress': pawn.needs.get_need('stress').value,
                'hunger': pawn.needs.get_need('hunger').value,
                'energy': pawn.needs.get_need('energy').value,
                'social': pawn.needs.get_need('social').value,
            }
            
            obs = PawnObservation(
                pawn_id=pawn.id,
                role=pawn.role,
                position=pawn.position,
                needs=needs_dict,
                current_job=pawn.current_job.name if pawn.current_job else None,
                traits=pawn.traits
            )
            pawn_observations.append(obs)
        
        # Get global metrics
        global_metrics = Storyteller.analyze_world(self.world)
        
        # Get world parameters
        world_parameters = {
            'class_intensity': self.world.class_intensity,
            'teacher_intervention_level': self.world.teacher_intervention_level,
            'social_event_active': self.world.social_event_active,
            'rest_period_active': self.world.rest_period_active,
        }
        
        return WorldObservation(
            tick=self.world.tick,
            day=self.world.day,
            pawn_observations=pawn_observations,
            global_metrics=global_metrics,
            world_parameters=world_parameters
        )
    
    def override_pawn_decision(self, pawn_id: int, job) -> None:
        """
        Override a pawn's decision with external action.
        
        This allows RL/LLM agents to take control of specific pawns.
        
        Args:
            pawn_id: ID of the pawn to override
            job: Job instance to assign (or None to clear override)
        """
        if job is None:
            self.decision_overrides.pop(pawn_id, None)
        else:
            self.decision_overrides[pawn_id] = job
    
    def step(self, num_ticks: int = 1) -> tuple:
        """
        Advance the simulation by the specified number of ticks.
        
        Args:
            num_ticks: Number of ticks to simulate (default: 1)
            
        Returns:
            Tuple of (observation, metrics)
                observation: WorldObservation after step
                metrics: Dictionary with step metrics (reward, events, etc.)
        """
        events = []
        
        for _ in range(num_ticks):
            self.current_step += 1
            
            # Apply decision overrides before world step
            for pawn_id, job in self.decision_overrides.items():
                pawn = next((p for p in self.world.pawns if p.id == pawn_id), None)
                if pawn and pawn.current_job is None:
                    pawn.assign_job(job)
            
            # World step (applies default AI if no override)
            pre_state = {
                'avg_stress': Storyteller.analyze_world(self.world)['avg_stress']
            }
            
            self.world.step()
            
            # Check for story events
            if self.world.tick % 24 == 0:  # End of day
                self.storyteller.evaluate_and_act(self.world)
                
                if self.storyteller.events_log:
                    recent_event = self.storyteller.events_log[-1]
                    events.append({
                        'type': 'story_event',
                        'name': recent_event.name,
                        'description': recent_event.description,
                        'tick': self.world.tick
                    })
                
                # Generate narrative if logging enabled
                if self.enable_logging:
                    narrative = self.logger.generate_day_narrative(self.world, self.world.day)
                    self.logger.reset_daily_events()
            
            # Log events for narrative
            if self.enable_logging:
                for pawn in self.world.pawns:
                    if pawn.current_job:
                        self.logger.record_event(
                            tick=self.world.tick,
                            event_type='job_assigned',
                            description=f"Pawn {pawn.id} assigned {pawn.current_job.name}",
                            data={'pawn_id': pawn.id, 'job_name': pawn.current_job.name}
                        )
        
        # Get post-step observation and metrics
        observation = self.observe()
        post_state = {
            'avg_stress': observation.global_metrics['avg_stress']
        }
        
        metrics = {
            'events': events,
            'world_tick': self.world.tick,
            'world_day': self.world.day,
            'num_pawns': len(self.world.pawns),
        }
        
        return observation, metrics
    
    def get_pawn_action_space(self) -> list:
        """
        Get available actions (jobs) for a pawn.
        
        Returns:
            List of job names available for assignment
        """
        return UtilityAI.AVAILABLE_JOBS.copy()
    
    def run_headless(self, num_ticks: int = 240, verbose: bool = False) -> dict:
        """
        Run simulation without visualization (headless mode).
        
        Args:
            num_ticks: Total number of ticks to simulate
            verbose: Whether to print status updates
            
        Returns:
            Dictionary with simulation results
        """
        observation = self.reset()
        
        if verbose:
            print(f"[Headless] Starting simulation for {num_ticks} ticks")
            print(f"[Headless] Pawns: {len(self.world.pawns)}")
        
        results = {
            'final_observation': None,
            'events_log': [],
            'daily_narratives': [],
            'world_history': {
                'ticks': [],
                'avg_stress': [],
                'avg_energy': [],
                'avg_hunger': [],
                'avg_social': [],
            }
        }
        
        for tick in range(num_ticks):
            observation, metrics = self.step(num_ticks=1)
            
            results['events_log'].extend(metrics['events'])
            
            # Record daily stats
            if self.world.tick % 24 == 0:
                results['world_history']['ticks'].append(self.world.tick)
                results['world_history']['avg_stress'].append(
                    observation.global_metrics['avg_stress']
                )
                results['world_history']['avg_energy'].append(
                    observation.global_metrics['avg_energy']
                )
                results['world_history']['avg_hunger'].append(
                    observation.global_metrics['avg_hunger']
                )
                results['world_history']['avg_social'].append(
                    observation.global_metrics['avg_social']
                )
                
                if self.enable_logging and self.logger.narrative_history:
                    results['daily_narratives'].append(
                        self.logger.narrative_history[-1]['narrative']
                    )
                
                if verbose:
                    print(f"[Headless] Day {self.world.day}: "
                          f"stress={observation.global_metrics['avg_stress']:.1f}, "
                          f"energy={observation.global_metrics['avg_energy']:.1f}")
        
        results['final_observation'] = observation.to_dict()
        
        if verbose:
            print(f"[Headless] Simulation complete. Total events: {len(results['events_log'])}")
        
        return results
    
    def get_pawn_by_id(self, pawn_id: int) -> Pawn:
        """
        Get a pawn by ID.
        
        Args:
            pawn_id: ID of the pawn
            
        Returns:
            Pawn object or None if not found
        """
        return next((p for p in self.world.pawns if p.id == pawn_id), None)
    
    def get_all_pawns(self) -> list:
        """
        Get all pawns in the world.
        
        Returns:
            List of Pawn objects
        """
        return self.world.pawns.copy()
