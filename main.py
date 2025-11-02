import time
import sys
import pygame
import asyncio
import os
os.environ["PYGBAG_DISABLE_SOUND"] = "1"
pygame.init()
from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien
from random import randint
from explosion import Explosion
from paths import asset


class AlienInvasion:
    #Overall class to manage assets and behaviours
    def __init__(self):
        #Initialize game and create game resources
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()
        self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))

        #Set the background
        bg = pygame.image.load(asset('images','jungle_background.png')).convert()
        self.bg_image = pygame.transform.smoothscale(bg, self.screen.get_size())
        self.bg_rect = self.bg_image.get_rect()
        pygame.display.set_caption('Alien Invasion')

        # Create an instance to store game statistics and scoreboard
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        #Load Banana image as bullet, format it and make it transparent
        banana = pygame.image.load(asset("images","fruit_banana.png")).convert()
        banana = pygame.transform.smoothscale(banana, (44, 30)).convert()
        ck = banana.get_at((0, 0))[:3]  # sample background colour
        banana.set_colorkey(ck, pygame.RLEACCEL)  # make it transparent


        self.ship = Ship(self)
        self.banana_bmp = banana
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        # 1) load + slice the explosion sheet (8 columns × 4 rows)
        self.explosion_frames = self._load_explosion_frames(asset(
            "images", "explosionFull.png"), cols=8, rows=4, scale=(96, 96)
        )

        # 2) a group that will hold Explosion sprites spawned on hit
        self.explosions = pygame.sprite.Group()

        # Importing wav for explosion sound
        self.snd_explosion = pygame.mixer.Sound(asset("sounds","Bottle Break.ogg"))
        self.snd_explosion.set_volume(0.6)  # 0.0–1.0

        # Importing wav for throw sound
        self.throw = pygame.mixer.Sound(asset("sounds","sfx_throw.ogg"))
        self.throw.set_volume(0.6)

        #Start game in active state
        self.game_active = False

        #Make the Play button
        self.play_button = Button(self, 'Play')

        #Set audio flag
        self._audio_unlocked = False

        #Initializing hit pause
        self._hit_message_until = 0.0
        self._hit_font = pygame.font.Font(asset("fonts", "ARCADE_I.TTF"), 68)  # cache font once


    def _unlock_audio(self):
        """Initialize mixer on the first user gesture so browsers allow sound."""
        if getattr(self, "_audio_unlocked", False):
            return
        try:
            # Initialize mixer now (safe even if pygame.init() already ran)
            pygame.mixer.init()
            # Optionally play a silent blip to fully unlock on iOS/Safari
            silent = pygame.mixer.Sound(asset("sounds", "sfx_throw.wav"))
            silent.set_volume(0.0)
            silent.play()
        except Exception:
            # If anything goes wrong, just continue without crashing.
            pass
        self._audio_unlocked = True

    def run_game(self):
        print("LOOP: entering main loop")
        #Start the main loop for the game
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
                dt = self.clock.get_time() / 1000.0
                self.explosions.update(dt)
            self._update_screen()
            self.clock.tick(60)
            dt = self.clock.get_time() / 1000.0


    def _check_events(self):
            #Respond to key presses and mouse events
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
        #Start new game when player click Play
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            self._unlock_audio()
            self.settings.initialize_dynamic_settings()
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_lives()
            self.game_active = True
            #Hide the mouse cursor
            pygame.mouse.set_visible(False)

        #Get rid of any remaining bullets and aliens
        self.bullets.empty()
        self.aliens.empty()

        #Create a new fleet and center the ship
        self._create_fleet()
        self.ship.center_ship()

    def _check_keydown_events(self, event):
        #Respond to key presses
        if event.key == pygame.K_RIGHT:
            # Move ship to the right
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            # Move ship to the left
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()

    def _check_keyup_events(self, event):
        #Respond to key presses
        if event.key == pygame.K_RIGHT:
            # Move ship to the right
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            # Move ship to the left
            self.ship.moving_left = False

    def _fire_bullet(self):
        #Create a new bullet and add it to the bullet group
        if len(self.bullets) < self.settings.bullets_allowed:
            self.throw.play()
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        self.bullets.update()
        #Update position of bullets and get rid of old bullets
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        #Respond to bullet alien collision
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)

        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len((aliens))
            self.sb.prep_score()
            self.sb.check_high_score()
        for bullet, aliens_hit in collisions.items():
            for alien in aliens_hit:
                #Play sound when there is a collision
                self.snd_explosion.play()
                #Play the explosion animations
                self.explosions.add(Explosion(self, alien.rect.center))
        if not self.aliens:
            #Destroy existing bullets and create new fleet
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            #Increase level
            self.stats.level += 1
            self.sb.prep_level()


        # ---------- helper that does the slicing ----------

    def _load_explosion_frames(self, path, cols, rows, scale=None):
        #Create frames from explosion sprite
        sheet = pygame.image.load(path).convert_alpha()
        sw, sh = sheet.get_size()  # sheet width/height
        fw, fh = sw // cols, sh // rows  # frame (tile) width/height
        assert sw % cols == 0 and sh % rows == 0, "Sheet not evenly divisible."

        frames = []
        for r in range(rows):
            for c in range(cols):
                x = c * fw
                y = r * fh
                frame = sheet.subsurface(pygame.Rect(x, y, fw, fh)).copy()
                if scale is not None:
                    frame = pygame.transform.smoothscale(frame, scale)
                frames.append(frame)
        return frames

    def _update_aliens(self):
        #Check if the fleet is at an edge and update positions
        self._check_fleet_edges()
        self.aliens.update()

        #Look for alien and ship collisions
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        #Look for aliens hitting the bottom of the screen
        self._check_aliens_bottom()

    def _check_aliens_bottom(self):
        #Check is aliens have reached the bottom of the screen
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #Treat it the same as if the ship got hit
                self._ship_hit()
                break

    def _ship_hit(self):
        #Respond to the ship being hit by an alien
        if self.stats.ships_left > 0:
            #Decrement ships-left
            self.stats.ships_left -= 1
            self.sb.prep_lives()

            #Get rid of any remaining bullets
            self.bullets.empty()
            self.aliens.empty()

            #Create a new fleet and center the ship
            self._create_fleet()
            self.ship.center_ship()

            # 3) short pause so player can see it
            self._hit_message_until = time.time() + 1.0

        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _create_fleet(self):
        #Create a fleet of aliens
        #Create an alien ad continue adding aliens until there is no more space horizontally
        #Spacing between aliens with one alien's width and one alien height
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size
        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 2 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += randint(0, 4) * alien_width

                #Finished a row, reset x value, and increment y value
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position):
        #Create an alien and place it in the row
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        #Respond appropriately if any aliens have reached an edge
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        #Drop the entire fleet and change the direction
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _update_screen(self):
        self.screen.fill((60, 120, 200))
        self.screen.blit(self.bg_image, self.bg_rect)
        self.bullets.draw(self.screen)
        self.explosions.draw(self.screen)
        self.ship.blitme()
        self.aliens.draw(self.screen)
        #Draw the score information
        self.sb.show_score()
        #Draw the play button if the game is inactive
        if not self.game_active:
            self.play_button.draw_button()
        # Show hit message while timer active
        if self._hit_message_until > time.time():
            font = pygame.font.Font(asset("fonts", "ARCADE_I.TTF"), 68)
            msg = font.render("You Got Hit!", True, (255, 255, 0))
            rect = msg.get_rect(center=self.screen.get_rect().center)
            self.screen.blit(msg, rect)
        pygame.display.flip()

"""if __name__ == '__main__':
    #Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()"""

async def main():
    ai = AlienInvasion()
    # let the browser event loop start
    await asyncio.sleep(0)

    while True:
        ai._check_events()

        if ai.game_active:
            ai.ship.update()
            ai._update_bullets()
            ai._update_aliens()
            dt = ai.clock.tick(60) / 1000.0
            ai.explosions.update(dt)

        ai._update_screen()
        # CRITICAL: yield back to the browser every frame
        await asyncio.sleep(0)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError:
        # if an event loop already exists (some pygbag builds), reuse it
        asyncio.get_event_loop().run_until_complete(main())
