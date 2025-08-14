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
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)


class SpaceGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()  # NOVO: Inicializa o mixer para sons
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Defender")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24)
        self.running = True
        self.db = Database()
        self.state = "menu"
        self.num_players = 1
        self.mode = "coop"

        # NOVO: Carregando assets (imagem de fundo e música)
        try:
            self.background_image = pygame.transform.scale(
                pygame.image.load("code/assets/background.png").convert(),
                (SCREEN_WIDTH, SCREEN_HEIGHT)
            )
            pygame.mixer.music.load("code/assets/music.mp3")
            pygame.mixer.music.play(-1)  # -1 para tocar em loop
        except pygame.error as e:
            print(f"Erro ao carregar assets: {e}")
            self.background_image = None

        #Melhorias no menu e no game over
        self.selected_option = 0
        self.menu_options = ["1 Jogador", "2 Jogadores Coop", "2 Jogadores Versus", "Sair"]
        self.input_active = False
        self.player_name = ""
        self.final_score = 0
        #Variáveis para controlar a pontuação por tempo
        self.time_score_timer = 0
        self.time_score_interval = FPS  # Pontua a cada segundo (FPS = 60 frames)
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

        #Resetar variáveis de input para o game over
        self.input_active = False
        self.player_name = ""
        self.final_score = 0
        #Reseta o timer de pontuação por tempo
        self.time_score_timer = 0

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
        # MODIFICADO: Loop de menu com seleção de opções
        while self.state == "menu":
            if self.background_image:
                self.screen.blit(self.background_image, (0, 0))
            else:
                self.screen.fill(BLACK)

            title = self.font.render("SPACE DEFENDER", True, YELLOW)
            self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

            for i, item in enumerate(self.menu_options):
                color = YELLOW if i == self.selected_option else WHITE
                txt = self.font.render(item, True, color)
                self.screen.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, 150 + i * 40))

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    self.state = None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        self.selected_option = (self.selected_option - 1) % len(self.menu_options)
                    elif event.key == pygame.K_DOWN:
                        self.selected_option = (self.selected_option + 1) % len(self.menu_options)
                    elif event.key == pygame.K_RETURN:
                        self.select_menu_option()
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                        self.state = None

    # NOVO: Função para lidar com a seleção do menu
    def select_menu_option(self):
        if self.selected_option == 0:  # 1 Jogador
            self.num_players = 1
            self.mode = "coop"
            self.reset_game()
            self.state = "playing"
        elif self.selected_option == 1:  # 2 Jogadores Coop
            self.num_players = 2
            self.mode = "coop"
            self.reset_game()
            self.state = "playing"
        elif self.selected_option == 2:  # 2 Jogadores Versus
            self.num_players = 2
            self.mode = "versus"
            self.reset_game()
            self.state = "playing"
        elif self.selected_option == 3:  # Sair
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
                self.state = "gameover"

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.state = None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.state = "menu"
            if event.type == pygame.KEYDOWN:
                for i, player in enumerate(self.players):
                    if player.controls == "arrows" and event.key == pygame.K_KP0:
                        if not player.dead:
                            self.bullets.append(Bullet(player.rect.centerx, player.rect.top, -10, player.color, i))
                    elif player.controls == "wasd" and event.key == pygame.K_SPACE:
                        if not player.dead:
                            self.bullets.append(Bullet(player.rect.centerx, player.rect.top, -10, player.color, i))

    def update_game(self):
        keys = pygame.key.get_pressed()
        for player in self.players:
            player.update(keys)

        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.enemy_spawn_timer = 0
            self.spawn_enemy()

        for enemy in self.enemies:
            enemy.update()
        for bullet in self.bullets:
            bullet.update()

        self.bullets = [b for b in self.bullets if b.rect.bottom > 0]
        self.enemies = [e for e in self.enemies if not e.dead]

        for player in self.players:
            if player.rect.bottom < 0 or player.rect.top > SCREEN_HEIGHT:
                player.dead = True

        for bullet in self.bullets:
            for enemy in self.enemies:
                if not enemy.dead and bullet.rect.colliderect(enemy.rect):
                    enemy.dead = True
                    bullet.dead = True
                    self.score[bullet.owner] += 10
        self.bullets = [b for b in self.bullets if not b.dead]

        # Loop de colisão para os jogadores (sem a lógica de tempo aqui dentro)
        for idx, player in enumerate(self.players):
            if not player.dead:
                for enemy in self.enemies:
                    if not enemy.dead and player.rect.colliderect(enemy.rect):
                        player.dead = True

        # --- CÓDIGO MOVIDO PARA CÁ ---
        # Adiciona pontos por tempo de sobrevivência (AGORA NO LOCAL CORRETO)
        self.time_score_timer += 1
        if self.time_score_timer >= self.time_score_interval:
            self.time_score_timer = 0  # Reseta o timer
            for i, player in enumerate(self.players):
                if not player.dead:
                    self.score[i] += 5  # Adiciona 5 pontos de bônus por segundo

        # Lógica de Game Over (continua como estava)
        if all([p.dead for p in self.players]):
            self.game_over = True
            if self.mode == "coop":
                self.final_score = sum(self.score)
            else:
                self.final_score = max(self.score)
            self.input_active = True
        else:
            if sum(self.score) > self.level * 200:
                self.level += 1
                self.enemy_spawn_interval = max(20, 80 - self.level * 5)

    def draw_game(self):
        if self.background_image:
            self.screen.blit(self.background_image, (0, 0))
        else:
            self.screen.fill(BLACK)

        for player in self.players:
            player.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        for bullet in self.bullets:
            bullet.draw(self.screen)

        for i, score in enumerate(self.score):
            txt = self.font.render(f"P{i + 1}: {score}", True, WHITE)
            self.screen.blit(txt, (10 + i * 120, 10))

        level_txt = self.font.render(f"Level: {self.level}", True, YELLOW)
        self.screen.blit(level_txt, (SCREEN_WIDTH - 130, 10))
        pygame.display.flip()

    def spawn_enemy(self):
        x = random.randint(30, SCREEN_WIDTH - 30)
        speed = 2 + self.level
        color = RED if self.level % 2 == 0 else YELLOW
        self.enemies.append(Enemy(x, 0, speed, color))

    def gameover_loop(self):
        # MODIFICADO: Tela de Game Over com input de nome e highscores
        while self.state == "gameover":
            if self.background_image:
                self.screen.blit(self.background_image, (0, 0))
            else:
                self.screen.fill(BLACK)

            over_txt = self.font.render("GAME OVER", True, RED)
            self.screen.blit(over_txt, (SCREEN_WIDTH // 2 - over_txt.get_width() // 2, 100))

            # Se o input estiver ativo, mostra a caixa para digitar o nome
            if self.input_active:
                prompt_txt = self.font.render("Digite seu nome e pressione ENTER:", True, WHITE)
                self.screen.blit(prompt_txt, (SCREEN_WIDTH // 2 - prompt_txt.get_width() // 2, 180))

                input_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 220, 300, 40)
                pygame.draw.rect(self.screen, WHITE, input_rect, 2)

                name_surf = self.font.render(self.player_name, True, WHITE)
                self.screen.blit(name_surf, (input_rect.x + 10, input_rect.y + 5))
            else:
                score_txt = self.font.render("Pontuação salva!", True, YELLOW)
                self.screen.blit(score_txt, (SCREEN_WIDTH // 2 - score_txt.get_width() // 2, 200))
                menu_txt = self.font.render("Pressione ENTER para voltar ao menu", True, WHITE)
                self.screen.blit(menu_txt, (SCREEN_WIDTH // 2 - menu_txt.get_width() // 2, 240))

            # Mostra o placar de recordes
            hs_txt = self.font.render("Recordes:", True, WHITE)
            self.screen.blit(hs_txt, (SCREEN_WIDTH // 2 - hs_txt.get_width() // 2, 300))

            highscores = self.db.get_highscores(5)
            for i, (name, score) in enumerate(highscores):
                hsline = self.font.render(f"{i + 1}. {name} - {score}", True, WHITE)
                self.screen.blit(hsline, (SCREEN_WIDTH // 2 - hsline.get_width() // 2, 340 + i * 30))

            pygame.display.flip()

            self.handle_gameover_events()

    #Função para lidar com eventos na tela de game over (input e saída)
    def handle_gameover_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.state = None
            elif event.type == pygame.KEYDOWN:
                if self.input_active:
                    if event.key == pygame.K_RETURN:
                        if self.player_name:  # Salva apenas se o nome não for vazio
                            self.db.save_score(self.player_name, self.final_score)
                            self.input_active = False
                    elif event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    else:
                        if len(self.player_name) < 15:  # Limita o tamanho do nome
                            self.player_name += event.unicode
                else:  # Se o input não estiver ativo
                    if event.key == pygame.K_RETURN:
                        self.reset_game()
                        self.state = "menu"