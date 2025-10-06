import pygame
import random
import sys
import time

pygame.init()
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Catch the Ball Extended")

WHITE = (255, 255, 255)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 200, 0)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)

basket_default_width = 60
basket_width = basket_default_width
basket_height = 20
basket_x = WIDTH // 2 - basket_width // 2
basket_y = HEIGHT - 40
basket_speed = 8

ball_radius = 15
score = 0
font = pygame.font.Font(None, 36)

# Powerup states
powerup_active = False
powerup_time = 0
powerup_type = None

magnet_active = False
magnet_time = 0

# Ball init
balls = [{'x': random.randint(ball_radius, WIDTH-ball_radius), 'y': 0, 'speed': 5}]

def spawn_powerup():
    types = ['big', 'magnet']
    typ = random.choice(types)
    return {'type': typ, 'x': random.randint(30, WIDTH-30), 'y': random.randint(50, HEIGHT-100), 'active': True}

powerup = None

clock = pygame.time.Clock()
running = True
game_over = False

def reset_game():
    global balls, score, basket_width, basket_x, powerup, powerup_active, powerup_type, magnet_active
    balls = [{'x': random.randint(ball_radius, WIDTH-ball_radius), 'y': 0, 'speed': 5}]
    score = 0
    basket_width = basket_default_width
    basket_x = WIDTH // 2 - basket_width // 2
    powerup = None
    powerup_active = False
    powerup_type = None
    magnet_active = False

while True:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            game_over = False
            reset_game()

    if not game_over:
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and basket_x > 0:
            basket_x -= basket_speed
        if keys[pygame.K_RIGHT] and basket_x < WIDTH - basket_width:
            basket_x += basket_speed
        if keys[pygame.K_ESCAPE]:
            pygame.quit()
            sys.exit()

        # Powerup spawn logic
        if score > 0 and score % 5 == 0 and not powerup_active and (powerup is None or not powerup['active']):
            powerup = spawn_powerup()

        # Draw powerup
        if powerup and powerup['active']:
            color = YELLOW if powerup['type'] == 'big' else GREEN
            pygame.draw.rect(screen, color, (powerup['x'], powerup['y'], 20, 20))

        # Magnet effect
        if magnet_active:
            # Attract balls towards basket_x center
            for ball in balls:
                if abs(ball['x'] - (basket_x + basket_width // 2)) > 3:
                    ball['x'] += (basket_x + basket_width // 2 - ball['x']) // 20

        # Draw basket
        pygame.draw.rect(screen, BLUE, (basket_x, basket_y, basket_width, basket_height))

        # Ball logic + draw
        for ball in balls:
            ball['y'] += ball['speed']
            pygame.draw.circle(screen, RED, (int(ball['x']), int(ball['y'])), ball_radius)

            # Ball catch detection
            if (basket_y <= ball['y'] + ball_radius <= basket_y + basket_height and
                basket_x <= ball['x'] <= basket_x + basket_width):
                score += 1
                # Add new ball after every score
                balls.append({'x': random.randint(ball_radius, WIDTH-ball_radius), 'y': 0, 'speed': random.randint(4, 7)})
                # Reset this ball
                ball['y'] = 0
                ball['x'] = random.randint(ball_radius, WIDTH-ball_radius)
                ball['speed'] = random.randint(4, 7)

            # Ball missed: trigger game over
            if ball['y'] > HEIGHT:
                game_over = True

        # Powerup collision
        if powerup and powerup['active']:
            if (basket_x < powerup['x'] + 20 and basket_x + basket_width > powerup['x'] and
                basket_y < powerup['y'] + 20 and basket_y + basket_height > powerup['y']):
                powerup_active = True
                powerup_time = pygame.time.get_ticks()
                powerup_type = powerup['type']
                powerup['active'] = False
                if powerup_type == 'big':
                    basket_width = 120
                elif powerup_type == 'magnet':
                    magnet_active = True
                    magnet_time = pygame.time.get_ticks()

        # Powerup timer (5 seconds)
        if powerup_active and pygame.time.get_ticks() - powerup_time > 5000:
            powerup_active = False
            basket_width = basket_default_width
            powerup_type = None
        if magnet_active and pygame.time.get_ticks() - magnet_time > 5000:
            magnet_active = False

        # Display score and effects
        score_text = font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_text, (10, 10))

        # Powerup info
        if powerup_active and powerup_type == 'big':
            effect_text = font.render("Big Catcher!", True, YELLOW)
            screen.blit(effect_text, (10, 50))
        if magnet_active:
            effect_text = font.render("Magnet!", True, GREEN)
            screen.blit(effect_text, (10, 80))
    else:
        # Game over screen
        over_text = font.render("Game Over!", True, RED)
        restart_text = font.render("Press SPACE to restart", True, BLACK)
        screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 40))
        screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 10))

    pygame.display.flip()
    clock.tick(60)
