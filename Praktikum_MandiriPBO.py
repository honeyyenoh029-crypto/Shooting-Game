import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 600, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shooting Game PBO")

WHITE = (255,255,255)
BLUE = (0,0,255)
RED = (255,0,0)
BLACK = (0,0,0)
GREEN = (0,200,0)
YELLOW = (255,255,100)

clock = pygame.time.Clock()

stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT)) for _ in range(30)]

def draw_background():
    for y in range(HEIGHT):
        color = (10, 10, 50 + int(y * 0.3))
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))

    for star in stars:
        pygame.draw.circle(screen, WHITE, star, 2)

class GameObject:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

class Player(GameObject):
    def __init__(self):
        super().__init__(WIDTH//2, HEIGHT-70, 40, 40)
        self.speed = 6

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed

    def draw(self):
        pygame.draw.polygon(screen, (0, 150, 255), [
            (self.x + 20, self.y),
            (self.x + 5, self.y + 40),
            (self.x + 35, self.y + 40)
        ])

        pygame.draw.polygon(screen, BLUE, [
            (self.x + 20, self.y + 20),
            (self.x - 15, self.y + 35),
            (self.x + 10, self.y + 30)
        ])

        pygame.draw.polygon(screen, BLUE, [
            (self.x + 20, self.y + 20),
            (self.x + 55, self.y + 35),
            (self.x + 30, self.y + 30)
        ])

        pygame.draw.circle(screen, YELLOW, (self.x + 20, self.y + 15), 5)

        pygame.draw.polygon(screen, (255,100,0), [
            (self.x + 15, self.y + 40),
            (self.x + 25, self.y + 40),
            (self.x + 20, self.y + 55)
        ])

class Bullet(GameObject):
    def __init__(self, x, y):
        super().__init__(x, y, 5, 10)
        self.speed = 8

    def move(self):
        self.y -= self.speed

    def draw(self):
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height))
        pygame.draw.circle(screen, YELLOW, (self.x+2, self.y), 3)

class Enemy(GameObject):
    def __init__(self):
        x = random.randint(0, WIDTH-30)
        super().__init__(x, 0, 30, 30)
        self.speed = random.randint(2,4)

    def move(self):
        self.y += self.speed

    def draw(self):
        pygame.draw.circle(screen, RED, (self.x + 15, self.y + 15), 15)

        for i in range(8):
            angle = i * 45
            vec = pygame.math.Vector2(1, 0).rotate(angle)
            dx, dy = vec.x * 20, vec.y * 20
            pygame.draw.line(
                screen,
                RED,
                (self.x + 15, self.y + 15),
                (self.x + 15 + dx, self.y + 15 + dy),
                2
            )

class Game:
    def __init__(self):
        self.reset_game()

    def reset_game(self):
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.running = True
        self.score = 0
        self.game_over = False
        self.win = False
        self.target_score = 10
        self.start_game = False

    def spawn_enemy(self):
        if len(self.enemies) < 5:
            self.enemies.append(Enemy())

    def handle_collision(self):
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if (bullet.x < enemy.x + enemy.width and
                    bullet.x + bullet.width > enemy.x and
                    bullet.y < enemy.y + enemy.height and
                    bullet.y + bullet.height > enemy.y):

                    self.bullets.remove(bullet)
                    self.enemies.remove(enemy)
                    self.score += 1

                    if self.score >= self.target_score:
                        self.win = True
                    break

        for enemy in self.enemies:
            if (self.player.x < enemy.x + enemy.width and
                self.player.x + self.player.width > enemy.x and
                self.player.y < enemy.y + enemy.height and
                self.player.y + self.player.height > enemy.y):

                self.game_over = True

    def update(self):
        keys = pygame.key.get_pressed()
        self.player.move(keys)

        for bullet in self.bullets[:]:
            bullet.move()
            if bullet.y < 0:
                self.bullets.remove(bullet)

        for enemy in self.enemies[:]:
            enemy.move()
            if enemy.y > HEIGHT:
                self.enemies.remove(enemy)

        self.handle_collision()
        self.spawn_enemy()

    def draw_menu(self):
        draw_background()

        font_text = pygame.font.SysFont(None, 28)
        font = pygame.font.SysFont(None, 40)
        title = font.render("SHOOTING GAME", True, WHITE)
        screen.blit(title, (180, 80))
        instructions = [
            "Cara Bermain:",
            "- Panah kiri/kanan untuk bergerak",
            "- SPACE untuk menembak",
            "- Hindari virus",
            "- Capai skor 10 untuk MENANG",
            "",
            "ENTER = Mulai | R = Restart"
        ]

        y = 120
        for line in instructions:
            text = font_text.render(line, True, WHITE)
            screen.blit(text, (80, y))
            y += 30

    def draw(self):
        draw_background()

        self.player.draw()

        for bullet in self.bullets:
            bullet.draw()

        for enemy in self.enemies:
            enemy.draw()

        font = pygame.font.SysFont(None, 30)
        screen.blit(font.render(f"Score: {self.score}", True, WHITE), (10,10))
        screen.blit(font.render(f"Target: {self.target_score}", True, WHITE), (10,40))

        if self.game_over:
            screen.blit(font.render("GAME OVER - R untuk restart", True, RED), (120,200))

        if self.win:
            screen.blit(font.render("YOU WIN! - R untuk restart", True, GREEN), (120,200))

    def run(self):
        while self.running:
            clock.tick(60)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                if event.type == pygame.KEYDOWN:
                    if not self.start_game:
                        if event.key == pygame.K_RETURN:
                            self.start_game = True
                    else:
                        if event.key == pygame.K_SPACE and not self.game_over and not self.win:
                            self.bullets.append(Bullet(self.player.x + 17, self.player.y))

                        if event.key == pygame.K_r:
                            self.reset_game()

            if not self.start_game:
                self.draw_menu()
            else:
                if not self.game_over and not self.win:
                    self.update()
                self.draw()

            pygame.display.update()

        pygame.quit()
        sys.exit()


game = Game()
game.run()