import pygame
import random

pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Космический защитник")

WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)

background = pygame.image.load("images/background.png").convert()
background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))

ship_img = pygame.image.load("images/spaceship.png").convert_alpha()
asteroid_img = pygame.image.load("images/asteroid.png").convert_alpha()

laser_img = pygame.Surface((5, 15))
laser_img.fill((255, 255, 0))

ship_img = pygame.transform.scale(ship_img, (60, 40))
asteroid_img = pygame.transform.scale(asteroid_img, (50, 50))

pygame.mixer.music.load("sounds/background.mp3")
shoot_sound = pygame.mixer.Sound("sounds/laser.mp3")
explosion_sound = pygame.mixer.Sound("sounds/explosion.mp3")
base_hit_sound = pygame.mixer.Sound("sounds/hit.mp3")

font = pygame.font.SysFont(None, 36)
game_over_font = pygame.font.SysFont(None, 72)

class Ship(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = ship_img
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        self.speed = 5

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed

class Laser(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = laser_img
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = -7

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()

class Asteroid(pygame.sprite.Sprite):
    def __init__(self, game_state):
        super().__init__()
        self.image = asteroid_img
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randint(-100, -40)
        self.speed = random.randint(2, 5)
        self.game_state = game_state

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
            game_state.damage_base()

class GameState:
    def __init__(self):
        self.base_lives = 3
        self.score = 0
        self.game_over = False
        self.asteroid_spawn_timer = 0

    def damage_base(self):
        self.base_lives -= 1
        base_hit_sound.play()
        if self.base_lives <= 0:
            self.game_over = True

def create_asteroid(game_state):
    asteroid = Asteroid(game_state)
    asteroids.add(asteroid)
    all_sprites.add(asteroid)

def reset_game():
    asteroids.empty()
    lasers.empty()
    all_sprites.empty()

    global game_state, ship
    game_state = GameState()
    ship = Ship()
    all_sprites.add(ship)

all_sprites = pygame.sprite.Group()
lasers = pygame.sprite.Group()
asteroids = pygame.sprite.Group()

pygame.mixer.music.play(-1)

game_state = GameState()
ship = Ship()

reset_game()

clock = pygame.time.Clock()
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_state.game_over:
                laser = Laser(ship.rect.centerx, ship.rect.top)
                lasers.add(laser)
                all_sprites.add(laser)
                shoot_sound.play()
            if event.key == pygame.K_r:
                reset_game()

    if not game_state.game_over:
        all_sprites.update()

        game_state.asteroid_spawn_timer += 1
        if game_state.asteroid_spawn_timer >= 60:
            create_asteroid(game_state)
            game_state.asteroid_spawn_timer = 0

        hits = pygame.sprite.groupcollide(lasers, asteroids, True, True)
        for hit in hits:
            game_state.score += 10
            explosion_sound.play()

    screen.blit(background, (0, 0))
    all_sprites.draw(screen)

    score_text = font.render(f"Счёт: {game_state.score}", True, WHITE)
    lives_text = font.render(f"Жизни базы: {game_state.base_lives}", True,
                             RED if game_state.base_lives <= 1 else GREEN)
    screen.blit(score_text, (10, 10))
    screen.blit(lives_text, (10, 50))

    if game_state.game_over:
        game_over_text = game_over_font.render("ИГРА ОКОНЧЕНА", True, RED)
        restart_text = font.render("Нажмите [R] для перезапуска", True, WHITE)
        screen.blit(game_over_text,
                    (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2,
                     SCREEN_HEIGHT // 2 - game_over_text.get_height() // 2))
        screen.blit(restart_text,
                    (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                     SCREEN_HEIGHT // 2 + game_over_text.get_height()))

    pygame.display.update()
