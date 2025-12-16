"""
Pawn module - represents agents in the simulation.
"""

from .needs import Needs
from ai.utility_ai import UtilityAI


class Pawn:
    """Represents an agent in the simulation."""
    
    _id_counter = 0
    
    def __init__(self, role: str, x: int = 0, y: int = 0, traits: dict = None):
        """
        Initialize a pawn.
        
        Args:
            role: Role of the pawn ('student' or 'teacher')
            x: Initial X position
            y: Initial Y position
            traits: Optional dictionary of personality traits
        """
        Pawn._id_counter += 1
        self.id = Pawn._id_counter
        self.role = role
        self.position = (x, y)
        self.needs = Needs()
        self.traits = traits or {}
        self.current_job = None
    
    def update_needs(self) -> None:
        """Update all needs for this pawn."""
        self.needs.update()
    
    def set_position(self, x: int, y: int) -> None:
        """
        Set the pawn's position.
        
        Args:
            x: X coordinate
            y: Y coordinate
        """
        self.position = (x, y)
    
    def assign_job(self, job) -> None:
        """
        Assign a job to this pawn.
        
        Args:
            job: Job object to assign
        """
        self.current_job = job
    
    def decide_job(self, world=None) -> None:
        """
        Pawn decides on a job using Utility AI.
        
        Args:
            world: Optional World object for global context
        """
        best_job = UtilityAI.decide_best_job(self, world)
        if best_job:
            self.assign_job(best_job)
    
    def __repr__(self) -> str:
        x, y = self.position
        job_info = f", job='{self.current_job.name}'" if self.current_job else ""
        return f"Pawn(id={self.id}, role='{self.role}', pos=({x},{y}){job_info}, {self.needs})"
