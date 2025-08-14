import pygame

class Enemy:
    def __init__(self, x, y, speed, color):
        self.width = 30
        self.height = 30
        self.rect = pygame.Rect(x - self.width // 2, y, self.width, self.height)
        self.color = color
        self.speed = speed
        self.dead = False

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > 600:
            self.dead = True

    def draw(self, surface):
        if not self.dead:
            pygame.draw.rect(surface, self.color, self.rect)