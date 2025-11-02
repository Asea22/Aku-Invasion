import pygame
from pygame.sprite import Sprite

class Explosion(Sprite):
    def __init__(self, game, pos, fps=20.0):
        super().__init__()
        # reuse frames that the game preloaded (list[Surface])
        self.frames = game.explosion_frames
        self.index = 0.0
        self.fps   = fps

        self.image = self.frames[0]
        self.rect  = self.image.get_rect(center=pos)

    def update(self, dt):
        # advance animation
        self.index += self.fps * dt
        if self.index >= len(self.frames):
            self.kill()          # finished -> remove self
            return

        i = int(self.index)
        center = self.rect.center
        self.image = self.frames[i]
        self.rect  = self.image.get_rect(center=center)
