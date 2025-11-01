class GameStats:
    """Track statistics for Alien Invasion."""

    def __init__(self, ai_game):
        """Initialize statistics."""
        self.settings = ai_game.settings
        self.reset_stats()

        # Prepare the initial score images
        self.prep_score()
        self.prep_high_score()

    
    def reset_stats(self):
        """Initialize statistics that can chahnge during the game."""
        self.ships_left = self.settings.ship_limit
        self.score = 0