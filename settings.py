import pygame

class Settings:
    #A class to store all the settings for Alien Invasion

    def __init__(self):
        #Initialize the game's settings
        #Screen settings
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_colour = (230,230, 230)
        self.image_colour = (230, 230, 230)
        self.ship_limit = 3

        #Bullet settings
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_colour = (60, 60, 60)
        self.bullets_allowed = 3

        #Alien settings
        self.fleet_drop_speed= 10

        #How quickly the game speeds up
        self.speedup_scale= 1.3
        #How quickly alien point value increases
        self.score_scale = 1.2
        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        #Initialize settings that change through the game
        self.ship_speed = 1.5
        self.bullet_speed = 2
        self.alien_speed = 1

        # fleet_direction of 1 represents going right and fleet_direction of -1 represents going left
        self.fleet_direction = 1

        #Scoring settings
        self.alien_points = 5

    def increase_speed(self):
        #Increase speed settings and alien point values
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale
        self.alien_points = int(self.alien_points * self.score_scale)