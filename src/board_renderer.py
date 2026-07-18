import pygame
from typing import List

from utils.constants import Constants
from utils.resources import Utils

class BoardRenderer():

    FONT_PATH = Utils.resource_path(Constants.FONT_PATH)
    
    def __init__(self, scene_object):
        self.font = pygame.font.Font(self.FONT_PATH, 18)
        self.flag = False
        self.scene_object = scene_object

    def update(self, scene_object):
        self.scene_object = scene_object

    def draw(self, surface: pygame.Surface):
        self.flag = False
        for object in self.scene_object:
            text_surface = self.font.render(object["text"], True, (255, 100, 255))
            position = object["position"]
            surface.blit(text_surface, (position["x"], position["y"]))

        text_surface = self.font.render("F1 Race Playback", True, (255, 100, 255))
        surface.blit(text_surface, (50, 50))
