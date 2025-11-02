import pygame
from pygame.sprite import Sprite
from paths import asset


class Lives(Sprite):
    #A class to manage the ship

    def __init__(self, ai_game):
        #Initialize ship and set its starting position
        super().__init__()
        self.screen = ai_game.screen
        self.screen_rect = ai_game.screen.get_rect()
        self.settings = ai_game.settings

        #Load ship image and get its rect
        base = pygame.image.load(asset('images','corazon.png'))
        #Changes size of image
        scaled = pygame.transform.smoothscale(base, (80, 80))
        #Gets the color of the image's background
        ck = scaled.get_at((0, 0))
        #Matches image's background with screen's background
        scaled.set_colorkey(ck)
        self.image = scaled
        #Positions image
        self.rect = self.image.get_rect(midbottom=self.screen_rect.midbottom)



    def blitme(self):
        #Draw the ship at its current location
        self.screen.blit(self.image, self.rect)