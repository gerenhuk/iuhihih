import pygame
import random
import time

pygame.init()

# --- Налаштування ---
WIDTH, HEIGHT = 900, 500
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Angry Birds: Свині в будівлях")
clock = pygame.time.Clock()

# --- Кольори ---
WHITE = (255, 255, 255)
RED = (220, 20, 60)
GREEN = (0, 200, 0)
PINK = (255, 182, 193)
GRAY = (100, 100, 100)
BROWN = (139, 69, 19)
BLUE = (135, 206, 250)
BLACK = (0, 0, 0)

font = pygame.font.SysFont("Arial", 28)

# --- Класи ---
class Bird:
    def __init__(self, x, y):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.radius = 15
        self.color = RED
        self.vel_x = 0
        self.vel_y = 0
        self.flying = False

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

    def launch(self, dx, dy):
        self.vel_x = -dx / 6
        self.vel_y = -dy / 6
        self.flying = True

    def update(self):
        if self.flying:
            self.x += self.vel_x
            self.y += self.vel_y
            self.vel_y += 0.5
            if self.y > HEIGHT - self.radius - 40:
                self.reset()

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.vel_x = 0
        self.vel_y = 0
        self.flying = False

class BuildingBlock:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 60, 60)
        self.color = GRAY
        self.pig_alive = True

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)
        if self.pig_alive:
            pygame.draw.rect(screen, GREEN, (self.rect.x + 15, self.rect.y + 15, 30, 30))
        else:
            pygame.draw.rect(screen, PINK, (self.rect.x + 15, self.rect.y + 15, 30, 30))


# --- Ігрові об’єкти ---
slingshot_pos = (180, HEIGHT // 2 + 50)
bird = Bird(slingshot_pos[0], slingshot_pos[1])

# спавн свиней рандомно
buildings = []
for _ in range(5):
    x = random.randint(500, 800)
    y = random.randint(HEIGHT - 200, HEIGHT - 80)
    buildings.append(BuildingBlock(x, y))

dragging = False
win = False
last_shot_time = 0  # час останнього пострілу

# --- Основний цикл ---
running = True
while running:
    clock.tick(FPS)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and not bird.flying:
            if (bird.x - event.pos[0])**2 + (bird.y - event.pos[1])**2 < bird.radius**2:
                dragging = True

        if event.type == pygame.MOUSEBUTTONUP and dragging:
            current_time = time.time()
            if current_time - last_shot_time >= 1:  # затримка 1 секунда
                mx, my = event.pos
                dx = mx - slingshot_pos[0]
                dy = my - slingshot_pos[1]
                bird.launch(dx, dy)
                last_shot_time = current_time
            dragging = False

    # оновлення пташки
    if bird.flying:
        bird.update()

        # перевірка зіткнення з будівлями
        for block in buildings[:]:
            if (bird.x + bird.radius > block.rect.left and
                bird.x - bird.radius < block.rect.right and
                bird.y + bird.radius > block.rect.top and
                bird.y - bird.radius < block.rect.bottom):
                if block.pig_alive:
                    block.pig_alive = False
                buildings.remove(block)  # блок зникає
                bird.reset()

        if not buildings:
            win = True

    # малювання
    screen.fill(BLUE)
    pygame.draw.rect(screen, BROWN, (0, HEIGHT - 40, WIDTH, 40))

    pygame.draw.line(screen, BLACK, (slingshot_pos[0] - 20, slingshot_pos[1]),
                    (slingshot_pos[0] + 20, slingshot_pos[1]), 5)

    if dragging:
        mx, my = pygame.mouse.get_pos()
        pygame.draw.line(screen, BLACK, (bird.x, bird.y), (mx, my), 2)

    bird.draw()
    for block in buildings:
        block.draw()

    if win:
        text = font.render("🎉 Ви виграли! 🎉", True, WHITE)
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 20))

    pygame.display.flip()

pygame.quit()
