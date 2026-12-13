# 2D Ecosystem

Grass grows on a grid, and sheep move, eat, and reproduce. The window shows the grid, the current tick, and a count for each food and animal species.

## Run on Windows

With Python 3.13 installed, open PowerShell in this folder and run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Press **Space** to pause or resume, **N** to advance one tick while paused, **R** to reset the world, or **Esc** to exit. [Pygame documentation](https://www.pygame.org/docs/)

## The default world

The default world has 30 columns and 20 rows. A green square is a cell with grass, a muted square is bare ground, and a cream circle is a sheep. A circle can appear over a green square because animals and food occupy separate layers. The legend counts the grass patches and sheep currently on the grid.

At tick 0, each cell independently has a 45% chance of starting with grass. The model then places 24 sheep in randomly chosen, distinct cells. The app starts running at five ticks per second. A tick is one complete update of the world, and the displayed tick number counts completed updates. Reset creates a fresh random world at tick 0. If you reset while paused, you can inspect the starting grid before pressing **N**.

## How the code is organized

| Class | Responsibility |
| --- | --- |
| `FoodType` | Stores the display color and the probabilities for initial placement and later growth. |
| `Species` | Stores the display color, initial population, birth probability, and diet. |
| `Animal` | Represents an individual animal and records its species. Its coordinates are the key in the world's animal dictionary. |
| `Ecosystem` | Owns the grid state and applies the simulation rules in `step()`. |
| `EcosystemApp` | Opens the Pygame window, handles input, and displays the model. |

The model stores animals and food in two dictionaries keyed by `(x, y)`. A cell can hold one animal and one food item at the same time. The model runs independently of Pygame, and an optional `seed` lets you repeat a run with the same configuration.

Coordinates start at `(0, 0)` in the top-left corner. The column `x` increases to the right, and the row `y` increases downward. For example, `food[(4, 2)] = "grass"` means there is grass in column 4, row 2. When a sheep moves, the model removes its old entry from `animals` and stores the same animal at its destination. Eating grass removes the entry from `food`.

`main.py` handles the window and keyboard. A timer event or a manual step calls `Ecosystem.step()` in `ecosystem.py`, then the window draws the updated state. The rules and starting values come from `config.py`.

## What happens in one tick

1. **Grow food.** Each cell without food can grow one item. Food types are tried in configuration order until one grows. Grass starts with a 45% placement chance and regrows with a 1.5% chance per empty food cell per tick.
2. **Move and eat.** Animals take turns in random order. Each animal chooses an adjacent meal if one is available. Otherwise it chooses a free neighbor or stays in place if surrounded. A predator that moves onto prey takes its cell. An animal eats any allowed food on the cell where it ends its turn.
3. **Reproduce.** After movement, each adjacent pair of the same species gets one chance to produce an offspring if either parent has a free neighboring cell. The offspring goes into a randomly selected free cell next to either parent. Newborns take their first turn on the next tick.

Neighbors share an edge. The grid has fixed boundaries. The default sheep birth probability is 7% per eligible pair per tick.

### How the code applies these rules

- **Probability checks.** The model draws a random number from 0 up to 1. Growth or birth happens when that number is below the configured probability. For example, a draw of `0.04` passes the sheep's `0.07` birth check.
- **Movement and diet.** `_move_animals()` looks up each animal's diet by its species name. If a sheep at `(3, 2)` has grass at `(4, 2)` as its only adjacent meal, it moves there and removes the grass entry. Each animal sees the changes made by earlier turns in the same tick. If a predator has already eaten an animal, the model skips that animal's turn.
- **Births.** `_breed_animals()` takes a snapshot of the animals after movement and uses coordinate order to check each pair once. It checks the current grid for free cells before each birth, so two offspring cannot claim the same cell.

### Follow two sheep through a tick

Suppose sheep A starts at `(3, 2)` and sheep B at `(5, 3)`. Each has one neighboring grass patch available, and the growth phase adds no new patches around them during this tick.

| Phase | What happens |
| --- | --- |
| Movement and feeding | Sheep A moves to `(4, 2)` and sheep B moves to `(5, 2)`. Each removes the grass at its destination. |
| Reproduction | The sheep now share an edge. Suppose there is a free cell at `(4, 3)` and the birth draw is `0.04`. That is below `0.07`, so a lamb appears in one of the available neighboring cells, such as `(4, 3)`. |
| End of the tick | The sheep count rises from two to three in this example. The two eaten patches can try to regrow at the start of the next tick, when the lamb can also move and eat. |

A draw of `0.09` would leave the count at two. Diagonal pairs and pairs surrounded by other animals cannot produce a lamb. A sheep can be part of more than one eligible pair in the same tick.

### What changes the population

Births add animals, and predation removes them. The default configuration contains only sheep, which eat grass. A sheep that goes without food survives and can still reproduce when it meets the pairing rules. As the grid fills up, pairs have fewer free cells for offspring. In a completely occupied grid, births stop until an animal cell becomes free.

## Add species and food

In `config.py`, **add each new entry inside the braces of the existing dictionary**. Add food types to `FOODS` and animal species to `SPECIES`. Keep the existing entries and separate entries with commas. You don't need to create another dictionary.

### Add wolves

To run the [wolf example](#wolves-and-sheep-at-tick-52), add this entry after the sheep in `SPECIES` and restart the app.

```python
    "wolf": Species(
        color=(120, 120, 120),
        initial_count=5,
        birth_probability=0.03,
        prey=("sheep",),
    ),
```

The simulation starts with five wolves. Each eligible wolf pair has a 3% chance of producing a pup per tick.

### Add berries and boars

The example below starts with two wolves and adds berries and boars. In each species' diet, use food names in `foods` and animal species names in `prey`.

```python
FOODS = {
    "grass": FoodType(color=(83, 145, 91), growth_probability=0.015,
                      initial_probability=0.45),
    "berries": FoodType(color=(191, 110, 153), growth_probability=0.008,
                        initial_probability=0.12),
}

SPECIES = {
    "sheep": Species(color=(255, 245, 222), initial_count=24,
                     birth_probability=0.07, foods=("grass",)),
    "wolf": Species(color=(220, 140, 90), initial_count=2,
                    birth_probability=0.02, prey=("sheep",)),
    "boar": Species(color=(206, 167, 117), initial_count=3,
                    birth_probability=0.03, foods=("grass", "berries"),
                    prey=("sheep",)),
}
```

Sheep eat grass, wolves eat sheep, and boars can eat both plant food and sheep. Use probabilities from `0.0` to `1.0`. For a defense demo, set the sheep birth probability to `1.0` and step through a few ticks to observe births.

| Setting | What it changes |
| --- | --- |
| `initial_count` | How many animals of that species spawn at startup or reset. The sum across species must fit on the grid. |
| `birth_probability` | The chance per eligible pair each tick. `0.0` disables births, and `1.0` guarantees a birth when the pair has space. |
| `foods` and `prey` | The names the animal can eat. An omitted list defaults to empty. |
| `initial_probability` and `growth_probability` | The chance a food type is placed at startup and the chance it grows during a tick. Each check applies to a cell without food when that food type is tried. |
| `color` | The RGB color of the food square or animal circle. |

The model uses the names in these dictionaries to make feeding and reproduction decisions. For example, a boar with an adjacent berry patch and an adjacent sheep can choose either as a meal. Restart the app after editing `config.py` to load the new settings.

The app automatically draws new foods and species and adds their counts to the legend. To let sheep eat berries too, change the existing sheep entry to use `foods=("grass", "berries")`.

## Add terrain or new rules

For an obstacle such as a rock, store blocked positions separately from food in `Ecosystem` in `ecosystem.py`. Exclude those cells when placing animals, growing food, moving, and choosing birth locations. Draw the rocks in `EcosystemApp.draw()` in `main.py`.

For a rule that runs every tick, add a method to `Ecosystem` and call it from `step()`. Order matters. For example, checking hunger after movement and before breeding would let animals eat before the check and keep animals that starve from reproducing. This would also require tracking energy on each `Animal`.

## Example runs

### Sheep and grass at tick 10

In this run, the grid shows 25 sheep (cream circles) and 162 patches of grass (green squares). One sheep near the right edge is standing on grass.

<img width="940" height="847" alt="2D Ecosystem running at tick 10. Sheep and grass are scattered across a 30-by-20 grid, with population counts and keyboard controls below." src="https://github.com/user-attachments/assets/4fdba546-07db-4930-872b-889725a58086" />

### Wolves and sheep at tick 52

In this separate run, five wolves (gray circles) share the grid with 12 sheep (cream circles) and 172 grass patches (green squares). Two wolves are near the upper left and three are near the bottom. When a wolf moves onto a neighboring sheep, it eats the sheep and takes its place.

<img width="952" height="860" alt="Tick 52 with two gray wolves near the upper left and three along the bottom, among 12 sheep and 172 grass patches." src="https://github.com/user-attachments/assets/b43a772a-96c3-460b-a342-7205c122c704" />
