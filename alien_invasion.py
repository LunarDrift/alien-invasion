import sys
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize game and create game resources."""

        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        self.screen = pygame.display.set_mode(
        (self.settings.screen_width, self.settings.screen_height,))
        pygame.display.set_caption("Alien Invasion")

        # Create an instance to store game statistics
        # and create a scoreboard
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        # Make instance of ship after screen has loaded
        self.ship = Ship(self)
        # Create the group that holds the bullets
        self.bullets = pygame.sprite.Group()
        # Create the group that holds aliens
        self.aliens = pygame.sprite.Group()
        # Create a fleet of aliens
        self._create_fleet()
        # Set background color
        self.bg_color = (230, 230, 230)

        # Start Alien Invasion in an inactive state
        self.game_active = False

        # Make the Play button
        self.play_button = Button(self, "Play")


    def run_game(self):
        """Start the main loop for the game"""
        while True:
            # Use helper method to check for keyboard/mouse events
            self._check_events()

            if self.game_active:
                # Update ships position
                self.ship.update()
                # Update bullet position
                self._update_bullets()
                # Update alien position
                self._update_aliens()

            # Use helper method for screen updates
            self._update_screen()
            # Use self.clock.tick for 60 FPS
            self.clock.tick(60)


    def _check_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)

    
    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)   # button_clicked stores a True/False value
        # Game will restart ONLY if Play is clicked and game is not currently active
        if button_clicked and not self.game_active:
            # Reset the game settings
            self.settings.initialize_dynamic_settings()
            
            # Reset the game statistics
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True

            # Get rid of any remaining bullets and aliens
            self.bullets.empty()
            self.aliens.empty()

            # Create a new fleet and center the ship
            self._create_fleet()
            self.ship.center_ship()

            # Hide the mouse cursor. Doesn't seem to work with WSL
            pygame.mouse.set_visible(False)


    def _check_keydown_events(self, event):
        """Respond to keypresses"""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()


    def _check_keyup_events(self, event):
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False
            

    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)


    def _update_bullets(self):
        """Update position of bullets and get rid of old bullets."""
        # Update bullet position
        self.bullets.update()
        # Get rid of bullets that have disappeared
        for bullet in self.bullets.copy():  # Can't remove items from a list/Group within a for loop - loop over a copy instead
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)  # Free to modify original list/Group now

        self._check_bullet_alien_collisions()


    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        # Check for any bullets that have hit aliens
        # If so, get rid of the bullet and alien
        # groupcollide() adds a key/value pair to the dictionary it returns
        collisions = pygame.sprite.groupcollide(
            self.bullets,   # Key 1
            self.aliens,    # Key 2
            True,           # Value 1  - Controls whether it gets deleted upon collision. Set to False for super-bullet that penetrates everything
            True            # Value 2
        )
        # ^^^ Any bullet that collides with an alien becomes a key in the collisions dictionary.
        # The value associated with each bullet is a list of aliens it has collided with
        # Update score when alien shot down
        if collisions:
            # Loop through values (list of aliens a bullet has hit) in collisions dictionary
            for aliens in collisions.values():
                # Make sure to award points for each alien hit. Each value is a list of aliens hit by a bullet, so multiply by the number of aliens
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        # Repopulate the fleet
        # Check if the aliens group is empty. If it is, make a call to _create_fleet()
        if not self.aliens:
            # Destroy existing bullets, create new fleet, speed up game
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            # If a fleet is destroyed, Increase level
            self.stats.level += 1
            self.sb.prep_level()


    def _update_aliens(self):
        """Check if the fleet is at an edge, then update positions."""
        self._check_fleet_edges()
        self.aliens.update()

        # Look for alien-ship collisions
        # spritecollideany() returns None if no collisions occur and the if block won't execute
        # If it finds an alien that collides with ship, returns that Alien and the if block executes
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
        
        # Look for aliens hitting the bottom of the screen
        self._check_aliens_bottom()


    def _create_fleet(self):
        """Create a fleet of aliens.
        Creating one instance of Alien and then 
        Adding it to the group that will hold the fleet."""
        # Make an alien and keep adding aliens until there's no room left
        # Spacing between aliens is one alien width
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size     # .size gives a tuple of the rect's width and height

        # Set initial x,y values for placement of first alien in fleet
        # Place it one alien width from left, one alien height down from top
        current_x, current_y = alien_width, alien_height
        # Control how many rows are placed on screen with nested loop
        # If there is enough space on screen, spawn another alien
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            # Finished a row; reset x value, and increment y value
            current_x = alien_width
            current_y += 2 * alien_height


    def _create_alien(self, x_position, y_position):
        """Create an alien and place it in the row."""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)


    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        # Loop through the fleet
        for alien in self.aliens.sprites():
            # Call check_edges() on each alien. If it returns True, alien is at an edge; fleet needs to change direction
            if alien.check_edges():
                self._change_fleet_direction()
                break


    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1


    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        if self.stats.ships_left > 0:
            # Decrement ships_left and update scoreboard
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            # Get rid of any remaining bullets and aliens
            self.bullets.empty()
            self.aliens.empty()

            # Create a new fleet and center the ship
            self._create_fleet()
            self.ship.center_ship()
            # Pause
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)


    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                # Treat this the same as if the ship got hit
                self._ship_hit()
                break


    def _update_screen(self):
        """Update images on the screen, and flip to the new screen"""
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)

        # Draw the score information
        self.sb.show_score()

        # Draw the Play button if the game is inactive
        if not self.game_active:
            self.play_button.draw_button()

        pygame.display.flip()


if __name__ == '__main__':
    # Make a game instance, run the game
    ai = AlienInvasion()
    ai.run_game()