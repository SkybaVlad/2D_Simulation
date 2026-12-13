from dataclasses import dataclass


@dataclass(frozen=True)
class FoodType:
    color: tuple[int, int, int]
    growth_probability: float
    initial_probability: float


@dataclass(frozen=True)
class Species:
    color: tuple[int, int, int]
    initial_count: int
    birth_probability: float
    foods: tuple[str, ...] = ()
    prey: tuple[str, ...] = ()


WIDTH, HEIGHT = 30, 20
TICKS_PER_SECOND = 5

FOODS = {
    "grass": FoodType(color=(83, 145, 91), growth_probability=0.015,
                      initial_probability=0.45),
}

SPECIES = {
    "sheep": Species(color=(255, 245, 222), initial_count=24,
                     birth_probability=0.07, foods=("grass",)),
}
