import pygame
from pygame.sprite import Sprite


class Bullet(Sprite):
    # A class to manage bullets fired from a ship

    def __init__(self, ai_game):
        # Create bullet at ship's current location
        super().__init__()
        self.screen = ai_game.screen
        self.settings = ai_game.settings

        self.base_image = ai_game.banana_bmp  # BMP with color key already set
        self.image = self.base_image
        self.rect = self.image.get_rect(midtop=ai_game.ship.rect.midtop)

        #Store the bullet position as a float
        self.y = float(self.rect.y)
        self.angle = 0
        self.spin_speed = 12

    def update(self):
        #Move bullet up the screen
        #Update the exact position of the bullet
        self.y -= self.settings.bullet_speed
        #Update the rect position
        self.rect.y = int(self.y)

        #rotate, and reapply color key
        # rotate: makes a NEW surface -> reapply colorkey
        center = self.rect.center
        rotated = pygame.transform.rotozoom(self.base_image, self.angle, 1.0).convert()
        rotated.set_colorkey(self.base_image.get_colorkey(), pygame.RLEACCEL)
        self.image = rotated
        self.rect = self.image.get_rect(center=center)

        self.angle = (self.angle + self.spin_speed) % 360

    def draw_bullet(self):
        #Draw the bullet to the screen
        self.screen.blit(self.image, self.rect)



