import pygame, sys
pygame.init()
screen = pygame.display.set_mode((640, 360))
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 42)
x = 0
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT: sys.exit()
    x = (x + 3) % 640
    screen.fill((30,30,30))
    pygame.draw.rect(screen, (0,200,0), (x, 160, 40, 40))
    screen.blit(font.render("hello web", True, (255,255,0)), (10,10))
    pygame.display.flip()
    clock.tick(60)
