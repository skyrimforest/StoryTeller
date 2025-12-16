"""
Tile module - represents individual tiles in the world.
"""


class Tile:
    """Represents a single tile in the world grid."""
    
    def __init__(self, x: int, y: int, tile_type: str):
        """
        Initialize a tile.
        
        Args:
            x: X coordinate
            y: Y coordinate
            tile_type: Type of tile (e.g., 'classroom', 'dorm', 'canteen')
        """
        self.x = x
        self.y = y
        self.tile_type = tile_type
    
    def __repr__(self) -> str:
        return f"Tile({self.x}, {self.y}, '{self.tile_type}')"
