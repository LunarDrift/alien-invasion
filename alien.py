import pygame
from pygame.sprite import Sprite

class Alien(Sprite):
    """A class to represent a single alien in the fleet."""

    def __init__(self, ai_game):
        """Initialize the alien and set its starting position."""
        super().__init__()
        self.screen = ai_game.screen

        # Create a settings parameter so we can access the alien's speed in update()
        self.settings = ai_game.settings

        # Load the alien image and set its rect attribute
        self.image = pygame.image.load('images/alien.bmp')
        self.rect = self.image.get_rect()

        # Start each new alien near the top left of the screen
        self.rect.x = self.rect.width
        self.rect.y = self.rect.height

        # Store the alien's exact horizontal position
        self.x = float(self.rect.x)

    def update(self):
        """Move the alien to the right."""
        # Each time update alien's position, move it to the right by amount stored in alien_speed
        # Track the alien's exact position with self.x - can hold float values
        self.x += self.settings.alien_speed
        # Then use the value of self.x to update the alien's rect
        self.rect.x = self.x