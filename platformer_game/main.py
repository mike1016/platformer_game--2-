"""
================================================================================
SCS3411 - Computer Games Programming // January 2026
Final Lab: Complete 2D Platformer Game
================================================================================

COURSE INFORMATION:
    Course Code: SCS3411
    Course Name: Computer Games Programming
    Institution: University of Nairobi, Department of Computing and Informatics
    Semester: January 2026

AUTHOR INFORMATION:
    Name: Michael Nyaga Chege
    Student ID: P15/1908/2022
    Date: February 2026

PROJECT DESCRIPTION:
    This is a complete 2D platformer game built using Python and the Arcade
    library. The game extends the basic platformer tutorial to include all
    required features for the final lab assignment.

FEATURES IMPLEMENTED:
    Required Features (90%):
        1. Game State Management (20%) - Menu, Gameplay, Game Over, Win screens
        2. Player Animation (20%) - Idle, walking (left/right), jumping, falling
        3. Collision & Pickups (20%) - Coin collection with points and removal
        4. Win/Lose Logic (15%) - Health system and level completion
        5. Code Quality & Structure (15%) - Well-organized, commented OOP code
    
    Bonus Features (+10%):
        1. Multiple Difficulty Levels - Easy, Normal, Hard modes
        2. Enemy System - Zombie enemies that patrol and damage player

CONTROLS:
    - Arrow Keys or WASD: Move the player character
    - UP or W: Jump
    - LEFT or A: Move left
    - RIGHT or D: Move right
    - ENTER: Select menu options
    - ESC: Return to main menu

REQUIREMENTS:
    - Python 3.8 or higher
    - Arcade library (pip install arcade)

HOW TO RUN:
    python main.py

================================================================================
"""

# ==============================================================================
# IMPORTS
# ==============================================================================

import arcade  # Main game library - handles graphics, sound, input, physics

# ==============================================================================
# GAME CONSTANTS
# ==============================================================================
# Constants are values that don't change during the game.
# Using constants makes the code easier to modify and understand.
# Convention: Constants are written in UPPER_CASE_WITH_UNDERSCORES

# ------------------------------------------------------------------------------
# WINDOW SETTINGS
# ------------------------------------------------------------------------------
# These define the size and title of the game window

WINDOW_WIDTH = 1280      # Width of game window in pixels
WINDOW_HEIGHT = 720      # Height of game window in pixels
WINDOW_TITLE = "Platformer Adventure - SCS3411 Final Project"  # Window title bar text

# ------------------------------------------------------------------------------
# SPRITE SCALING CONSTANTS
# ------------------------------------------------------------------------------
# Sprites are 2D images used for game characters, objects, and backgrounds.
# Scaling adjusts their size: 1.0 = original size, 0.5 = half size, 2.0 = double

TILE_SCALING = 0.5       # Scale for map tiles (platforms, ground, etc.)
CHARACTER_SCALING = 1.0  # Scale for player character (1.0 = original size)
ENEMY_SCALING = 0.5      # Scale for enemy sprites

# ------------------------------------------------------------------------------
# MOVEMENT AND PHYSICS CONSTANTS
# ------------------------------------------------------------------------------
# These control how the player moves and how gravity affects them

PLAYER_MOVEMENT_SPEED = 5    # Horizontal movement speed (pixels per frame)
GRAVITY = 1.0                # Gravity strength (pulls player down each frame)
PLAYER_JUMP_SPEED = 18       # Initial upward velocity when jumping

# ------------------------------------------------------------------------------
# ANIMATION CONSTANTS
# ------------------------------------------------------------------------------
# Controls the speed of sprite animations

UPDATES_PER_FRAME = 5  # Number of game updates before changing animation frame
                       # Higher value = slower animation, Lower value = faster

# ------------------------------------------------------------------------------
# GAME STATE CONSTANTS
# ------------------------------------------------------------------------------
# The game can be in different "states" - each state shows different content
# Using constants instead of strings prevents typos and enables code completion

GAME_STATE_MENU = 0       # Main menu screen - player can start game or quit
GAME_STATE_PLAYING = 1    # Active gameplay - player controls character
GAME_STATE_GAME_OVER = 2  # Player lost - health reached zero
GAME_STATE_WIN = 3        # Player won - completed all levels

# ------------------------------------------------------------------------------
# DIFFICULTY LEVEL CONSTANTS
# ------------------------------------------------------------------------------
# Different difficulty settings affect gameplay challenge

DIFFICULTY_EASY = 0    # Easy mode - more health, slower enemies
DIFFICULTY_NORMAL = 1  # Normal mode - balanced gameplay
DIFFICULTY_HARD = 2    # Hard mode - less health, faster enemies, more damage

# Dictionary containing settings for each difficulty level
# This makes it easy to adjust game balance in one place
DIFFICULTY_SETTINGS = {
    DIFFICULTY_EASY: {
        "health": 5,           # Starting health points
        "enemy_speed": 1,      # How fast enemies move
        "enemy_damage": 1,     # Damage dealt by enemies
        "name": "Easy"         # Display name in menu
    },
    DIFFICULTY_NORMAL: {
        "health": 3,
        "enemy_speed": 2,
        "enemy_damage": 1,
        "name": "Normal"
    },
    DIFFICULTY_HARD: {
        "health": 2,
        "enemy_speed": 3,
        "enemy_damage": 2,
        "name": "Hard"
    },
}

# ------------------------------------------------------------------------------
# PLAYER DIRECTION CONSTANTS
# ------------------------------------------------------------------------------
# Used to track which direction the player is facing for animation

RIGHT_FACING = 0  # Index for right-facing textures in texture pair list
LEFT_FACING = 1   # Index for left-facing textures in texture pair list


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================
# Functions that perform specific tasks and can be reused throughout the code

def load_texture_pair(filename):
    """
    Load a texture pair consisting of a normal and horizontally flipped version.
    
    This function is essential for character animation because characters need
    to face both left and right. Instead of creating separate image files for
    each direction, we load one image and create a mirrored copy.
    
    Parameters:
        filename (str): Path to the image file to load
        
    Returns:
        list: A list containing two textures:
            - Index 0: Normal texture (facing right)
            - Index 1: Flipped texture (facing left)
    
    Technical Note:
        Different versions of the Arcade library use different method names
        for flipping textures. This function tries multiple approaches for
        maximum compatibility.
    """
    # Load the original texture from the file
    normal_texture = arcade.load_texture(filename)
    
    # Create flipped (mirrored) texture using the texture's flip method
    # We use try/except blocks to handle different Arcade versions
    try:
        # Arcade 3.x uses flip_left_right() method
        flipped_texture = normal_texture.flip_left_right()
    except AttributeError:
        # If that method doesn't exist, try alternative method name
        try:
            flipped_texture = normal_texture.flip_horizontally()
        except AttributeError:
            # If no flip method exists, use the same texture for both
            # (character won't visually flip, but game still works)
            flipped_texture = normal_texture
    
    # Return both textures as a list
    return [normal_texture, flipped_texture]


# ==============================================================================
# PLAYER CHARACTER CLASS
# ==============================================================================

class PlayerCharacter(arcade.Sprite):
    """
    Player character sprite with full animation support.
    
    This class extends arcade.Sprite to add animation functionality.
    The player has different animations for different states:
    - Idle: Standing still
    - Walking: Moving left or right
    - Jumping: Moving upward
    - Falling: Moving downward
    
    Inheritance:
        arcade.Sprite: Base class that handles sprite rendering, positioning,
                      collision detection, and basic sprite properties.
    
    Attributes:
        character_face_direction (int): Current facing direction (LEFT or RIGHT)
        cur_texture (int): Current frame in the walk animation cycle
        idle_texture_pair (list): Textures for idle animation
        jump_texture_pair (list): Textures for jumping animation
        fall_texture_pair (list): Textures for falling animation
        walk_textures (list): List of texture pairs for walk animation
    """

    def __init__(self):
        """
        Initialize the player character with all animation textures.
        
        This constructor:
        1. Calls the parent class constructor with an initial texture
        2. Sets up direction tracking for left/right facing
        3. Loads all animation textures (idle, jump, fall, walk)
        """
        # Define the path to player character images
        # ":resources:" is a special Arcade path that points to built-in assets
        main_path = ":resources:images/animated_characters/female_adventurer/femaleAdventurer"
        
        # Call parent class constructor with the idle texture
        # This initializes the sprite with proper hit box and rendering setup
        super().__init__(f"{main_path}_idle.png", scale=CHARACTER_SCALING)

        # Track which direction the character is facing
        # This determines which texture from the pair to use
        self.character_face_direction = RIGHT_FACING
        
        # Track current frame in walk animation cycle
        # This counter increments each update and determines which walk frame to show
        self.cur_texture = 0

        # ----------------------------------------------------------------------
        # LOAD ALL ANIMATION TEXTURES
        # ----------------------------------------------------------------------
        
        # Idle animation - single frame showing character standing still
        self.idle_texture_pair = load_texture_pair(f"{main_path}_idle.png")

        # Jump animation - shows character with arms up, ascending
        self.jump_texture_pair = load_texture_pair(f"{main_path}_jump.png")

        # Fall animation - shows character descending
        self.fall_texture_pair = load_texture_pair(f"{main_path}_fall.png")

        # Walk animation - 8 frames that cycle to create walking motion
        # Each frame is loaded as a texture pair (left and right versions)
        self.walk_textures = []
        for i in range(8):  # Load walk0.png through walk7.png
            texture = load_texture_pair(f"{main_path}_walk{i}.png")
            self.walk_textures.append(texture)

        # Set the initial texture to idle facing right
        self.texture = self.idle_texture_pair[0]

    def update_animation(self, delta_time: float = 1 / 60):
        """
        Update the player's animation based on current movement state.
        
        This method is called every frame to determine which texture to display.
        The animation logic follows this priority:
        1. If moving up (jumping) -> show jump texture
        2. If moving down (falling) -> show fall texture
        3. If not moving horizontally -> show idle texture
        4. If moving horizontally -> cycle through walk textures
        
        Parameters:
            delta_time (float): Time elapsed since last frame (not used here
                              but required by Arcade's animation system)
        """
        # ----------------------------------------------------------------------
        # UPDATE FACING DIRECTION
        # ----------------------------------------------------------------------
        # Check horizontal movement to determine facing direction
        # change_x is negative when moving left, positive when moving right
        
        if self.change_x < 0 and self.character_face_direction == RIGHT_FACING:
            # Moving left but facing right - flip to face left
            self.character_face_direction = LEFT_FACING
        elif self.change_x > 0 and self.character_face_direction == LEFT_FACING:
            # Moving right but facing left - flip to face right
            self.character_face_direction = RIGHT_FACING

        # ----------------------------------------------------------------------
        # SELECT APPROPRIATE ANIMATION
        # ----------------------------------------------------------------------
        
        # JUMPING: Player is moving upward (positive change_y)
        if self.change_y > 0:
            self.texture = self.jump_texture_pair[self.character_face_direction]
            return  # Exit early - no need to check other animations

        # FALLING: Player is moving downward (negative change_y)
        if self.change_y < 0:
            self.texture = self.fall_texture_pair[self.character_face_direction]
            return

        # IDLE: Player is not moving horizontally
        if self.change_x == 0:
            self.texture = self.idle_texture_pair[self.character_face_direction]
            return

        # WALKING: Player is moving horizontally
        # Cycle through walk animation frames
        self.cur_texture += 1  # Increment frame counter
        
        # Reset counter when we've gone through all frames
        # 7 * UPDATES_PER_FRAME gives us smooth animation timing
        if self.cur_texture > 7 * UPDATES_PER_FRAME:
            self.cur_texture = 0
        
        # Calculate which frame to display
        # Integer division gives us the frame index (0-7)
        frame = self.cur_texture // UPDATES_PER_FRAME
        
        # Set the texture to the appropriate walk frame and direction
        self.texture = self.walk_textures[frame][self.character_face_direction]


# ==============================================================================
# ENEMY CLASS
# ==============================================================================

class Enemy(arcade.Sprite):
    """
    Enemy sprite that patrols back and forth within defined boundaries.
    
    Enemies are obstacles that damage the player on contact. They move
    automatically between two x-coordinates, reversing direction when
    they reach either boundary.
    
    This creates a simple but effective AI pattern commonly used in
    platformer games (think Goombas in Super Mario Bros).
    
    Attributes:
        boundary_left (float): Leftmost x-coordinate the enemy can reach
        boundary_right (float): Rightmost x-coordinate the enemy can reach
        speed (float): Movement speed (positive = right, negative = left)
    """

    def __init__(self, scale, boundary_left, boundary_right, speed):
        """
        Initialize an enemy sprite with patrol boundaries.
        
        Parameters:
            scale (float): Size multiplier for the enemy sprite
            boundary_left (float): Left edge of patrol area (x-coordinate)
            boundary_right (float): Right edge of patrol area (x-coordinate)
            speed (float): Movement speed in pixels per frame
        """
        # Initialize parent Sprite class with zombie texture
        # Using Arcade's built-in zombie character image
        super().__init__(
            ":resources:images/animated_characters/zombie/zombie_idle.png",
            scale=scale
        )
        
        # Store patrol boundaries
        self.boundary_left = boundary_left
        self.boundary_right = boundary_right
        
        # Store movement speed (can be positive or negative for direction)
        self.speed = speed

    def update(self, delta_time=None, *args, **kwargs):
        """
        Update enemy position and handle boundary patrol logic.
        
        This method is called every frame by the game's update loop.
        It moves the enemy and reverses direction at boundaries.
        
        Parameters:
            delta_time: Time since last update (required by Arcade 3.x)
            *args, **kwargs: Additional arguments for compatibility
        """
        # Move enemy horizontally based on speed
        self.center_x += self.speed

        # Check if enemy has reached left boundary
        if self.left < self.boundary_left:
            # Reverse direction - make speed positive (move right)
            self.speed = abs(self.speed)
        
        # Check if enemy has reached right boundary
        elif self.right > self.boundary_right:
            # Reverse direction - make speed negative (move left)
            self.speed = -abs(self.speed)


# ==============================================================================
# MAIN GAME CLASS
# ==============================================================================

class PlatformerGame(arcade.Window):
    """
    Main game class that controls all game functionality.
    
    This class inherits from arcade.Window, which provides:
    - Window creation and management
    - Event handling (keyboard, mouse, etc.)
    - Game loop with update and draw cycles
    
    The game is organized around different "states" (menu, playing, etc.)
    which determine what is displayed and how input is handled.
    
    Class Responsibilities:
    1. Initialize and manage game window
    2. Handle game state transitions
    3. Load and manage game resources (maps, sounds)
    4. Process player input
    5. Update game logic (physics, collisions, scoring)
    6. Render all game graphics
    """

    def __init__(self):
        """
        Initialize the game window and all game variables.
        
        This method sets up:
        - The game window with specified dimensions
        - All instance variables to their initial values
        - Sound effects that persist throughout the game
        """
        # Initialize the parent Window class with our settings
        super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)

        # ----------------------------------------------------------------------
        # GAME STATE VARIABLES
        # ----------------------------------------------------------------------
        
        # Current game state - determines what's shown on screen
        self.game_state = GAME_STATE_MENU
        
        # Current difficulty setting
        self.difficulty = DIFFICULTY_NORMAL
        
        # Currently selected menu option (0=Start, 1=Difficulty, 2=Quit)
        self.menu_selection = 0

        # ----------------------------------------------------------------------
        # PLAYER VARIABLES
        # ----------------------------------------------------------------------
        
        self.player_sprite = None       # The player's sprite object
        self.player_health = 3          # Current health points
        self.max_health = 3             # Maximum health (varies by difficulty)
        self.score = 0                  # Player's current score
        self.coins_collected = 0        # Number of coins collected this game
        self.total_coins = 0            # Total coins available in current level

        # ----------------------------------------------------------------------
        # LEVEL VARIABLES
        # ----------------------------------------------------------------------
        
        self.level = 1                  # Current level number
        self.max_level = 2              # Total number of levels in game
        self.end_of_map = 0             # X-coordinate of level end
        self.reset_score = True         # Whether to reset score on setup

        # ----------------------------------------------------------------------
        # SPRITE MANAGEMENT VARIABLES
        # ----------------------------------------------------------------------
        
        self.tile_map = None            # The loaded Tiled map
        self.scene = None               # Scene object containing all sprites
        self.enemy_list = None          # SpriteList containing enemies

        # ----------------------------------------------------------------------
        # PHYSICS VARIABLES
        # ----------------------------------------------------------------------
        
        self.physics_engine = None      # Handles movement and collisions

        # ----------------------------------------------------------------------
        # CAMERA VARIABLES
        # ----------------------------------------------------------------------
        # Two cameras: one for the game world, one for the UI (HUD)
        
        self.camera = None              # World camera - follows player
        self.gui_camera = None          # GUI camera - stays fixed

        # ----------------------------------------------------------------------
        # SOUND EFFECTS
        # ----------------------------------------------------------------------
        # Sounds are loaded once in __init__ because they don't change
        # Loading them here instead of setup() prevents unnecessary reloading
        
        # Sound played when collecting a coin
        self.collect_coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        
        # Sound played when player jumps
        self.jump_sound = arcade.load_sound(":resources:sounds/jump1.wav")
        
        # Sound played when player dies
        self.gameover_sound = arcade.load_sound(":resources:sounds/gameover1.wav")
        
        # Sound played when player takes damage
        self.hit_sound = arcade.load_sound(":resources:sounds/hit1.wav")

        # ----------------------------------------------------------------------
        # INVINCIBILITY VARIABLES
        # ----------------------------------------------------------------------
        # After taking damage, player is briefly invincible to prevent
        # rapid repeated damage (a common game design pattern)
        
        self.invincible = False         # Is player currently invincible?
        self.invincible_timer = 0       # Time remaining for invincibility

        # Set window background color (sky blue)
        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

    def setup(self):
        """
        Set up or reset the game for playing.
        
        This method is called:
        - When starting a new game
        - When advancing to a new level
        - When restarting after game over
        
        It initializes/resets:
        - Player health and score (conditionally)
        - The tile map and scene
        - Player and enemy sprites
        - Physics engine
        - Cameras
        """
        # Get settings for current difficulty level
        diff_settings = DIFFICULTY_SETTINGS[self.difficulty]

        # ----------------------------------------------------------------------
        # RESET HEALTH AND SCORE (conditional)
        # ----------------------------------------------------------------------
        # Only reset if starting a new game, not when advancing levels
        
        if self.reset_score:
            self.max_health = diff_settings["health"]
            self.player_health = self.max_health
            self.score = 0
            self.coins_collected = 0
        self.reset_score = True  # Reset flag for next time

        # ----------------------------------------------------------------------
        # LOAD TILE MAP
        # ----------------------------------------------------------------------
        # Arcade supports Tiled map editor files (.json format)
        # The map contains multiple layers: platforms, coins, hazards, etc.
        
        # Layer options configure how each layer is processed
        layer_options = {
            "Platforms": {"use_spatial_hash": True},  # Optimize collision detection
            "Coins": {"use_spatial_hash": True},
        }

        # Load the map file for current level
        # f-string inserts the level number into the filename
        map_name = f":resources:tiled_maps/map2_level_{self.level}.json"
        self.tile_map = arcade.load_tilemap(
            map_name,
            scaling=TILE_SCALING,
            layer_options=layer_options,
        )

        # Create a Scene from the tile map
        # Scene manages drawing order and sprite organization
        self.scene = arcade.Scene.from_tilemap(self.tile_map)

        # ----------------------------------------------------------------------
        # COUNT TOTAL COINS
        # ----------------------------------------------------------------------
        # Used to display progress (coins collected / total coins)
        
        try:
            self.total_coins = len(self.scene["Coins"])
        except KeyError:
            # Map doesn't have a Coins layer
            self.total_coins = 0

        # ----------------------------------------------------------------------
        # CREATE PLAYER SPRITE
        # ----------------------------------------------------------------------
        
        # Add a sprite list for the player
        self.scene.add_sprite_list("Player")
        
        # Create player with our custom animated PlayerCharacter class
        self.player_sprite = PlayerCharacter()
        
        # Set starting position
        self.player_sprite.center_x = 128  # Near left side of map
        self.player_sprite.center_y = 128  # Above ground level
        
        # Add player to the scene
        self.scene.add_sprite("Player", self.player_sprite)

        # ----------------------------------------------------------------------
        # CREATE ENEMIES
        # ----------------------------------------------------------------------
        self.setup_enemies()

        # ----------------------------------------------------------------------
        # CREATE PHYSICS ENGINE
        # ----------------------------------------------------------------------
        # PhysicsEnginePlatformer handles:
        # - Gravity (pulling player down)
        # - Collision with platforms (player can stand on them)
        # - Jump detection (can only jump when on ground)
        
        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite,
            walls=self.scene["Platforms"],  # Sprites player can stand on
            gravity_constant=GRAVITY
        )

        # ----------------------------------------------------------------------
        # CREATE CAMERAS
        # ----------------------------------------------------------------------
        # Camera2D provides a view into the game world
        # We use two cameras:
        # 1. Main camera - follows player through the level
        # 2. GUI camera - stays fixed for displaying HUD
        
        try:
            self.camera = arcade.camera.Camera2D()
            self.gui_camera = arcade.camera.Camera2D()
        except AttributeError:
            # Fallback for older Arcade versions
            self.camera = arcade.Camera(WINDOW_WIDTH, WINDOW_HEIGHT)
            self.gui_camera = arcade.Camera(WINDOW_WIDTH, WINDOW_HEIGHT)

        # ----------------------------------------------------------------------
        # CALCULATE LEVEL BOUNDARIES
        # ----------------------------------------------------------------------
        # End of map is used to detect when player completes the level
        
        self.end_of_map = (self.tile_map.width * self.tile_map.tile_width) * self.tile_map.scaling

        # ----------------------------------------------------------------------
        # RESET INVINCIBILITY STATE
        # ----------------------------------------------------------------------
        self.invincible = False
        self.invincible_timer = 0

    def setup_enemies(self):
        """
        Create and position enemies for the current level.
        
        Each level has predefined enemy positions. Enemies patrol
        between specified boundaries, creating obstacles for the player.
        
        This is a BONUS FEATURE that adds challenge to the game.
        """
        # Create a new SpriteList to hold all enemies
        self.enemy_list = arcade.SpriteList()

        # Get enemy speed based on difficulty
        diff_settings = DIFFICULTY_SETTINGS[self.difficulty]
        enemy_speed = diff_settings["enemy_speed"]

        # ----------------------------------------------------------------------
        # ENEMY POSITION DATA
        # ----------------------------------------------------------------------
        # Format: (start_x, start_y, left_boundary, right_boundary)
        # Each tuple defines one enemy's starting position and patrol area
        
        enemy_positions = {
            1: [  # Level 1 enemies
                (400, 96, 300, 500),   # Enemy 1: patrols between x=300 and x=500
                (800, 96, 700, 900),   # Enemy 2: patrols between x=700 and x=900
            ],
            2: [  # Level 2 enemies (more enemies = harder)
                (500, 96, 400, 600),
                (900, 96, 800, 1000),
                (1300, 96, 1200, 1400),
            ],
        }

        # Get enemy positions for current level (empty list if level not found)
        positions = enemy_positions.get(self.level, [])

        # Create each enemy
        for pos in positions:
            enemy = Enemy(
                scale=ENEMY_SCALING,
                boundary_left=pos[2],
                boundary_right=pos[3],
                speed=enemy_speed
            )
            enemy.center_x = pos[0]  # Starting X position
            enemy.center_y = pos[1]  # Starting Y position
            self.enemy_list.append(enemy)

    # ==========================================================================
    # DRAWING METHODS
    # ==========================================================================
    # These methods handle rendering different game states to the screen

    def on_draw(self):
        """
        Render the screen. Called automatically by Arcade each frame.
        
        This method clears the screen and then calls the appropriate
        drawing method based on the current game state.
        """
        # Clear the screen to the background color
        # This must be called first to prevent visual artifacts
        self.clear()

        # Draw appropriate screen based on game state
        if self.game_state == GAME_STATE_MENU:
            self.draw_menu()
        elif self.game_state == GAME_STATE_PLAYING:
            self.draw_game()
        elif self.game_state == GAME_STATE_GAME_OVER:
            self.draw_game_over()
        elif self.game_state == GAME_STATE_WIN:
            self.draw_win_screen()

    def draw_menu(self):
        """
        Draw the main menu screen.
        
        Displays:
        - Game title
        - Menu options (Start, Difficulty, Quit)
        - Control instructions
        """
        # Draw game title
        arcade.draw_text(
            "PLATFORMER ADVENTURE",
            WINDOW_WIDTH / 2,           # Center horizontally
            WINDOW_HEIGHT / 2 + 150,    # Upper portion of screen
            arcade.color.WHITE,
            font_size=48,
            anchor_x="center",          # Center text on x coordinate
            anchor_y="center"
        )

        # Draw subtitle
        arcade.draw_text(
            "SCS3411 - Final Project",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 90,
            arcade.color.LIGHT_GRAY,
            font_size=24,
            anchor_x="center",
            anchor_y="center"
        )

        # ----------------------------------------------------------------------
        # DRAW MENU OPTIONS
        # ----------------------------------------------------------------------
        menu_options = [
            "START GAME",
            f"DIFFICULTY: {DIFFICULTY_SETTINGS[self.difficulty]['name']}",
            "QUIT"
        ]

        # Draw each menu option
        for i, option in enumerate(menu_options):
            # Highlight selected option in yellow
            color = arcade.color.YELLOW if i == self.menu_selection else arcade.color.WHITE
            
            arcade.draw_text(
                option,
                WINDOW_WIDTH / 2,
                WINDOW_HEIGHT / 2 - 20 - (i * 50),  # Stack options vertically
                color,
                font_size=28,
                anchor_x="center",
                anchor_y="center"
            )

        # Draw control instructions at bottom of screen
        arcade.draw_text(
            "Use UP/DOWN to select, ENTER to confirm",
            WINDOW_WIDTH / 2,
            100,
            arcade.color.LIGHT_GRAY,
            font_size=18,
            anchor_x="center",
            anchor_y="center"
        )

        arcade.draw_text(
            "Controls: Arrow Keys or WASD to move, UP/W to jump",
            WINDOW_WIDTH / 2,
            60,
            arcade.color.LIGHT_GRAY,
            font_size=16,
            anchor_x="center",
            anchor_y="center"
        )

    def draw_game(self):
        """
        Draw the main gameplay screen.
        
        This method:
        1. Uses the world camera to draw the game world
        2. Switches to GUI camera to draw the HUD
        3. Handles player flashing during invincibility
        """
        # ----------------------------------------------------------------------
        # DRAW GAME WORLD
        # ----------------------------------------------------------------------
        
        # Activate world camera - this allows the view to follow the player
        self.camera.use()

        # Draw all sprites in the scene (platforms, coins, player, etc.)
        self.scene.draw()

        # Draw enemies (not part of scene, managed separately)
        self.enemy_list.draw()

        # ----------------------------------------------------------------------
        # DRAW HUD (Heads-Up Display)
        # ----------------------------------------------------------------------
        
        # Switch to GUI camera - this stays fixed regardless of player position
        self.gui_camera.use()

        # Draw semi-transparent background for HUD readability
        try:
            arcade.draw_rectangle_filled(
                100, WINDOW_HEIGHT - 60, 180, 110, arcade.color.BLACK_OLIVE
            )
        except AttributeError:
            # Fallback for newer Arcade versions
            arcade.draw_lrbt_rectangle_filled(
                left=10, right=190,
                top=WINDOW_HEIGHT - 5, bottom=WINDOW_HEIGHT - 115,
                color=arcade.color.BLACK_OLIVE
            )

        # Draw HUD text elements
        arcade.draw_text(f"Score: {self.score}", 10, WINDOW_HEIGHT - 30, 
                        arcade.color.WHITE, 16)
        arcade.draw_text(f"Health: {self.player_health}/{self.max_health}", 10, 
                        WINDOW_HEIGHT - 55, arcade.color.WHITE, 16)
        arcade.draw_text(f"Level: {self.level}", 10, WINDOW_HEIGHT - 80, 
                        arcade.color.WHITE, 16)
        arcade.draw_text(f"Coins: {self.coins_collected}/{self.total_coins}", 10, 
                        WINDOW_HEIGHT - 105, arcade.color.WHITE, 14)

        # ----------------------------------------------------------------------
        # INVINCIBILITY VISUAL EFFECT
        # ----------------------------------------------------------------------
        # Flash the player sprite by alternating transparency
        # This provides visual feedback that the player is invincible
        
        if self.invincible and int(self.invincible_timer * 10) % 2 == 0:
            self.player_sprite.alpha = 128  # Semi-transparent
        else:
            self.player_sprite.alpha = 255  # Fully visible

    def draw_game_over(self):
        """
        Draw the game over screen.
        
        Displays:
        - "GAME OVER" text
        - Final score
        - Instructions to return to menu
        """
        # Draw dark overlay
        try:
            arcade.draw_rectangle_filled(
                WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2,
                WINDOW_WIDTH, WINDOW_HEIGHT,
                (0, 0, 0, 200)  # Semi-transparent black (RGBA)
            )
        except AttributeError:
            arcade.draw_lrbt_rectangle_filled(
                left=0, right=WINDOW_WIDTH,
                top=WINDOW_HEIGHT, bottom=0,
                color=(0, 0, 0, 200)
            )

        # Draw "GAME OVER" text in red
        arcade.draw_text(
            "GAME OVER",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + 50,
            arcade.color.RED,
            font_size=64,
            anchor_x="center",
            anchor_y="center"
        )

        # Display final score
        arcade.draw_text(
            f"Final Score: {self.score}",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 20,
            arcade.color.WHITE,
            font_size=28,
            anchor_x="center",
            anchor_y="center"
        )

        # Instructions
        arcade.draw_text(
            "Press ENTER to return to menu",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 80,
            arcade.color.LIGHT_GRAY,
            font_size=20,
            anchor_x="center",
            anchor_y="center"
        )

    def draw_win_screen(self):
        """
        Draw the victory screen when player completes all levels.
        
        Displays:
        - "YOU WIN!" text
        - Final score
        - Total coins collected
        - Instructions to return to menu
        """
        # Draw dark overlay
        try:
            arcade.draw_rectangle_filled(
                WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2,
                WINDOW_WIDTH, WINDOW_HEIGHT,
                (0, 0, 0, 200)
            )
        except AttributeError:
            arcade.draw_lrbt_rectangle_filled(
                left=0, right=WINDOW_WIDTH,
                top=WINDOW_HEIGHT, bottom=0,
                color=(0, 0, 0, 200)
            )

        # Victory text in gold
        arcade.draw_text(
            "YOU WIN!",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 + 50,
            arcade.color.GOLD,
            font_size=64,
            anchor_x="center",
            anchor_y="center"
        )

        # Final score
        arcade.draw_text(
            f"Final Score: {self.score}",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 20,
            arcade.color.WHITE,
            font_size=28,
            anchor_x="center",
            anchor_y="center"
        )

        # Coins collected
        arcade.draw_text(
            f"Coins Collected: {self.coins_collected}",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 60,
            arcade.color.YELLOW,
            font_size=22,
            anchor_x="center",
            anchor_y="center"
        )

        # Instructions
        arcade.draw_text(
            "Press ENTER to return to menu",
            WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2 - 120,
            arcade.color.LIGHT_GRAY,
            font_size=20,
            anchor_x="center",
            anchor_y="center"
        )

    # ==========================================================================
    # UPDATE METHOD
    # ==========================================================================

    def on_update(self, delta_time):
        """
        Game logic update. Called automatically by Arcade each frame.
        
        This method handles all game logic including:
        - Physics updates (movement, gravity)
        - Animation updates
        - Collision detection (coins, hazards, enemies)
        - Health and scoring
        - Level completion
        - Camera positioning
        
        Parameters:
            delta_time (float): Time in seconds since the last update
        """
        # Only update game logic when in PLAYING state
        if self.game_state != GAME_STATE_PLAYING:
            return

        # ----------------------------------------------------------------------
        # PHYSICS UPDATE
        # ----------------------------------------------------------------------
        # Update physics engine - handles gravity and platform collisions
        self.physics_engine.update()

        # ----------------------------------------------------------------------
        # ANIMATION UPDATE
        # ----------------------------------------------------------------------
        # Update player animation based on movement
        self.player_sprite.update_animation(delta_time)

        # Update enemy positions (patrol movement)
        self.enemy_list.update()

        # ----------------------------------------------------------------------
        # INVINCIBILITY TIMER UPDATE
        # ----------------------------------------------------------------------
        if self.invincible:
            self.invincible_timer -= delta_time
            if self.invincible_timer <= 0:
                self.invincible = False

        # ----------------------------------------------------------------------
        # COIN COLLISION DETECTION
        # ----------------------------------------------------------------------
        # Check if player is touching any coins
        try:
            coin_hit_list = arcade.check_for_collision_with_list(
                self.player_sprite, self.scene["Coins"]
            )
            # Process each collected coin
            for coin in coin_hit_list:
                coin.remove_from_sprite_lists()  # Remove coin from game
                arcade.play_sound(self.collect_coin_sound)  # Play sound effect
                self.score += 75  # Add points
                self.coins_collected += 1  # Increment counter
        except KeyError:
            pass  # No Coins layer in this map

        # ----------------------------------------------------------------------
        # HAZARD COLLISION DETECTION
        # ----------------------------------------------------------------------
        # Check if player is touching hazards (lava, spikes, etc.)
        try:
            if arcade.check_for_collision_with_list(
                self.player_sprite, self.scene["Don't Touch"]
            ):
                self.take_damage(1)
        except KeyError:
            pass  # No hazards layer in this map

        # ----------------------------------------------------------------------
        # ENEMY COLLISION DETECTION (BONUS FEATURE)
        # ----------------------------------------------------------------------
        # Check if player is touching any enemies
        if not self.invincible:  # Can only take damage if not invincible
            enemy_hit = arcade.check_for_collision_with_list(
                self.player_sprite, self.enemy_list
            )
            if enemy_hit:
                diff_settings = DIFFICULTY_SETTINGS[self.difficulty]
                self.take_damage(diff_settings["enemy_damage"])

        # ----------------------------------------------------------------------
        # CHECK DEATH CONDITION
        # ----------------------------------------------------------------------
        if self.player_health <= 0:
            arcade.play_sound(self.gameover_sound)
            self.game_state = GAME_STATE_GAME_OVER
            return

        # ----------------------------------------------------------------------
        # CHECK FALL OFF MAP
        # ----------------------------------------------------------------------
        # If player falls below the map, take damage and reset position
        if self.player_sprite.center_y < -100:
            self.take_damage(1)
            self.player_sprite.center_x = 128
            self.player_sprite.center_y = 128

        # ----------------------------------------------------------------------
        # CHECK LEVEL COMPLETION
        # ----------------------------------------------------------------------
        # Player reaches the right edge of the map
        if self.player_sprite.center_x >= self.end_of_map:
            if self.level >= self.max_level:
                # Completed final level - player wins!
                self.game_state = GAME_STATE_WIN
            else:
                # Advance to next level
                self.level += 1
                self.reset_score = False  # Keep score between levels
                self.setup()

        # ----------------------------------------------------------------------
        # UPDATE CAMERA POSITION
        # ----------------------------------------------------------------------
        # Center camera on player to follow them through the level
        try:
            self.camera.position = self.player_sprite.position
        except AttributeError:
            # Fallback for older Arcade versions
            screen_center_x = self.player_sprite.center_x - (WINDOW_WIDTH / 2)
            screen_center_y = self.player_sprite.center_y - (WINDOW_HEIGHT / 2)
            if screen_center_x < 0:
                screen_center_x = 0
            if screen_center_y < 0:
                screen_center_y = 0
            self.camera.move_to((screen_center_x, screen_center_y))

    def take_damage(self, amount):
        """
        Handle player taking damage.
        
        This method:
        - Reduces player health
        - Plays hit sound effect
        - Activates invincibility period
        
        Parameters:
            amount (int): Amount of damage to deal
        """
        # Only take damage if not currently invincible
        if not self.invincible:
            self.player_health -= amount
            arcade.play_sound(self.hit_sound)
            
            # Activate invincibility to prevent rapid damage
            self.invincible = True
            self.invincible_timer = 1.5  # 1.5 seconds of invincibility

    # ==========================================================================
    # INPUT HANDLING METHODS
    # ==========================================================================

    def on_key_press(self, key, modifiers):
        """
        Handle key press events.
        
        This method is called automatically when any key is pressed.
        It routes input to the appropriate handler based on game state.
        
        Parameters:
            key: The key that was pressed (arcade.key constant)
            modifiers: Any modifier keys held (Shift, Ctrl, etc.)
        """
        if self.game_state == GAME_STATE_MENU:
            self.handle_menu_input(key)
        elif self.game_state == GAME_STATE_PLAYING:
            self.handle_game_input(key)
        elif self.game_state in (GAME_STATE_GAME_OVER, GAME_STATE_WIN):
            # Return to menu when pressing ENTER
            if key == arcade.key.ENTER:
                self.game_state = GAME_STATE_MENU
                self.level = 1
                self.reset_score = True

    def handle_menu_input(self, key):
        """
        Handle keyboard input on the menu screen.
        
        Parameters:
            key: The key that was pressed
        """
        # Navigate menu up
        if key in (arcade.key.UP, arcade.key.W):
            self.menu_selection = (self.menu_selection - 1) % 3
        
        # Navigate menu down
        elif key in (arcade.key.DOWN, arcade.key.S):
            self.menu_selection = (self.menu_selection + 1) % 3
        
        # Select menu option
        elif key == arcade.key.ENTER:
            if self.menu_selection == 0:
                # Start Game
                self.level = 1
                self.reset_score = True
                self.setup()
                self.game_state = GAME_STATE_PLAYING
            elif self.menu_selection == 1:
                # Cycle Difficulty (Easy -> Normal -> Hard -> Easy...)
                self.difficulty = (self.difficulty + 1) % 3
            elif self.menu_selection == 2:
                # Quit Game
                arcade.exit()

    def handle_game_input(self, key):
        """
        Handle keyboard input during gameplay.
        
        Parameters:
            key: The key that was pressed
        """
        # Jump (UP or W)
        if key in (arcade.key.UP, arcade.key.W):
            # can_jump() returns True only when player is on the ground
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = PLAYER_JUMP_SPEED
                arcade.play_sound(self.jump_sound)

        # Move Left (LEFT or A)
        if key in (arcade.key.LEFT, arcade.key.A):
            self.player_sprite.change_x = -PLAYER_MOVEMENT_SPEED

        # Move Right (RIGHT or D)
        if key in (arcade.key.RIGHT, arcade.key.D):
            self.player_sprite.change_x = PLAYER_MOVEMENT_SPEED

        # Return to Menu (ESC)
        if key == arcade.key.ESCAPE:
            self.game_state = GAME_STATE_MENU

    def on_key_release(self, key, modifiers):
        """
        Handle key release events.
        
        This stops horizontal movement when movement keys are released.
        
        Parameters:
            key: The key that was released
            modifiers: Any modifier keys held
        """
        # Only process during gameplay
        if self.game_state != GAME_STATE_PLAYING:
            return

        # Stop moving left when LEFT or A is released
        if key in (arcade.key.LEFT, arcade.key.A):
            self.player_sprite.change_x = 0
        
        # Stop moving right when RIGHT or D is released
        elif key in (arcade.key.RIGHT, arcade.key.D):
            self.player_sprite.change_x = 0


# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================

def main():
    """
    Main entry point for the game.
    
    This function:
    1. Creates the game window
    2. Calls setup to initialize the game
    3. Starts the Arcade game loop
    
    The game loop handles:
    - Calling on_update() for game logic
    - Calling on_draw() for rendering
    - Processing input events
    """
    # Create the game window
    window = PlatformerGame()
    
    # Initialize the game
    window.setup()
    
    # Start the Arcade game loop
    # This runs until the window is closed
    arcade.run()


# This check ensures the game only runs when this file is executed directly
# (not when imported as a module)
if __name__ == "__main__":
    main()
