# Save as: snake.py
# Requires: pygame (pip install pygame)
import pygame
import sys
import random
from pathlib import Path

# ========== Config ==========
WINDOW_WIDTH = 640
WINDOW_HEIGHT = 480
CELL_SIZE = 20
assert WINDOW_WIDTH % CELL_SIZE == 0 and WINDOW_HEIGHT % CELL_SIZE == 0
CELL_WIDTH = WINDOW_WIDTH // CELL_SIZE
CELL_HEIGHT = WINDOW_HEIGHT // CELL_SIZE

FPS_START = 8
FPS_INCREASE = 0.5  # increase in FPS per food
MAX_FPS = 25

HIGH_SCORE_FILE = Path("highscore.txt")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_GRAY = (40, 40, 40)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
YELLOW = (230, 200, 0)
CYAN = (0, 180, 180)

# ========== Utilities ==========
def load_high_score():
    try:
        return int(HIGH_SCORE_FILE.read_text().strip())
    except Exception:
        return 0

def save_high_score(score):
    try:
        HIGH_SCORE_FILE.write_text(str(score))
    except Exception:
        pass

# ========== Game Classes ==========
class Snake:
    def __init__(self):
        mid_x = CELL_WIDTH // 2
        mid_y = CELL_HEIGHT // 2
        self.segments = [(mid_x, mid_y), (mid_x - 1, mid_y), (mid_x - 2, mid_y)]
        self.direction = (1, 0)  # moving right initially
        self.grow_pending = 0

    def head(self):
        return self.segments[0]

    def move(self):
        dx, dy = self.direction
        head_x, head_y = self.head()
        new_head = (head_x + dx, head_y + dy)
        self.segments.insert(0, new_head)
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.segments.pop()

    def grow(self, amount=1):
        self.grow_pending += amount

    def set_direction(self, new_dir):
        # Prevent reversing directly
        dx, dy = new_dir
        cur_dx, cur_dy = self.direction
        if (dx == -cur_dx and dx != 0) or (dy == -cur_dy and dy != 0):
            return
        self.direction = new_dir

    def collides_with_self(self):
        return self.head() in self.segments[1:]

    def collides_with_wall(self):
        x, y = self.head()
        return not (0 <= x < CELL_WIDTH and 0 <= y < CELL_HEIGHT)

class Food:
    def __init__(self, snake_segments):
        self.position = self._random_position(snake_segments)

    def _random_position(self, snake_segments):
        choices = [(x, y) for x in range(CELL_WIDTH) for y in range(CELL_HEIGHT)
                   if (x, y) not in snake_segments]
        return random.choice(choices) if choices else None

    def respawn(self, snake_segments):
        self.position = self._random_position(snake_segments)

# ========== Main ==========
def draw_grid(surface):
    for x in range(0, WINDOW_WIDTH, CELL_SIZE):
        pygame.draw.line(surface, DARK_GRAY, (x, 0), (x, WINDOW_HEIGHT))
    for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, DARK_GRAY, (0, y), (WINDOW_WIDTH, y))

def draw_rect(surface, color, cell):
    x, y = cell
    rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(surface, color, rect)

def show_text_center(surface, text, size, color, y_offset=0):
    font = pygame.font.SysFont(None, size)
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + y_offset))
    surface.blit(surf, rect)

def run_game():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()

    high_score = load_high_score()

    while True:
        # Start screen
        screen.fill(BLACK)
        show_text_center(screen, "SNAKE", 72, GREEN, y_offset=-60)
        show_text_center(screen, "Press ENTER to start", 28, WHITE, y_offset=10)
        show_text_center(screen, "Arrows / WASD to move • P to pause • Esc to quit", 20, CYAN, y_offset=60)
        pygame.display.flip()

        waiting = True
        while waiting:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_RETURN or ev.key == pygame.K_KP_ENTER:
                        waiting = False
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
            clock.tick(15)

        # Initialize game state
        snake = Snake()
        food = Food(snake.segments)
        score = 0
        fps = FPS_START
        paused = False

        # Game loop
        running = True
        while running:
            # Event handling
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key in (pygame.K_UP, pygame.K_w):
                        snake.set_direction((0, -1))
                    elif ev.key in (pygame.K_DOWN, pygame.K_s):
                        snake.set_direction((0, 1))
                    elif ev.key in (pygame.K_LEFT, pygame.K_a):
                        snake.set_direction((-1, 0))
                    elif ev.key in (pygame.K_RIGHT, pygame.K_d):
                        snake.set_direction((1, 0))
                    elif ev.key == pygame.K_p:
                        paused = not paused
                    elif ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()

            if not paused:
                snake.move()

                # Check for collisions
                if snake.collides_with_wall() or snake.collides_with_self():
                    running = False
                    break

                # Eat food?
                if snake.head() == food.position:
                    score += 1
                    snake.grow(1)
                    food.respawn(snake.segments)
                    fps = min(MAX_FPS, fps + FPS_INCREASE)

                # If food couldn't spawn (snake filled grid), player wins — treat as game over
                if food.position is None:
                    running = False
                    break

            # Drawing
            screen.fill(BLACK)
            draw_grid(screen)

            # Draw food
            if food.position:
                draw_rect(screen, RED, food.position)

            # Draw snake
            for i, seg in enumerate(snake.segments):
                color = YELLOW if i == 0 else GREEN
                draw_rect(screen, color, seg)

            # HUD
            font = pygame.font.SysFont(None, 24)
            score_surf = font.render(f"Score: {score}", True, WHITE)
            hs_surf = font.render(f"High Score: {high_score}", True, WHITE)
            pause_surf = font.render("PAUSED" if paused else "", True, CYAN)
            screen.blit(score_surf, (8, 6))
            screen.blit(hs_surf, (8, 28))
            screen.blit(pause_surf, (WINDOW_WIDTH - 80, 6))

            pygame.display.flip()
            clock.tick(fps)

        # Game Over
        if score > high_score:
            high_score = score
            save_high_score(high_score)

        # Game over screen
        screen.fill(BLACK)
        show_text_center(screen, "GAME OVER", 64, RED, y_offset=-40)
        show_text_center(screen, f"Score: {score}   High Score: {high_score}", 28, WHITE, y_offset=20)
        show_text_center(screen, "Press ENTER to play again or ESC to quit", 22, CYAN, y_offset=70)
        pygame.display.flip()

        waiting = True
        while waiting:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        waiting = False
                    elif ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
            clock.tick(10)

if __name__ == "__main__":
    run_game()
