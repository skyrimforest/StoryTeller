"""
Concrete jobs module - specific job implementations.
"""

from .base import Job


class AttendClass(Job):
    """Attending class reduces stress and increases hunger."""
    
    def __init__(self):
        super().__init__(name="AttendClass", duration=8)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of attending class."""
        pawn.needs.get_need('stress').satisfy(2.0)
        pawn.needs.get_need('hunger').value += 1.0


class Study(Job):
    """Studying reduces stress and consumes energy."""
    
    def __init__(self):
        super().__init__(name="Study", duration=6)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of studying."""
        pawn.needs.get_need('stress').satisfy(1.5)
        pawn.needs.get_need('energy').satisfy(1.0)


class Eat(Job):
    """Eating reduces hunger and slightly reduces energy."""
    
    def __init__(self):
        super().__init__(name="Eat", duration=2)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of eating."""
        pawn.needs.get_need('hunger').satisfy(25.0)
        pawn.needs.get_need('energy').satisfy(0.5)


class Sleep(Job):
    """Sleeping fully restores energy and reduces stress."""
    
    def __init__(self):
        super().__init__(name="Sleep", duration=12)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of sleeping."""
        pawn.needs.get_need('energy').value = 10.0  # Start low, gradually restore
        pawn.needs.get_need('stress').satisfy(3.0)


class Socialize(Job):
    """Socializing reduces social need and stress."""
    
    def __init__(self):
        super().__init__(name="Socialize", duration=4)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of socializing."""
        pawn.needs.get_need('social').satisfy(15.0)
        pawn.needs.get_need('stress').satisfy(1.0)


class SkipClass(Job):
    """Skipping class reduces stress but increases social need."""
    
    def __init__(self):
        super().__init__(name="SkipClass", duration=8)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of skipping class."""
        pawn.needs.get_need('stress').satisfy(3.0)
        pawn.needs.get_need('social').value += 2.0
        pawn.needs.get_need('hunger').value += 1.5


class Argue(Job):
    """Arguing increases stress and reduces social need."""
    
    def __init__(self):
        super().__init__(name="Argue", duration=3)
    
    def apply_effects(self, pawn) -> None:
        """Apply effects of arguing."""
        pawn.needs.get_need('stress').value += 5.0
        pawn.needs.get_need('social').value += 10.0
