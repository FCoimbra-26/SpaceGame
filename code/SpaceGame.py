import pygame
import sys
import random
from code.Player import Player
from code.Enemy import Enemy
from code.Bullet import Bullet
from code.Database import Database

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE  = (0, 0, 255)
YELLOW = (255, 255, 0)

class SpaceGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Defender")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24)
        self.running = True
        self.db = Database()
        self.state = "menu"
        self.num_players = 1
        self.mode = "coop" # or "versus"
        self.reset_game()

    def reset_game(self):
        self.players = []
        self.enemies = []
        self.bullets = []
        self.level = 1
        self.score = [0, 0]
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = max(20, 80 - self.level * 5)
        self.game_over = False
        self.init_players()

    def init_players(self):
        self.players.clear()
        if self.num_players == 1:
            self.players.append(Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50, BLUE, controls="arrows"))
        elif self.mode == "coop":
            self.players.append(Player(SCREEN_WIDTH // 4, SCREEN_HEIGHT - 50, BLUE, controls="wasd"))
            self.players.append(Player(3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT - 50, GREEN, controls="arrows"))
        elif self.mode == "versus":
            self.players.append(Player(SCREEN_WIDTH // 4, SCREEN_HEIGHT - 50, BLUE, controls="wasd"))
            self.players.append(Player(3 * SCREEN_WIDTH // 4, SCREEN_HEIGHT - 50, RED, controls="arrows"))

    def run(self):
        while self.running:
            if self.state == "menu":
                self.menu_loop()
            elif self.state == "playing":
                self.game_loop()
            elif self.state == "gameover":
                self.gameover_loop()
        pygame.quit()
        sys.exit()

    def menu_loop(self):
        while self.state == "menu":
            self.screen.fill(BLACK)
            title = self.font.render("SPACE DEFENDER", True, YELLOW)
            self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))
            menu_items = [
                "1 - 1 Jogador",
                "2 - 2 Jogadores Coop",
                "3 - 2 Jogadores Versus",
                "ESC - Sair"
            ]
            for i, item in enumerate(menu_items):
                txt = self.font.render(item, True, WHITE)
                self.screen.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, 150 + i * 40))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.state = None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.num_players = 1
                        self.mode = "coop"
                        self.reset_game()
                        self.state = "playing"
                    elif event.key == pygame.K_2:
                        self.num_players = 2
                        self.mode = "coop"
                        self.reset_game()
                        self.state = "playing"
                    elif event.key == pygame.K_3:
                        self.num_players = 2
                        self.mode = "versus"
                        self.reset_game()
                        self.state = "playing"
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                        self.state = None

    def game_loop(self):
        while self.state == "playing":
            self.clock.tick(FPS)
            self.handle_events()
            if not self.game_over:
                self.update_game()
            self.draw_game()
            if self.game_over:
                pygame.time.delay(1000)
                self.state = "gameover"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.state = None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.state = "menu"
            # Shoot bullets
            if event.type == pygame.KEYDOWN:
                for i, player in enumerate(self.players):
                    if player.controls == "arrows" and event.key == pygame.K_KP0:
                        if not player.dead:
                            self.bullets.append(Bullet(player.rect.centerx, player.rect.top, -10, player.color, i))
                    elif player.controls == "wasd" and event.key == pygame.K_SPACE:
                        if not player.dead:
                            self.bullets.append(Bullet(player.rect.centerx, player.rect.top, -10, player.color, i))

    def update_game(self):
        # Update players
        keys = pygame.key.get_pressed()
        for player in self.players:
            player.update(keys)

        # Spawn enemies
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.enemy_spawn_timer = 0
            self.spawn_enemy()

        # Update enemies
        for enemy in self.enemies:
            enemy.update()

        # Update bullets
        for bullet in self.bullets:
            bullet.update()

        # Remove bullets off-screen
        self.bullets = [b for b in self.bullets if b.rect.bottom > 0]
        # Remove dead enemies
        self.enemies = [e for e in self.enemies if not e.dead]
        # Remove dead players
        for player in self.players:
            if player.rect.bottom < 0 or player.rect.top > SCREEN_HEIGHT:
                player.dead = True

        # Check collisions
        for bullet in self.bullets:
            for enemy in self.enemies:
                if not enemy.dead and bullet.rect.colliderect(enemy.rect):
                    enemy.dead = True
                    bullet.dead = True
                    self.score[bullet.owner] += 10
        self.bullets = [b for b in self.bullets if not b.dead]

        for idx, player in enumerate(self.players):
            if not player.dead:
                for enemy in self.enemies:
                    if not enemy.dead and player.rect.colliderect(enemy.rect):
                        player.dead = True

        # Next level or game over
        alive = [not p.dead for p in self.players]
        if all([p.dead for p in self.players]):
            self.game_over = True
            # Salvar score dos dois jogadores
            for i, score in enumerate(self.score):
                self.db.save_score(f"Player {i+1}", score)
        else:
            # Increase level/difficulty
            if self.score[0] + self.score[-1] > self.level * 200:
                self.level += 1
                self.enemy_spawn_interval = max(20, 80 - self.level * 5)

    def draw_game(self):
        self.screen.fill(BLACK)
        # Draw players
        for player in self.players:
            player.draw(self.screen)
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw(self.screen)
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(self.screen)
        # Draw scores
        for i, score in enumerate(self.score):
            txt = self.font.render(f"P{i+1}: {score}", True, WHITE)
            self.screen.blit(txt, (10 + i*120, 10))
        # Draw level
        level_txt = self.font.render(f"Level: {self.level}", True, YELLOW)
        self.screen.blit(level_txt, (SCREEN_WIDTH - 130, 10))
        # Draw game over
        if self.game_over:
            over_txt = self.font.render("GAME OVER", True, RED)
            self.screen.blit(over_txt, (SCREEN_WIDTH // 2 - over_txt.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
        pygame.display.flip()

    def spawn_enemy(self):
        x = random.randint(30, SCREEN_WIDTH-30)
        speed = 2 + self.level
        color = RED if self.level % 2 == 0 else YELLOW
        self.enemies.append(Enemy(x, 0, speed, color))

    def gameover_loop(self):
        while self.state == "gameover":
            self.screen.fill(BLACK)
            over_txt = self.font.render("GAME OVER", True, RED)
            self.screen.blit(over_txt, (SCREEN_WIDTH // 2 - over_txt.get_width() // 2, 200))
            score_txt = self.font.render("Pontuações salvas!", True, YELLOW)
            self.screen.blit(score_txt, (SCREEN_WIDTH // 2 - score_txt.get_width() // 2, 260))
            menu_txt = self.font.render("Pressione ENTER para voltar ao menu", True, WHITE)
            self.screen.blit(menu_txt, (SCREEN_WIDTH // 2 - menu_txt.get_width() // 2, 320))
            hs_txt = self.font.render("Recordes:", True, WHITE)
            self.screen.blit(hs_txt, (SCREEN_WIDTH // 2 - hs_txt.get_width() // 2, 370))
            # Mostrar top 5 scores
            highscores = self.db.get_highscores(5)
            for i, (name, score) in enumerate(highscores):
                hsline = self.font.render(f"{i+1}. {name} - {score}", True, WHITE)
                self.screen.blit(hsline, (SCREEN_WIDTH // 2 - hsline.get_width() // 2, 410 + i * 30))
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.state = None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.state = "menu"