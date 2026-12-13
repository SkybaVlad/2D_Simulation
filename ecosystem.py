from dataclasses import dataclass
from random import Random

from config import FOODS, HEIGHT, SPECIES, WIDTH

Position = tuple[int, int]


@dataclass(frozen=True)
class Animal:
    species: str


class Ecosystem:
    def __init__(self, width=WIDTH, height=HEIGHT, foods=FOODS, species=SPECIES,
                 seed=None):
        self.width = width
        self.height = height
        self.food_types = foods
        self.species = species
        self.random = Random(seed)
        self.tick = 0
        self.cells = [(x, y) for y in range(height) for x in range(width)]
        self.food: dict[Position, str] = {}
        self.animals: dict[Position, Animal] = {}
        self._grow_food(initial=True)

        # Sample without replacement so initial animals never share a cell.
        count = sum(rules.initial_count for rules in species.values())
        positions = iter(self.random.sample(self.cells, count))
        for name, rules in species.items():
            for _ in range(rules.initial_count):
                self.animals[next(positions)] = Animal(name)

    def neighbors(self, position):
        x, y = position
        return [
            (nx, ny)
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if 0 <= nx < self.width and 0 <= ny < self.height
        ]

    def step(self):
        self._grow_food()
        self._move_animals()
        self._breed_animals()
        self.tick += 1

    def _grow_food(self, initial=False):
        for position in self.cells:
            if position in self.food:
                continue
            for name, rules in self.food_types.items():
                probability = (rules.initial_probability if initial
                               else rules.growth_probability)
                if self.random.random() < probability:
                    self.food[position] = name
                    break

    def _move_animals(self):
        turns = list(self.animals.items())
        self.random.shuffle(turns)
        for position, animal in turns:
            # A predator may have eaten this animal earlier in the tick.
            if self.animals.get(position) is not animal:
                continue
            rules = self.species[animal.species]
            destinations = []
            meals = []
            for neighbor in self.neighbors(position):
                occupant = self.animals.get(neighbor)
                if occupant is None:
                    destinations.append(neighbor)
                    if self.food.get(neighbor) in rules.foods:
                        meals.append(neighbor)
                elif occupant.species in rules.prey:
                    meals.append(neighbor)

            choices = meals or destinations
            if choices:
                destination = self.random.choice(choices)
                del self.animals[position]
                # Moving onto prey replaces it with the predator.
                self.animals[destination] = animal
            else:
                destination = position
            if self.food.get(destination) in rules.foods:
                del self.food[destination]

    def _breed_animals(self):
        parents = self.animals.copy()
        for position, animal in parents.items():
            rules = self.species[animal.species]
            for neighbor in self.neighbors(position):
                partner = parents.get(neighbor)
                # Tuple ordering gives each pair exactly one chance.
                if neighbor <= position or partner is None:
                    continue
                if partner.species != animal.species:
                    continue
                nearby = self.neighbors(position) + self.neighbors(neighbor)
                empty = [cell for cell in nearby if cell not in self.animals]
                if empty and self.random.random() < rules.birth_probability:
                    self.animals[self.random.choice(empty)] = Animal(animal.species)
