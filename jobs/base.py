"""
Base module - base classes for job definitions.
"""

from abc import ABC, abstractmethod


class Job(ABC):
    """Base class for all jobs."""
    
    def __init__(self, name: str, duration: int):
        """
        Initialize a job.
        
        Args:
            name: Name of the job
            duration: Duration in ticks
        """
        self.name = name
        self.duration = duration
        self.elapsed_ticks = 0
    
    @abstractmethod
    def apply_effects(self, pawn) -> None:
        """
        Apply the effects of the job on a pawn.
        
        Args:
            pawn: Pawn object to apply effects to
        """
        pass
    
    def tick(self) -> bool:
        """
        Progress the job by one tick.
        
        Returns:
            True if job is complete, False otherwise
        """
        self.elapsed_ticks += 1
        return self.elapsed_ticks >= self.duration
    
    def is_complete(self) -> bool:
        """Check if the job is complete."""
        return self.elapsed_ticks >= self.duration
    
    def __repr__(self) -> str:
        return f"Job('{self.name}', {self.elapsed_ticks}/{self.duration})"
