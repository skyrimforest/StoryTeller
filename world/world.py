"""
World module - handles the simulation world state.
"""

from .tile import Tile


class World:
    """Represents the simulation world with a grid of tiles and time management."""
    
    def __init__(self, width: int, height: int):
        """
        Initialize the world.
        
        Args:
            width: Width of the world grid
            height: Height of the world grid
        """
        self.width = width
        self.height = height
        self.tick = 0
        self.day = 0
        self.grid = self._create_grid()
        self.pawns = []
        
        # Global parameters that Storyteller can adjust
        self.class_intensity = 1.0  # 1.0 = normal, < 1.0 = reduced
        self.teacher_intervention_level = 0.0
        self.social_event_active = False
        self.rest_period_active = False
    
    def _create_grid(self) -> list:
        """
        Create a 2D grid of tiles.
        
        Returns:
            2D list of Tile objects
        """
        grid = []
        # Define tile types for the campus
        tile_types = ['classroom', 'dorm', 'canteen', 'library', 'plaza']
        
        for y in range(self.height):
            row = []
            for x in range(self.width):
                # Assign tile types in a simple pattern
                tile_type = tile_types[(x + y) % len(tile_types)]
                tile = Tile(x, y, tile_type)
                row.append(tile)
            grid.append(row)
        
        return grid
    
    def add_pawn(self, pawn) -> None:
        """
        Add a pawn to the world.
        
        Args:
            pawn: Pawn object to add
        """
        self.pawns.append(pawn)
    
    def record_event(self, event_type: str, description: str, data: dict = None) -> None:
        """
        Record an event in the world (for narrative logging).
        
        Args:
            event_type: Type of event
            description: Event description
            data: Optional data dictionary
        """
        # This will be called by external loggers
        # We keep it here for potential future use
        pass
    
    def step(self) -> None:
        """Advance the simulation by one tick."""
        self.tick += 1
        # Update day: assume 24 ticks per day
        self.day = self.tick // 24
        
        # Update all pawns
        for pawn in self.pawns:
            # If pawn has no job, decide on one (pass self for world context)
            if pawn.current_job is None:
                pawn.decide_job(world=self)
            
            # If pawn has a job, process it
            if pawn.current_job:
                pawn.current_job.apply_effects(pawn)
                
                # Check if job is complete
                if pawn.current_job.tick():
                    pawn.current_job = None
            
            # Update needs (natural decay/increase)
            pawn.update_needs()
    
    def get_tile(self, x: int, y: int) -> Tile:
        """
        Get a tile at the specified coordinates.
        
        Args:
            x: X coordinate
            y: Y coordinate
            
        Returns:
            Tile object at (x, y)
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y][x]
        return None
    
    def __repr__(self) -> str:
        return f"World(tick={self.tick}, day={self.day}, size={self.width}x{self.height}, pawns={len(self.pawns)})"
