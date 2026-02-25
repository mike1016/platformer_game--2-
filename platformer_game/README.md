# SCS3411 - Computer Games Programming
## Final Lab: Complete 2D Platformer Game

### Author Information
- **Name:** Michael Nyaga Chege
- **Student ID:** P15/1908/2022
- **Date:** February 2026

---

## Project Overview

This is a complete 2D platformer game built with Python and the Arcade library. The game extends the platformer tutorial to include all required features plus bonus features.

---

## Features Implemented

### Required Features (100%)

| Feature | Weight | Status |
|---------|--------|--------|
| **Game State Management** | 20% | ✅ Complete |
| - Start Menu Screen | | ✅ |
| - Gameplay Screen | | ✅ |
| - Game Over Screen | | ✅ |
| - Win Screen | | ✅ |
| **Player Animation** | 20% | ✅ Complete |
| - Idle animation | | ✅ |
| - Walking animation (left/right) | | ✅ |
| - Jumping animation | | ✅ |
| - Falling animation | | ✅ |
| **Collision & Pickups** | 20% | ✅ Complete |
| - Coin collection with points | | ✅ |
| - Coins removed on pickup | | ✅ |
| - Sound effects on collection | | ✅ |
| **Win/Lose Logic** | 15% | ✅ Complete |
| - Lose when health = 0 | | ✅ |
| - Win when reaching end of final level | | ✅ |
| - Score tracking across levels | | ✅ |
| **Code Quality & Structure** | 15% | ✅ Complete |
| - Well-organized code | | ✅ |
| - Comprehensive comments | | ✅ |
| - Object-oriented design | | ✅ |

### Bonus Features (+10%)

| Bonus Feature | Status |
|---------------|--------|
| **BONUS 1: Extra Level of Difficulty** | ✅ Complete |
| - Easy Mode (5 health, slow enemies) | ✅ |
| - Normal Mode (3 health, medium enemies) | ✅ |
| - Hard Mode (2 health, fast enemies, more damage) | ✅ |
| **BONUS 2: Enemy System** | ✅ Complete |
| - Zombie enemies that patrol | ✅ |
| - Enemies damage player on contact | ✅ |
| - Invincibility frames after hit | ✅ |
| - More enemies on harder levels | ✅ |

---

## How to Run the Game

### Prerequisites

1. **Python 3.8 or higher** installed on your system
2. **Arcade library** installed

### Installation

```bash
# Install the arcade library
pip install arcade

# Navigate to the game directory
cd platformer_game

# Run the game
python main.py
```

### Alternative Run Command
```bash
python -m main
```

---

## Game Controls

| Key | Action |
|-----|--------|
| **Arrow Keys** or **WASD** | Move player |
| **UP** or **W** | Jump |
| **LEFT** or **A** | Move left |
| **RIGHT** or **D** | Move right |
| **ENTER** | Select menu option |
| **ESC** | Return to menu |

---

## Game Mechanics

### Scoring
- Each coin collected: **75 points**
- Score persists between levels
- Final score displayed on Game Over / Win screen

### Health System
- Health varies by difficulty (2-5 hearts)
- Lose health by:
  - Touching enemies (zombies)
  - Touching hazards (lava/spikes)
  - Falling off the map
- Invincibility frames (1.5 seconds) after taking damage
- Game over when health reaches 0

### Difficulty Levels
| Difficulty | Starting Health | Enemy Speed | Enemy Damage |
|------------|-----------------|-------------|--------------|
| Easy | 5 | Slow | 1 |
| Normal | 3 | Medium | 1 |
| Hard | 2 | Fast | 2 |

### Win Condition
- Complete all levels (reach the end of level 2)
- Collect coins for bonus points

---

## File Structure

```
platformer_game/
│
├── main.py           # Main game file with all code
├── README.md         # This documentation file
│
└── (Uses Arcade built-in resources for assets)
    - Player sprites: femaleAdventurer series
    - Enemy sprites: zombie series
    - Tiles: Arcade tiled maps (map2_level_1.json, map2_level_2.json)
    - Sounds: coin1.wav, jump1.wav, gameover1.wav, hit1.wav
```

---

## Code Structure

### Classes

1. **`PlayerCharacter(arcade.Sprite)`**
   - Handles player sprite with full animation support
   - Methods: `update_animation()`

2. **`Enemy(arcade.Sprite)`**
   - Patrol-based enemy AI
   - Methods: `update()`

3. **`PlatformerGame(arcade.Window)`**
   - Main game class
   - Handles all game states, rendering, and logic
   - Key methods:
     - `setup()` - Initialize/reset game
     - `setup_enemies()` - Create enemies for current level
     - `on_draw()` - Render current game state
     - `on_update()` - Game logic and physics
     - `on_key_press()` / `on_key_release()` - Input handling
     - `take_damage()` - Handle player damage

### Game States
- `GAME_STATE_MENU` (0) - Main menu
- `GAME_STATE_PLAYING` (1) - Active gameplay
- `GAME_STATE_GAME_OVER` (2) - Player lost
- `GAME_STATE_WIN` (3) - Player won

---

## Technical Notes

- Built on **Arcade 3.x** API
- Uses **TileMap** system for level loading
- Implements **PhysicsEnginePlatformer** for movement/collision
- Uses **Camera2D** for scrolling and GUI

---

## Screen Recording Demo

[Link to your screen recording demo video here]

Demo video shows:
1. Main menu navigation
2. Difficulty selection
3. Gameplay with coin collection
4. Player animations (idle, walk, jump)
5. Enemy encounters
6. Taking damage and invincibility
7. Level transition
8. Win/Lose conditions

---

## Acknowledgments

- Arcade Library: https://arcade.academy/
- Built-in assets from Kenney.nl
- Based on the Arcade Platformer Tutorial

---

## License

This project is created for educational purposes as part of SCS3411 coursework at the University of Nairobi, Department of Computing and Informatics.
