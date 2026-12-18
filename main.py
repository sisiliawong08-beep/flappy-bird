import pygame
import random
import os
import sys
from collections import deque

# ==========================================
# 1. INITIALIZE PYGAME
# ==========================================

pygame.init()

WIDTH = 800
HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Food Bird - Pixel Adventure")

clock = pygame.time.Clock()

# ==========================================
# 2. COLORS
# ==========================================

WHITE = (255, 255, 255)
BLACK = (20, 30, 40)
GOLD = (255, 215, 60)
CYAN = (90, 220, 255)
GREEN = (65, 180, 65)

SKY_TOP = (65, 165, 235)
SKY_BOTTOM = (175, 225, 250)

# ==========================================
# 3. FONTS
# ==========================================

font_name = pygame.font.match_font("dejavusans")

if font_name is None:
    font_name = pygame.font.match_font("arial")

if font_name is None:
    font_name = pygame.font.get_default_font()

font = pygame.font.Font(font_name, 22)
small_font = pygame.font.Font(font_name, 17)
title_font = pygame.font.Font(font_name, 48)
subtitle_font = pygame.font.Font(font_name, 20)
heading_font = pygame.font.Font(font_name, 25)
instruction_font = pygame.font.Font(font_name, 19)
button_font = pygame.font.Font(font_name, 19)

title_font.set_bold(True)
heading_font.set_bold(True)
button_font.set_bold(True)

# ==========================================
# 4. ASSET FOLDER
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")


# ==========================================
# 5. REMOVE WHITE BACKGROUND
# ==========================================

def remove_white_background(image):

    width, height = image.get_size()

    queue = deque()
    visited = set()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))

    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:

        x, y = queue.popleft()

        if (x, y) in visited:
            continue

        visited.add((x, y))

        color = image.get_at((x, y))

        if color.r >= 240 and color.g >= 240 and color.b >= 240:

            image.set_at((x, y), (255, 255, 255, 0))

            neighbors = [
                (x + 1, y),
                (x - 1, y),
                (x, y + 1),
                (x, y - 1)
            ]

            for nx, ny in neighbors:

                if (
                    0 <= nx < width
                    and 0 <= ny < height
                    and (nx, ny) not in visited
                ):
                    queue.append((nx, ny))

    return image


# ==========================================
# 6. LOAD SPRITES
# ==========================================

def load_sprite(filename, target_size, remove_white=False):

    path = os.path.join(ASSET_DIR, filename)

    if not os.path.exists(path):
        raise FileNotFoundError(
            f"Image not found: {path}"
        )

    image = pygame.image.load(path).convert_alpha()

    if remove_white:
        image = remove_white_background(image)

    bounds = image.get_bounding_rect()

    if bounds.width > 0 and bounds.height > 0:
        image = image.subsurface(bounds).copy()

    original_width, original_height = image.get_size()

    max_width, max_height = target_size

    scale = min(
        max_width / original_width,
        max_height / original_height
    )

    new_size = (
        max(1, int(original_width * scale)),
        max(1, int(original_height * scale))
    )

    image = pygame.transform.scale(image, new_size)

    canvas = pygame.Surface(
        target_size,
        pygame.SRCALPHA
    )

    canvas.blit(
        image,
        (
            (max_width - new_size[0]) // 2,
            (max_height - new_size[1]) // 2
        )
    )

    return canvas


# ==========================================
# 7. LOAD BIRD SPRITES
# ==========================================

bird_sprites = [

    load_sprite(
        "bird.jpeg",
        (64, 64),
        remove_white=True
    ),

    load_sprite(
        "bird_2.png",
        (64, 64)
    )
]


# ==========================================
# 8. LOAD FOOD SPRITES
# ==========================================

food_sprites = {

    "apple": load_sprite("apple.png", (48, 48)),

    "banana": load_sprite("banana.png", (48, 48)),

    "grapes": load_sprite("grapes.png", (48, 48)),

    "broccoli": load_sprite(
        "broccoli.png" if os.path.exists(
            os.path.join(ASSET_DIR, "broccoli.png")
        ) else "brocoli.png",
        (48, 48)
    )
}


# ==========================================
# 9. GAME SETTINGS
# ==========================================

BIRD_X = 150
BIRD_Y = 280

bird_y = BIRD_Y
bird_velocity = 0

gravity = 0.35

PIPE_WIDTH = 75
PIPE_GAP = 190
PIPE_SPEED = 3

FOOD_PIPE_SEPARATION = 35
FOOD_VERTICAL_MARGIN = 70

# Shield settings
SHIELD_SIZE = 42
SHIELD_SPAWN_CHANCE = 0.35
SHIELD_PIPE_SEPARATION = 110

pipes = []
foods = []
shields = []

food_effects = {
    "apple": -6,
    "banana": 6,
    "grapes": -3,
    "broccoli": 3
}

score = 0
high_score = 0

spawn_timer = 0
animation_timer = 0
background_scroll = 0

started = False
game_over = False
paused = False

# Player can carry one shield at a time
shield_active = False


# ==========================================
# 10. DRAW SKY
# ==========================================

def draw_sky():

    for y in range(HEIGHT):

        ratio = y / HEIGHT

        r = int(
            SKY_TOP[0] +
            (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio
        )

        g = int(
            SKY_TOP[1] +
            (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio
        )

        b = int(
            SKY_TOP[2] +
            (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio
        )

        pygame.draw.line(
            screen,
            (r, g, b),
            (0, y),
            (WIDTH, y)
        )


# ==========================================
# 11. DRAW CLOUDS
# ==========================================

def draw_cloud(x, y, scale=1):

    pygame.draw.circle(
        screen, WHITE,
        (int(x), int(y)),
        int(20 * scale)
    )

    pygame.draw.circle(
        screen, WHITE,
        (int(x + 25 * scale), int(y - 8 * scale)),
        int(25 * scale)
    )

    pygame.draw.circle(
        screen, WHITE,
        (int(x + 55 * scale), int(y)),
        int(20 * scale)
    )

    pygame.draw.rect(
        screen, WHITE,
        (
            int(x - 5 * scale),
            int(y),
            int(65 * scale),
            int(15 * scale)
        )
    )


def draw_clouds():

    for i in range(5):

        x = (
            i * 210 - background_scroll * 0.35
        ) % (WIDTH + 150)

        y = 75 + (i % 3) * 65

        draw_cloud(x, y, 0.8)


# ==========================================
# 12. DRAW MOUNTAINS
# ==========================================

def draw_mountains():

    pygame.draw.polygon(
        screen,
        (125, 185, 205),
        [
            (0, 380),
            (130, 220),
            (260, 380),
            (390, 245),
            (560, 390),
            (700, 250),
            (850, 390),
            (850, 600),
            (0, 600)
        ]
    )

    pygame.draw.polygon(
        screen,
        (230, 245, 245),
        [
            (130, 220),
            (100, 258),
            (135, 250),
            (155, 260)
        ]
    )


# ==========================================
# 13. DRAW HILLS
# ==========================================

def draw_hills():

    pygame.draw.ellipse(
        screen,
        (100, 185, 105),
        (-120, 340, 600, 300)
    )

    pygame.draw.ellipse(
        screen,
        (75, 165, 85),
        (300, 355, 650, 300)
    )

    pygame.draw.ellipse(
        screen,
        (135, 205, 100),
        (-180, 420, 650, 250)
    )


# ==========================================
# 14. DRAW GROUND
# ==========================================

def draw_ground():

    pygame.draw.rect(
        screen,
        (90, 190, 70),
        (0, HEIGHT - 45, WIDTH, 45)
    )

    pygame.draw.rect(
        screen,
        (145, 100, 55),
        (0, HEIGHT - 15, WIDTH, 15)
    )

    for i in range(35):

        x = (
            i * 27 - background_scroll * 2
        ) % WIDTH

        pygame.draw.line(
            screen,
            (45, 140, 50),
            (int(x), HEIGHT - 45),
            (int(x - 4), HEIGHT - 53),
            2
        )


# ==========================================
# 15. DRAW BACKGROUND
# ==========================================

def draw_background():

    draw_sky()
    draw_clouds()
    draw_mountains()
    draw_hills()
    draw_ground()


# ==========================================
# 16. DRAW PIPES
# ==========================================

def draw_single_pipe(x, y, width, height, is_top):

    if height <= 0:
        return

    pygame.draw.rect(
        screen,
        (35, 145, 55),
        (x, y, width, height)
    )

    pygame.draw.rect(
        screen,
        (20, 95, 40),
        (x + width - 12, y, 12, height)
    )

    pygame.draw.rect(
        screen,
        (100, 215, 95),
        (x + 9, y, 8, height)
    )

    pygame.draw.line(
        screen,
        (145, 235, 125),
        (x + 22, y),
        (x + 22, y + height),
        2
    )

    for detail_y in range(
        int(y + 35),
        int(y + height),
        65
    ):

        pygame.draw.line(
            screen,
            (45, 125, 50),
            (x + 25, detail_y),
            (x + width - 17, detail_y),
            2
        )

    if is_top:
        cap_y = y + height - 20
    else:
        cap_y = y

    pygame.draw.rect(
        screen,
        (25, 115, 45),
        (x - 7, cap_y, width + 14, 22)
    )

    pygame.draw.rect(
        screen,
        (80, 190, 75),
        (x - 4, cap_y + 3, width + 8, 5)
    )

    pygame.draw.line(
        screen,
        (15, 75, 30),
        (x - 6, cap_y + 20),
        (x + width + 6, cap_y + 20),
        3
    )


def draw_pipes():

    for pipe in pipes:

        x = int(pipe["x"])

        draw_single_pipe(
            x, 0,
            PIPE_WIDTH,
            pipe["top"],
            True
        )

        draw_single_pipe(
            x,
            pipe["bottom"],
            PIPE_WIDTH,
            HEIGHT - pipe["bottom"] - 45,
            False
        )


# ==========================================
# 17. DRAW BIRD
# ==========================================

def draw_bird():

    global animation_timer

    animation_timer += 1

    frame = (animation_timer // 10) % 2

    sprite = bird_sprites[frame]

    screen.blit(
        sprite,
        (BIRD_X, int(bird_y))
    )

    # Shield glow around bird
    if shield_active:

        pygame.draw.circle(
            screen,
            CYAN,
            (BIRD_X + 32, int(bird_y) + 32),
            39,
            3
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (BIRD_X + 32, int(bird_y) + 32),
            35,
            1
        )


# ==========================================
# 18. DRAW FOOD
# ==========================================

def draw_food():

    for food in foods:

        sprite = food_sprites[food["type"]]

        screen.blit(
            sprite,
            (int(food["x"]), int(food["y"]))
        )


# ==========================================
# 19. DRAW SHIELD POWER-UP
# ==========================================

def draw_shield_icon(x, y, size):

    x = int(x)
    y = int(y)

    # Shield shape
    points = [
        (x + size // 2, y),
        (x + size - 3, y + 9),
        (x + size - 7, y + size - 12),
        (x + size // 2, y + size),
        (x + 7, y + size - 12),
        (x + 3, y + 9)
    ]

    pygame.draw.polygon(
        screen,
        (30, 130, 210),
        points
    )

    pygame.draw.polygon(
        screen,
        CYAN,
        points,
        3
    )

    # Shield symbol
    pygame.draw.line(
        screen,
        WHITE,
        (x + size // 2, y + 9),
        (x + size // 2, y + size - 12),
        3
    )

    pygame.draw.line(
        screen,
        WHITE,
        (x + 11, y + 16),
        (x + size - 11, y + 16),
        3
    )


def draw_shields():

    for shield in shields:

        draw_shield_icon(
            shield["x"],
            shield["y"],
            SHIELD_SIZE
        )


# ==========================================
# 20. DRAW SCORE AND SHIELD STATUS
# ==========================================

def draw_score():

    screen.blit(
        font.render(f"SCORE: {score}", True, BLACK),
        (22, 22)
    )

    screen.blit(
        font.render(f"BEST: {high_score}", True, BLACK),
        (22, 57)
    )

    screen.blit(
        font.render(f"SCORE: {score}", True, WHITE),
        (20, 20)
    )

    screen.blit(
        font.render(f"BEST: {high_score}", True, WHITE),
        (20, 55)
    )

    # Shield indicator
    if shield_active:

        draw_shield_icon(20, 95, 32)

        shield_text = small_font.render(
            "SHIELD ACTIVE",
            True,
            WHITE
        )

        screen.blit(
            shield_text,
            (60, 102)
        )


# ==========================================
# 21. CREATE PIPE
# ==========================================

def create_pipe():

    gap_y = random.randint(210, 390)

    pipe_top = gap_y - PIPE_GAP // 2
    pipe_bottom = gap_y + PIPE_GAP // 2

    pipes.append({

        "x": WIDTH,
        "top": pipe_top,
        "bottom": pipe_bottom,
        "passed": False,
        "shield_broken": False
    })

    create_food()

    # Random shield spawn
    if random.random() < SHIELD_SPAWN_CHANCE:

        create_shield()


# ==========================================
# 22. CREATE FOOD
# ==========================================

def create_food():

    food_type = random.choice(
        list(food_sprites.keys())
    )

    sprite = food_sprites[food_type]

    food_height = sprite.get_height()

    min_y = FOOD_VERTICAL_MARGIN

    max_y = (
        HEIGHT - 45
        - food_height
        - FOOD_VERTICAL_MARGIN
    )

    food_y = random.randint(min_y, max_y)

    food_x = (
        WIDTH
        + PIPE_WIDTH
        + FOOD_PIPE_SEPARATION
    )

    foods.append({

        "x": food_x,
        "y": food_y,
        "type": food_type
    })


# ==========================================
# 23. CREATE SHIELD
# ==========================================

def create_shield():

    shield_y = random.randint(
        FOOD_VERTICAL_MARGIN,
        HEIGHT - 45 - SHIELD_SIZE - FOOD_VERTICAL_MARGIN
    )

    # Shield appears after the food position
    shield_x = (
        WIDTH
        + PIPE_WIDTH
        + SHIELD_PIPE_SEPARATION
    )

    shields.append({

        "x": shield_x,
        "y": shield_y
    })


# ==========================================
# 24. INSTRUCTIONS SCREEN
# ==========================================

def draw_instructions():

    panel_width = 740
    panel_height = 570

    panel_x = (WIDTH - panel_width) // 2
    panel_y = 15

    panel = pygame.Surface(
        (panel_width, panel_height),
        pygame.SRCALPHA
    )

    panel.fill((10, 25, 40, 230))

    screen.blit(panel, (panel_x, panel_y))

    pygame.draw.rect(
        screen,
        (130, 200, 220),
        (panel_x, panel_y, panel_width, panel_height),
        2,
        border_radius=20
    )

    title = title_font.render(
        "FOOD BIRD",
        True,
        (255, 225, 90)
    )

    screen.blit(
        title,
        (WIDTH // 2 - title.get_width() // 2, 45)
    )

    subtitle = subtitle_font.render(
        "A Flying and Food Collecting Adventure!",
        True,
        (220, 235, 245)
    )

    screen.blit(
        subtitle,
        (WIDTH // 2 - subtitle.get_width() // 2, 105)
    )

    pygame.draw.line(
        screen,
        (100, 145, 165),
        (100, 145),
        (700, 145),
        2
    )

    heading = heading_font.render(
        "HOW TO PLAY",
        True,
        (255, 220, 90)
    )

    screen.blit(heading, (125, 165))

    gameplay_instructions = [
        "SPACE  -  Fly upward",
        "ESC    -  Pause the game",
        "Avoid the green pipes!",
        "Collect food to change your movement.",
        "Collect a shield to survive one pipe collision."
    ]

    y = 205

    for instruction in gameplay_instructions:

        text = instruction_font.render(
            instruction,
            True,
            WHITE
        )

        screen.blit(text, (130, y))

        y += 30

    pygame.draw.line(
        screen,
        (100, 145, 165),
        (100, 360),
        (700, 360),
        2
    )

    food_heading = heading_font.render(
        "FOOD EFFECTS",
        True,
        (255, 220, 90)
    )

    screen.blit(food_heading, (125, 375))

    food_instructions = [

        ("APPLE", "Strong upward boost", (255, 100, 100)),

        ("GRAPES", "Small upward boost", (205, 130, 255)),

        ("BANANA", "Strong downward boost", (255, 220, 80)),

        ("BROCCOLI", "Small downward boost", (120, 230, 120))
    ]

    y = 410

    for food_name, effect, color in food_instructions:

        name_text = instruction_font.render(
            food_name,
            True,
            color
        )

        effect_text = instruction_font.render(
            "- " + effect,
            True,
            WHITE
        )

        screen.blit(name_text, (135, y))
        screen.blit(effect_text, (275, y))

        y += 25

    button = pygame.Rect(
        WIDTH // 2 - 125,
        545,
        250,
        42
    )

    pygame.draw.rect(
        screen,
        (65, 175, 85),
        button,
        border_radius=12
    )

    pygame.draw.rect(
        screen,
        (160, 240, 145),
        button,
        2,
        border_radius=12
    )

    button_text = button_font.render(
        "PRESS SPACE TO PLAY",
        True,
        WHITE
    )

    screen.blit(
        button_text,
        (
            button.centerx - button_text.get_width() // 2,
            button.centery - button_text.get_height() // 2
        )
    )


# ==========================================
# 25. PAUSE MENU
# ==========================================

def draw_pause_menu():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((5, 15, 30, 210))

    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(
        180, 100, 440, 400
    )

    pygame.draw.rect(
        screen,
        (20, 40, 60),
        panel,
        border_radius=20
    )

    pygame.draw.rect(
        screen,
        CYAN,
        panel,
        3,
        border_radius=20
    )

    title = title_font.render(
        "PAUSED",
        True,
        GOLD
    )

    screen.blit(
        title,
        (
            WIDTH // 2 - title.get_width() // 2,
            145
        )
    )

    score_text = font.render(
        f"YOUR SCORE: {score}",
        True,
        WHITE
    )

    screen.blit(
        score_text,
        (
            WIDTH // 2 - score_text.get_width() // 2,
            230
        )
    )

    options = [
        ("P", "RESUME GAME"),
        ("R", "RESTART GAME"),
        ("Q", "QUIT GAME")
    ]

    y = 300

    for key, label in options:

        option = button_font.render(
            f"[ {key} ]   {label}",
            True,
            WHITE
        )

        screen.blit(
            option,
            (
                WIDTH // 2 - option.get_width() // 2,
                y
            )
        )

        y += 45

    hint = small_font.render(
        "Press ESC to resume",
        True,
        CYAN
    )

    screen.blit(
        hint,
        (
            WIDTH // 2 - hint.get_width() // 2,
            455
        )
    )


# ==========================================
# 26. GAME OVER SCREEN
# ==========================================

def draw_game_over():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((10, 20, 30, 190))

    screen.blit(overlay, (0, 0))

    title = title_font.render(
        "GAME OVER!",
        True,
        (255, 100, 90)
    )

    final_score = heading_font.render(
        f"YOUR SCORE: {score}",
        True,
        WHITE
    )

    best_score = font.render(
        f"BEST SCORE: {high_score}",
        True,
        GOLD
    )

    restart = font.render(
        "PRESS R TO RESTART",
        True,
        WHITE
    )

    screen.blit(
        title,
        (
            WIDTH // 2 - title.get_width() // 2,
            190
        )
    )

    screen.blit(
        final_score,
        (
            WIDTH // 2 - final_score.get_width() // 2,
            275
        )
    )

    screen.blit(
        best_score,
        (
            WIDTH // 2 - best_score.get_width() // 2,
            320
        )
    )

    screen.blit(
        restart,
        (
            WIDTH // 2 - restart.get_width() // 2,
            385
        )
    )


# ==========================================
# 27. RESET GAME
# ==========================================

def reset_game():

    global bird_y
    global bird_velocity
    global pipes
    global foods
    global shields
    global score
    global spawn_timer
    global animation_timer
    global game_over
    global started
    global paused
    global background_scroll
    global shield_active

    bird_y = BIRD_Y
    bird_velocity = 0

    pipes = []
    foods = []
    shields = []

    score = 0

    spawn_timer = 0
    animation_timer = 0
    background_scroll = 0

    game_over = False
    started = False
    paused = False

    shield_active = False


# ==========================================
# 28. CREATE FIRST PIPE
# ==========================================

create_pipe()


# ==========================================
# 29. MAIN GAME LOOP
# ==========================================

running = True

while running:

    clock.tick(FPS)

    # --------------------------------------
    # HANDLE EVENTS
    # --------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            # PAUSE / RESUME
            if event.key == pygame.K_ESCAPE:

                if started and not game_over:

                    paused = not paused

            # PAUSE MENU CONTROLS
            if paused:

                if event.key == pygame.K_p:

                    paused = False

                elif event.key == pygame.K_r:

                    reset_game()
                    create_pipe()

                elif event.key == pygame.K_q:

                    running = False

            # GAMEPLAY CONTROLS
            elif not paused:

                if event.key == pygame.K_SPACE:

                    if not game_over:

                        started = True
                        bird_velocity = -4.5

                if event.key == pygame.K_r and game_over:

                    reset_game()
                    create_pipe()

    if not running:
        break

    # ======================================
    # UPDATE GAME
    # ======================================

    if started and not game_over and not paused:

        # GRAVITY

        bird_velocity += gravity
        bird_y += bird_velocity

        # BACKGROUND

        background_scroll += 1

        # BIRD COLLISION AREA

        bird_rect = bird_sprites[0].get_rect(
            topleft=(BIRD_X, int(bird_y))
        )

        bird_rect.inflate_ip(-10, -10)

        # ----------------------------------
        # SPAWN PIPES
        # ----------------------------------

        spawn_timer += 1

        if spawn_timer > 110:

            create_pipe()
            spawn_timer = 0

        # ----------------------------------
        # MOVE PIPES
        # ----------------------------------

        for pipe in pipes:

            pipe["x"] -= PIPE_SPEED

            top_rect = pygame.Rect(
                pipe["x"],
                0,
                PIPE_WIDTH,
                pipe["top"]
            )

            bottom_rect = pygame.Rect(
                pipe["x"],
                pipe["bottom"],
                PIPE_WIDTH,
                HEIGHT - pipe["bottom"]
            )

            collision = (
                bird_rect.colliderect(top_rect)
                or bird_rect.colliderect(bottom_rect)
            )

            if collision and not pipe["shield_broken"]:

                if shield_active:

                    # Consume shield to survive this pipe pair
                    shield_active = False

                    pipe["shield_broken"] = True

                else:

                    game_over = True

            # SCORE

            if (
                not pipe["passed"]
                and pipe["x"] + PIPE_WIDTH < BIRD_X
            ):

                score += 1
                pipe["passed"] = True

        # REMOVE OLD PIPES

        pipes = [
            pipe for pipe in pipes
            if pipe["x"] > -PIPE_WIDTH - 20
        ]

        # ----------------------------------
        # MOVE AND COLLECT FOOD
        # ----------------------------------

        for food in foods[:]:

            food["x"] -= PIPE_SPEED

            sprite = food_sprites[food["type"]]

            food_rect = sprite.get_rect(
                topleft=(
                    int(food["x"]),
                    int(food["y"])
                )
            )

            if bird_rect.colliderect(food_rect):

                bird_velocity = food_effects[food["type"]]

                score += 2

                foods.remove(food)

        foods = [
            food for food in foods
            if food["x"] > -60
        ]

        # ----------------------------------
        # MOVE AND COLLECT SHIELD
        # ----------------------------------

        for shield in shields[:]:

            shield["x"] -= PIPE_SPEED

            shield_rect = pygame.Rect(
                int(shield["x"]),
                int(shield["y"]),
                SHIELD_SIZE,
                SHIELD_SIZE
            )

            if bird_rect.colliderect(shield_rect):

                # Collect shield
                shield_active = True

                # Small bonus for collecting shield
                score += 3

                shields.remove(shield)

        shields = [
            shield for shield in shields
            if shield["x"] > -SHIELD_SIZE
        ]

        # ----------------------------------
        # CHECK SCREEN BOUNDARIES
        # ----------------------------------

        bird_height = bird_sprites[0].get_height()

        if (
            bird_y < 0
            or bird_y + bird_height > HEIGHT - 45
        ):

            game_over = True

        # HIGH SCORE

        high_score = max(high_score, score)

    # ======================================
    # DRAW GAME
    # ======================================

    draw_background()

    draw_pipes()

    draw_food()

    draw_shields()

    draw_bird()

    draw_score()

    # --------------------------------------
    # INSTRUCTIONS
    # --------------------------------------

    if not started and not game_over:

        draw_instructions()

    # --------------------------------------
    # PAUSE MENU
    # --------------------------------------

    if paused:

        draw_pause_menu()

    # --------------------------------------
    # GAME OVER
    # --------------------------------------

    if game_over:

        draw_game_over()

    pygame.display.flip()


# ==========================================
# 30. CLOSE GAME
# ==========================================

pygame.quit()
sys.exit()