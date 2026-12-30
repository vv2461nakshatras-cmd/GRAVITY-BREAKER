
import pygame
import serial
import time
import sys
import random
import math

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH = 1000
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GRAVITY BREAKER")

clock = pygame.time.Clock()

# Colors
BLACK = (5, 5, 20)
WHITE = (255, 255, 255)
BLUE = (50, 150, 255)
CYAN = (0, 255, 255)
RED = (255, 60, 60)
YELLOW = (255, 220, 50)
GREEN = (50, 255, 100)

# Fonts
font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 20)
title_font = pygame.font.SysFont("Arial", 50, bold=True)

# Connect Arduino
arduino = serial.Serial('COM22', 115200, timeout=0.01)
time.sleep(2)

print("GRAVITY BREAKER: MOTION CONTROLLER CONNECTED")

roll = 0.0
pitch = 0.0

# Spaceship settings
ship_x = WIDTH // 2
ship_y = HEIGHT // 2

ship_speed = 0.05
roll_sensitivity = 0.05
pitch_sensitivity = 0.1
deadzone = 3
ship_radius = 20

# Game settings
score = 0
health = 3
game_over = False

# Shield settings
shield_active = False
shield_start = 0
shield_duration = 2000
shield_cooldown = 5000
last_shield_time = -shield_cooldown

# Asteroid settings
asteroids = []

def create_asteroid():
    return {
        "x": random.randint(30, WIDTH - 30),
        "y": random.randint(-150, -30),
        "radius": random.randint(18, 35),
        "speed": random.randint(3, 6)
    }

for i in range(8):
    asteroids.append(create_asteroid())

# Stars
stars = []

for i in range(100):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 3)
    ])

# Draw spaceship
def draw_ship(x, y):
    points = [
        (int(x), int(y - 25)),
        (int(x - 20), int(y + 20)),
        (int(x), int(y + 10)),
        (int(x + 20), int(y + 20))
    ]

    pygame.draw.polygon(screen, BLUE, points)
    pygame.draw.polygon(screen, CYAN, points, 2)

# Draw shield
def draw_shield(x, y):
    pygame.draw.circle(
        screen,
        CYAN,
        (int(x), int(y)),
        38,
        3
    )

# Draw asteroid
def draw_asteroid(asteroid):
    x = int(asteroid["x"])
    y = int(asteroid["y"])
    r = asteroid["radius"]

    pygame.draw.circle(screen, (110, 110, 120), (x, y), r)
    pygame.draw.circle(screen, (170, 170, 180), (x - 7, y - 5), 5)
    pygame.draw.circle(screen, (70, 70, 80), (x + 8, y + 7), 7)

# Restart game
def restart_game():
    global ship_x, ship_y, score, health
    global game_over, shield_active, shield_start
    global last_shield_time, asteroids

    ship_x = WIDTH // 2
    ship_y = HEIGHT // 2

    score = 0
    health = 3
    game_over = False

    shield_active = False
    shield_start = 0
    last_shield_time = -shield_cooldown

    asteroids = [create_asteroid() for i in range(8)]

# Game loop
running = True

while running:

    screen.fill(BLACK)
    current_time = pygame.time.get_ticks()

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            # Activate shield
            if event.key == pygame.K_SPACE and not game_over:

                if current_time - last_shield_time >= shield_cooldown:
                    shield_active = True
                    shield_start = current_time
                    last_shield_time = current_time

            # Restart
            if event.key == pygame.K_r and game_over:
                restart_game()

    # Read Arduino
    if not game_over:

        try:
            while arduino.in_waiting:
                data = arduino.readline().decode('utf-8').strip()
                values = data.split(',')

                if len(values) == 2:
                    roll = float(values[0])
                    pitch = float(values[1])

        except (ValueError, UnicodeDecodeError):
            pass

        # Motion control
        if abs(roll) > deadzone:
            ship_x -= roll * roll_sensitivity

        if abs(pitch) > deadzone:
            ship_y += pitch * pitch_sensitivity

        # Screen boundaries
        ship_x = max(40, min(WIDTH - 40, ship_x))
        ship_y = max(40, min(HEIGHT - 40, ship_y))

        # Shield duration
        if shield_active:
            if current_time - shield_start >= shield_duration:
                shield_active = False

        # Move asteroids
        for asteroid in asteroids:

            asteroid["y"] += asteroid["speed"]

            # Asteroid leaves screen
            if asteroid["y"] > HEIGHT + asteroid["radius"]:
                score += 10
                asteroids.remove(asteroid)
                asteroids.append(create_asteroid())
                break

            # Collision detection
            distance = math.hypot(
                ship_x - asteroid["x"],
                ship_y - asteroid["y"]
            )

            if distance < ship_radius + asteroid["radius"]:

                if shield_active:
                    asteroids.remove(asteroid)
                    asteroids.append(create_asteroid())
                    score += 5
                    break

                else:
                    health -= 1
                    asteroids.remove(asteroid)
                    asteroids.append(create_asteroid())
                    break

        if health <= 0:
            game_over = True

    # Draw stars
    for star in stars:

        pygame.draw.circle(
            screen,
            WHITE,
            (star[0], star[1]),
            star[2]
        )

        star[1] += star[2]

        if star[1] > HEIGHT:
            star[1] = 0
            star[0] = random.randint(0, WIDTH)

    # Draw asteroids
    if not game_over:
        for asteroid in asteroids:
            draw_asteroid(asteroid)

    # Draw spaceship and shield
    draw_ship(ship_x, ship_y)

    if shield_active and not game_over:
        draw_shield(ship_x, ship_y)

    # Display title
    title = title_font.render("GRAVITY BREAKER", True, CYAN)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))

    # Score and health
    score_text = font.render(f"Score: {score}", True, WHITE)
    health_text = font.render(f"Lives: {health}", True, RED)

    screen.blit(score_text, (20, 90))
    screen.blit(health_text, (20, 125))

    # Shield status
    if shield_active:
        shield_text = font.render("SHIELD ACTIVE!", True, CYAN)

    elif current_time - last_shield_time >= shield_cooldown:
        shield_text = font.render("SHIELD READY - SPACE", True, GREEN)

    else:
        remaining = math.ceil(
            (shield_cooldown - (current_time - last_shield_time)) / 1000
        )

        shield_text = font.render(
            f"Shield cooldown: {remaining}s", True, YELLOW
        )

    screen.blit(shield_text, (WIDTH - 300, 90))

    # Sensor values
    sensor_text = small_font.render(
        f"Roll: {roll:.1f} | Pitch: {pitch:.1f}",
        True,
        WHITE
    )

    screen.blit(sensor_text, (20, HEIGHT - 35))

    # Game over
    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        failed_text = title_font.render(
            "MISSION FAILED!", True, RED
        )

        restart_text = font.render(
            "Press R to restart", True, WHITE
        )

        final_score = font.render(
            f"Final Score: {score}", True, YELLOW
        )

        screen.blit(
            failed_text,
            (WIDTH // 2 - failed_text.get_width() // 2, 270)
        )

        screen.blit(
            final_score,
            (WIDTH // 2 - final_score.get_width() // 2, 350)
        )

        screen.blit(
            restart_text,
            (WIDTH // 2 - restart_text.get_width() // 2, 410)
        )

    pygame.display.flip()
    clock.tick(60)

# Close everything
arduino.close()
pygame.quit()
sys.exit()






