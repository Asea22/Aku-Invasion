import pygame
from pygame.sprite import Sprite
from paths import asset


class Ship(Sprite):
    #A class to manage the ship

    def __init__(self, ai_game):
        #Initialize ship and set its starting position
        super().__init__()
        self.screen = ai_game.screen
        self.screen_rect = ai_game.screen.get_rect()
        self.settings = ai_game.settings

        #Load ship image and get its rect
        base = pygame.image.load(asset('images','Bandicoot.png'))
        #Changes size of image
        scaled = pygame.transform.smoothscale(base, (120, 120))
        #Gets the color of the image's background
        ck = scaled.get_at((0, 0))
        #Matches image's background with screen's background
        scaled.set_colorkey(ck)
        self.image = scaled
        #Positions image
        self.rect = self.image.get_rect(midbottom=self.screen_rect.midbottom)

        #Store a float for the ship's exact horizontal position
        self.x = float(self.rect.x)
        #Movement Flag; start with a ship that is not moving
        self.moving_right = False
        self.moving_left = False
        self.x = float(self.rect.x)

    def update(self):
        #Update ship's position based on movement flag
        # Update the ship's x value not the rect
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed

        #Update rect object based on x
        self.rect.x = self.x

    def center_ship(self):
        #Center the ship on the screen
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)

    def blitme(self):
        #Draw the ship at its current location
        self.screen.blit(self.image, self.rect)