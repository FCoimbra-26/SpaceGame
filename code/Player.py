import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

class Player:
    def __init__(self, x, y, color, controls="arrows"):
        self.width = 40
        self.height = 20
        self.rect = pygame.Rect(x - self.width // 2, y - self.height // 2, self.width, self.height)
        self.color = color
        self.speed = 7
        self.dead = False
        self.controls = controls

    def update(self, keys):
        if self.dead:
            return
        if self.controls == "arrows":
            if keys[pygame.K_LEFT] and self.rect.left > 0:
                self.rect.x -= self.speed
            if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
                self.rect.x += self.speed
            if keys[pygame.K_UP] and self.rect.top > 0:
                self.rect.y -= self.speed
            if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT:
                self.rect.y += self.speed
        elif self.controls == "wasd":
            if keys[pygame.K_a] and self.rect.left > 0:
                self.rect.x -= self.speed
            if keys[pygame.K_d] and self.rect.right < SCREEN_WIDTH:
                self.rect.x += self.speed
            if keys[pygame.K_w] and self.rect.top > 0:
                self.rect.y -= self.speed
            if keys[pygame.K_s] and self.rect.bottom < SCREEN_HEIGHT:
                self.rect.y += self.speed

    def draw(self, surface):
        if not self.dead:
            pygame.draw.rect(surface, self.color, self.rect)
            # "canhão" do jogador
            pygame.draw.rect(surface, (255,255,255), (self.rect.centerx-3, self.rect.top-10, 6, 10))