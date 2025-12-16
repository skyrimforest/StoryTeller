"""
Needs module - defines agent needs and desires.
"""


class Need:
    """Represents a single need value with decay and recovery."""
    
    def __init__(self, name: str, initial_value: float = 50.0, decay_rate: float = 1.0):
        """
        Initialize a need.
        
        Args:
            name: Name of the need (e.g., 'energy', 'hunger')
            initial_value: Initial value (0-100)
            decay_rate: How much the need increases per tick (decay)
        """
        self.name = name
        self.value = initial_value
        self.decay_rate = decay_rate
        self.max_value = 100.0
        self.min_value = 0.0
    
    def update(self) -> None:
        """Update the need value (decay over time)."""
        self.value = min(self.max_value, self.value + self.decay_rate)
    
    def satisfy(self, amount: float) -> None:
        """
        Satisfy the need by reducing its value.
        
        Args:
            amount: Amount to reduce the need
        """
        self.value = max(self.min_value, self.value - amount)
    
    def __repr__(self) -> str:
        return f"{self.name}={self.value:.1f}"


class Needs:
    """Container for all needs of an agent."""
    
    def __init__(self):
        """Initialize all needs."""
        self.needs = {
            'energy': Need('energy', initial_value=80.0, decay_rate=0.8),
            'hunger': Need('hunger', initial_value=50.0, decay_rate=1.5),
            'stress': Need('stress', initial_value=30.0, decay_rate=2.0),
            'social': Need('social', initial_value=60.0, decay_rate=0.6),
        }
    
    def update(self) -> None:
        """Update all needs."""
        for need in self.needs.values():
            need.update()
    
    def get_need(self, name: str) -> Need:
        """
        Get a specific need by name.
        
        Args:
            name: Name of the need
            
        Returns:
            Need object or None if not found
        """
        return self.needs.get(name)
    
    def __repr__(self) -> str:
        needs_str = ", ".join(str(need) for need in self.needs.values())
        return f"Needs({needs_str})"
