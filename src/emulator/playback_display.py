#!/usr/bin/env python3

import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import warnings
warnings.filterwarnings(
    "ignore",
    message="pkg_resources is deprecated as an API",
    category=UserWarning,
)
import pygame

from utils.constants import Constants
from comms.scene_receiver import SceneReceiver
from ui.board_renderer import BoardRenderer

class App:

    def __init__(self):

        pygame.init()

        self.screen = pygame.display.set_mode((Constants.WIDTH, Constants.HEIGHT))
        pygame.display.set_caption("F1 Timing")

        self.clock = pygame.time.Clock()
        self.is_running = True
        self.elapsed_time = 0.0
        self.display_time = 0.0
        self.time_accumulator = 0.0
        self.scene_receiver = SceneReceiver(host="0.0.0", port=8080, base_path="/api", scene_handler=self.handle_scene)
        self.scene_receiver.start()
        self.board_renderer = BoardRenderer()

    def run(self):
        while self.is_running:
            dt = self.clock.tick(Constants.FPS) / 1000.0
            dt = min(dt, 0.05)
            self.handle_events()
            self.update(dt)
            self.draw()
        pygame.quit()

    def quit(self):
        self.is_running = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                # ESC quits for now
                if event.key == pygame.K_ESCAPE:
                    self.quit()

#                self.handle_key_down(event)
#
#    def handle_key_down(self, event: pygame.event.Event):
#        if event.key == pygame.K_LEFT:
#            self.board.change_direction(Direction.LEFT)
#        elif event.key == pygame.K_RIGHT:
#            self.board.change_direction(Direction.RIGHT)
#        elif event.key == pygame.K_DOWN:
#            self.board.change_direction(Direction.DOWN)
#        elif event.key == pygame.K_UP:
#            self.board.change_direction(Direction.UP)


    def handle_scene(self, endpoint: str, scene: dict[str, object]) -> None:
        self.board_renderer.update(scene)

    def update(self, dt: float):
        pass

    def draw(self):
        # Fill screen with background 0,0,0
        self.screen.fill((50, 50, 50))
#        self.screen.fill((255, 0, 255))

        # Draw UI
        self.board_renderer.draw(self.screen)

        pygame.display.flip()


if __name__ == "__main__":
    app = App()
    app.run()
