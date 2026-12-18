
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 400
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird Game")

# Colors
SKY = (113, 197, 207)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 50)
ORANGE = (255, 140, 0)
GREEN = (70, 190, 70)
DARK_GREEN = (40, 140, 40)
BLACK = (0, 0, 0)

# Clock and fonts
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30, bold=True)
small_font = pygame.font.SysFont("Arial", 18)

# Bird settings
bird_x = 80
bird_y = HEIGHT // 2
bird_radius = 15
bird_velocity = 0
gravity = 0.45
jump_strength = -8

# Pipe settings
pipe_width = 65
pipe_gap = 160
pipe_speed = 3
pipes = []

# Ground settings
ground_height = 60
ground_x = 0

# Cloud settings
clouds = [
    [50, 100],
    [220, 170],
    [350, 80]
]

# Game variables
score = 0
game_over = False
started = False


def create_pipe():
    """Generate pipes at random heights."""
    gap_y = random.randint(180, 420)

    return {
        "x": WIDTH,
        "top": gap_y - pipe_gap // 2,
        "bottom": gap_y + pipe_gap // 2,
        "scored": False
    }


def draw_bird():
    """Draw the bird."""
    pygame.draw.circle(
        screen, YELLOW,
        (bird_x, int(bird_y)), bird_radius
    )

    # Eye
    pygame.draw.circle(
        screen, WHITE,
        (bird_x + 6, int(bird_y) - 5), 5
    )

    pygame.draw.circle(
        screen, BLACK,
        (bird_x + 8, int(bird_y) - 5), 2
    )

    # Beak
    pygame.draw.polygon(
        screen, ORANGE,
        [
            (bird_x + 12, int(bird_y)),
            (bird_x + 25, int(bird_y) + 4),
            (bird_x + 12, int(bird_y) + 8)
        ]
    )


def draw_pipes():
    """Draw all obstacles."""
    for pipe in pipes:
        pygame.draw.rect(
            screen, GREEN,
            (pipe["x"], 0, pipe_width, pipe["top"])
        )

        pygame.draw.rect(
            screen, DARK_GREEN,
            (pipe["x"] - 5, pipe["top"] - 20,
             pipe_width + 10, 20)
        )

        pygame.draw.rect(
            screen, GREEN,
            (pipe["x"], pipe["bottom"],
             pipe_width, HEIGHT - pipe["bottom"])
        )

        pygame.draw.rect(
            screen, DARK_GREEN,
            (pipe["x"] - 5, pipe["bottom"],
             pipe_width + 10, 20)
        )


def draw_background():
    """Draw scrolling sky and clouds."""
    screen.fill(SKY)

    for cloud in clouds:
        x, y = cloud

        pygame.draw.circle(screen, WHITE, (int(x), y), 18)
        pygame.draw.circle(screen, WHITE, (int(x + 20), y - 8), 20)
        pygame.draw.circle(screen, WHITE, (int(x + 40), y), 18)


def draw_ground():
    """Draw moving ground."""
    global ground_x

    pygame.draw.rect(
        screen, (210, 180, 100),
        (0, HEIGHT - ground_height, WIDTH, ground_height)
    )

    pygame.draw.line(
        screen, GREEN,
        (0, HEIGHT - ground_height),
        (WIDTH, HEIGHT - ground_height), 6
    )

    # Scrolling ground pattern
    for x in range(-20, WIDTH + 20, 40):
        position = (x + ground_x) % WIDTH

        pygame.draw.line(
            screen, (160, 120, 60),
            (position, HEIGHT - 25),
            (position + 15, HEIGHT - 25), 3
        )


def check_collision():
    """Check bird collision with pipes and screen boundaries."""
    bird_rect = pygame.Rect(
        bird_x - bird_radius,
        int(bird_y) - bird_radius,
        bird_radius * 2,
        bird_radius * 2
    )

    if bird_y - bird_radius <= 0:
        return True

    if bird_y + bird_radius >= HEIGHT - ground_height:
        return True

    for pipe in pipes:
        top_rect = pygame.Rect(
            pipe["x"], 0, pipe_width, pipe["top"]
        )

        bottom_rect = pygame.Rect(
            pipe["x"], pipe["bottom"],
            pipe_width, HEIGHT - pipe["bottom"]
        )

        if bird_rect.colliderect(top_rect):
            return True

        if bird_rect.colliderect(bottom_rect):
            return True

    return False


def reset_game():
    """Reset all game variables."""
    global bird_y, bird_velocity, pipes
    global score, game_over, started, ground_x

    bird_y = HEIGHT // 2
    bird_velocity = 0
    pipes = []
    score = 0
    game_over = False
    started = False
    ground_x = 0


def draw_text(text, size, color, x, y):
    """Display text on screen."""
    text_surface = pygame.font.SysFont(
        "Arial", size, bold=True
    ).render(text, True, color)

    text_rect = text_surface.get_rect(
        center=(x, y)
    )

    screen.blit(text_surface, text_rect)


# Main game loop
running = True

while running:

    clock.tick(60)

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_SPACE:

                if game_over:
                    reset_game()
                else:
                    started = True
                    bird_velocity = jump_strength

        if event.type == pygame.MOUSEBUTTONDOWN:

            if game_over:
                reset_game()
            else:
                started = True
                bird_velocity = jump_strength

    # Draw background
    draw_background()

    if started and not game_over:

        # Apply gravity
        bird_velocity += gravity
        bird_y += bird_velocity

        # Move clouds
        for cloud in clouds:
            cloud[0] -= 1

            if cloud[0] < -50:
                cloud[0] = WIDTH + 30

        # Move ground
        ground_x -= pipe_speed

        if ground_x <= -40:
            ground_x = 0

        # Generate pipes
        if len(pipes) == 0 or pipes[-1]["x"] < WIDTH - 200:
            pipes.append(create_pipe())

        # Move pipes
        for pipe in pipes:
            pipe["x"] -= pipe_speed

            # Update score
            if not pipe["scored"] and pipe["x"] + pipe_width < bird_x:
                score += 1
                pipe["scored"] = True

        # Remove pipes outside screen
        pipes = [
            pipe for pipe in pipes
            if pipe["x"] > -pipe_width - 10
        ]

        # Check collisions
        if check_collision():
            game_over = True

    # Draw game elements
    draw_pipes()
    draw_ground()
    draw_bird()

    # Display score
    draw_text(str(score), 40, WHITE, WIDTH // 2, 50)

    # Start instructions
    if not started and not game_over:
        draw_text(
            "FLAPPY BIRD", 30, WHITE,
            WIDTH // 2, 220
        )

        draw_text(
            "Press SPACE or CLICK to fly",
            17, WHITE, WIDTH // 2, 270
        )

    # Game over screen
    if game_over:
        draw_text(
            "GAME OVER", 35, (255, 50, 50),
            WIDTH // 2, 240
        )

        draw_text(
            "Score: " + str(score),
            25, WHITE, WIDTH // 2, 290
        )

        draw_text(
            "Press SPACE or CLICK to restart",
            17, WHITE, WIDTH // 2, 340
        )

    pygame.display.update()

# Close pygame
pygame.quit()
sys.exit()
