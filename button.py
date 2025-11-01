import pygame.font      # lets Pygame render text to the screen


class Button:
    """A class to build buttons for the game."""

    def __init__(self, ai_game, msg):
        """Initialize button attributes."""
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()

        # Set the dimensions and properties of the button
        self.width, self.height = 200, 50
        self.buttton_color = (0, 135, 0)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont(None, 48)   # Font, size  'None' uses default font

        # Build the button's rect object and center it
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.screen_rect.center

        # The button message needs to be prepped only once
        self._prep_msg(msg)


    def _prep_msg(self, msg):
        """Turn msg into a rendered image and center text on the button"""
        # Pygame works with text by rendering the string you want to display as an image

        self.msg_image = self.font.render(
            msg,                        # Text to be rendered as an image
            True,                       # Antialiasing makes edges smoother - True/False
            self.text_color,            # Font color
            self.buttton_color          # Background color. If no color, Pygame will try to render font with a transparent background
        )
        # Center text image on button by creating rect from image and setting its center to match button center
        self.msg_image_rect = self.msg_image.get_rect()
        self.msg_image_rect.center = self.rect.center


    def draw_button(self):
        """Draw blank button and then draw message."""

        # Draw rectangular portion of button with screen.fill()
        self.screen.fill(self.buttton_color, self.rect)
        # Draw text image to screen, passing it an image and the rect object associated with the image
        self.screen.blit(self.msg_image, self.msg_image_rect)