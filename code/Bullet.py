import pygame

class Bullet:
    def __init__(self, x, y, speed, color, owner):
        self.width = 6
        self.height = 12
        self.rect = pygame.Rect(x - self.width // 2, y - self.height, self.width, self.height)
        self.speed = speed
        self.color = color
        self.owner = owner
        self.dead = False

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.dead = True

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)