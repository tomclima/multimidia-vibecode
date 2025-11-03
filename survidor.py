import pygame
import random
import math
import sys
pygame.init()

# --- Settings ---
WIDTH, HEIGHT = 800, 600
PLAYER_SPEED = 4
ENEMY_SPEED = 1.5
SPAWN_INTERVAL = 1000  # ms
ATTACK_INTERVAL = 1000 # ms
PLAYER_RADIUS = 15
ENEMY_RADIUS = 10
ATTACK_RADIUS = 100
START_HEALTH = 100

# --- Setup ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
pygame.display.set_caption("Mini Vampire Survivors")

font = pygame.font.SysFont(None, 24)

# --- Entities ---
class Player:
    def __init__(self):
        self.x, self.y = WIDTH//2, HEIGHT//2
        self.health = START_HEALTH
        self.xp = 0
        self.level = 1

    def move(self, keys):
        dx = dy = 0
        if keys[pygame.K_w]: dy -= 1
        if keys[pygame.K_s]: dy += 1
        if keys[pygame.K_a]: dx -= 1
        if keys[pygame.K_d]: dx += 1
        if dx or dy:
            norm = math.sqrt(dx**2 + dy**2)
            self.x += PLAYER_SPEED * dx / norm
            self.y += PLAYER_SPEED * dy / norm
        self.x = max(0, min(WIDTH, self.x))
        self.y = max(0, min(HEIGHT, self.y))

    def attack(self, enemies):
        killed = []
        for e in enemies:
            dist = math.hypot(self.x - e.x, self.y - e.y)
            if dist < ATTACK_RADIUS:
                e.health -= 10
                if e.health <= 0:
                    killed.append(e)
                    self.xp += 10
        return killed

    def maybe_level_up(self):
        if self.xp >= self.level * 50:
            self.xp = 0
            self.level += 1
            self.health = min(self.health + 20, START_HEALTH)
            print(f"Level up! -> {self.level}")

class Enemy:
    def __init__(self):
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            self.x, self.y = random.randint(0, WIDTH), 0
        elif side == "bottom":
            self.x, self.y = random.randint(0, WIDTH), HEIGHT
        elif side == "left":
            self.x, self.y = 0, random.randint(0, HEIGHT)
        else:
            self.x, self.y = WIDTH, random.randint(0, HEIGHT)
        self.health = 20

    def move_toward(self, px, py):
        dx, dy = px - self.x, py - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            self.x += ENEMY_SPEED * dx / dist
            self.y += ENEMY_SPEED * dy / dist

# --- Game loop ---
player = Player()
enemies = []
last_spawn = pygame.time.get_ticks()
last_attack = pygame.time.get_ticks()

running = True
while running:
    dt = clock.tick(60)
    now = pygame.time.get_ticks()
    keys = pygame.key.get_pressed()

    # --- Input ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT or keys[pygame.K_ESCAPE]:
            pygame.quit()
            sys.exit()

    # --- Logic ---
    player.move(keys)

    for e in enemies:
        e.move_toward(player.x, player.y)
        if math.hypot(player.x - e.x, player.y - e.y) < PLAYER_RADIUS + ENEMY_RADIUS:
            player.health -= 1  # contact damage

    # spawn enemies
    if now - last_spawn > SPAWN_INTERVAL:
        enemies.append(Enemy())
        last_spawn = now

    # player auto attack
    if now - last_attack > ATTACK_INTERVAL:
        killed = player.attack(enemies)
        for e in killed:
            enemies.remove(e)
        player.maybe_level_up()
        last_attack = now

    # --- Drawing ---
    screen.fill((20, 20, 30))

    # attack range indicator
    pygame.draw.circle(screen, (40, 40, 80), (int(player.x), int(player.y)), ATTACK_RADIUS, 1)
    # player
    pygame.draw.circle(screen, (0, 200, 255), (int(player.x), int(player.y)), PLAYER_RADIUS)
    # enemies
    for e in enemies:
        pygame.draw.circle(screen, (200, 50, 50), (int(e.x), int(e.y)), ENEMY_RADIUS)

    # HUD
    hp_text = font.render(f"HP: {int(player.health)}", True, (255,255,255))
    lvl_text = font.render(f"Level: {player.level}", True, (255,255,0))
    screen.blit(hp_text, (10,10))
    screen.blit(lvl_text, (10,30))

    pygame.display.flip()

    # --- Check game over ---
    if player.health <= 0:
        print("Game Over!")
        running = False

pygame.quit()
