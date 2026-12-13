from collections import Counter

import pygame

from config import FOODS, HEIGHT, SPECIES, TICKS_PER_SECOND, WIDTH
from ecosystem import Ecosystem


class EcosystemApp:
    CELL_SIZE = 24
    MARGIN = 20
    GRID_TOP = 82
    STEP_EVENT = pygame.USEREVENT + 1
    BACKGROUND = (22, 31, 29)
    TEXT = (245, 243, 228)
    MUTED = (171, 190, 177)
    SOIL = (56, 68, 55)

    def __init__(self):
        pygame.display.init()
        pygame.font.init()
        self.world = Ecosystem()
        self.paused = False
        self.grid_bottom = self.GRID_TOP + HEIGHT * self.CELL_SIZE
        legend_rows = (len(FOODS) + len(SPECIES) + 3) // 4
        self.screen = pygame.display.set_mode((
            max(680, WIDTH * self.CELL_SIZE + self.MARGIN * 2),
            self.grid_bottom + 66 + 25 * legend_rows,
        ))
        pygame.display.set_caption("2D Ecosystem")
        self.title_font = pygame.font.Font(None, 38)
        self.font = pygame.font.Font(None, 23)
        self.clock = pygame.time.Clock()

    def run(self):
        pygame.time.set_timer(self.STEP_EVENT, round(1000 / TICKS_PER_SECOND))
        try:
            while self.handle_events():
                self.draw()
                self.clock.tick(60)
        finally:
            pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == self.STEP_EVENT and not self.paused:
                self.world.step()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                if event.key == pygame.K_n and self.paused:
                    self.world.step()
                if event.key == pygame.K_r:
                    self.world = Ecosystem()
        return True

    def draw(self):
        self.screen.fill(self.BACKGROUND)
        self.write("2D Ecosystem", (self.MARGIN, 15), self.title_font, self.TEXT)
        state = "Paused" if self.paused else "Running"
        self.write(f"{state}  /  Tick {self.world.tick}", (self.MARGIN, 52),
                   self.font, self.MUTED)
        for x, y in self.world.cells:
            position = (x, y)
            rect = pygame.Rect(self.MARGIN + x * self.CELL_SIZE,
                               self.GRID_TOP + y * self.CELL_SIZE,
                               self.CELL_SIZE - 1, self.CELL_SIZE - 1)
            food = self.world.food.get(position)
            color = FOODS[food].color if food is not None else self.SOIL
            pygame.draw.rect(self.screen, color, rect)
            animal = self.world.animals.get(position)
            if animal is not None:
                pygame.draw.circle(self.screen, self.BACKGROUND, rect.center, 9)
                pygame.draw.circle(self.screen, SPECIES[animal.species].color,
                                   rect.center, 7)
        self.draw_legend()
        controls = "Space  Pause / Resume     N  Step while paused     R  Reset     Esc  Quit"
        self.write(controls, (self.MARGIN, self.screen.get_height() - 34),
                   self.font, self.MUTED)
        pygame.display.flip()

    def draw_legend(self):
        foods = Counter(self.world.food.values())
        animals = Counter(animal.species for animal in self.world.animals.values())
        entries = [
            (name, rules.color, foods[name], False) for name, rules in FOODS.items()
        ] + [
            (name, rules.color, animals[name], True) for name, rules in SPECIES.items()
        ]
        column_width = (self.screen.get_width() - 2 * self.MARGIN) // 4
        for index, (name, color, count, is_animal) in enumerate(entries):
            row, column = divmod(index, 4)
            x = self.MARGIN + column * column_width
            y = self.grid_bottom + 16 + row * 25
            if is_animal:
                pygame.draw.circle(self.screen, color, (x + 7, y + 8), 7)
            else:
                pygame.draw.rect(self.screen, color, (x, y + 1, 14, 14))
            self.write(f"{name.capitalize()}  {count}", (x + 23, y), self.font,
                       self.TEXT)

    def write(self, text, position, font, color):
        self.screen.blit(font.render(text, True, color), position)


if __name__ == "__main__":
    EcosystemApp().run()
