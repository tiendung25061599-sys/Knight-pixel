"""
PIXEL KNIGHT — game chặt chém pixel-art bằng Pygame
Điều khiển:
  PC: A/D hoặc ←/→ di chuyển, W/Space nhảy, J đánh, K lướt né, R chơi lại.
  Điện thoại: dùng các nút cảm ứng ở hai góc màn hình.
Cài đặt: pip install pygame
Chạy: python pixel_knight.py
"""
import math
import random
import pygame

pygame.init()
pygame.display.set_caption("PIXEL KNIGHT")
W, H = 960, 540
screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
clock = pygame.time.Clock()
FONT = pygame.font.Font(None, 28)
BIG = pygame.font.Font(None, 64)

# Màu sắc
SKY = (20, 24, 43)
DARK = (12, 14, 27)
STONE = (48, 51, 68)
LIGHT_STONE = (76, 78, 96)
GOLD = (245, 190, 83)
WHITE = (239, 237, 222)
RED = (205, 75, 78)
GREEN = (104, 190, 125)
BLUE = (100, 165, 220)

def pixel_rect(surface, color, rect, scale=1):
    pygame.draw.rect(surface, color, rect)

def draw_text(surface, text, font, color, pos, center=False):
    img = font.render(text, True, color)
    r = img.get_rect()
    if center:
        r.center = pos
    else:
        r.topleft = pos
    surface.blit(img, r)

class Particle:
    def __init__(self, x, y, color):
        self.x, self.y = x, y
        self.vx = random.uniform(-190, 190)
        self.vy = random.uniform(-220, 40)
        self.life = random.uniform(.18, .42)
        self.maxlife = self.life
        self.color = color
        self.size = random.choice([3, 4, 5, 7])

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 620 * dt

    def draw(self, surf, camera):
        if self.life > 0:
            pygame.draw.rect(surf, self.color,
                (int(self.x-camera), int(self.y), self.size, self.size))

class Knight:
    def __init__(self):
        self.x, self.y = 150, 390
        self.vx = self.vy = 0
        self.w, self.h = 34, 52
        self.face = 1
        self.grounded = False
        self.hp = 100
        self.maxhp = 100
        self.attack_timer = 0
        self.attack_cool = 0
        self.attack_hit = False
        self.dash_timer = 0
        self.dash_cool = 0
        self.invuln = 0
        self.anim = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, dt, keys, touch, enemies, particles):
        self.anim += dt
        self.attack_cool = max(0, self.attack_cool-dt)
        self.dash_cool = max(0, self.dash_cool-dt)
        self.attack_timer = max(0, self.attack_timer-dt)
        self.dash_timer = max(0, self.dash_timer-dt)
        self.invuln = max(0, self.invuln-dt)

        left = keys[pygame.K_a] or keys[pygame.K_LEFT] or touch["left"]
        right = keys[pygame.K_d] or keys[pygame.K_RIGHT] or touch["right"]
        jump = keys[pygame.K_w] or keys[pygame.K_SPACE] or touch["jump"]
        attack = keys[pygame.K_j] or touch["attack"]
        dash = keys[pygame.K_k] or touch["dash"]

        if self.dash_timer <= 0:
            self.vx = 0
            if left:
                self.vx = -245
                self.face = -1
            if right:
                self.vx = 245
                self.face = 1
        else:
            self.vx = self.face * 560

        if jump and self.grounded:
            self.vy = -570
            self.grounded = False
            for _ in range(5):
                particles.append(Particle(self.x+17, self.y+48, LIGHT_STONE))

        if dash and self.dash_cool <= 0:
            self.dash_timer = .16
            self.dash_cool = .8
            self.invuln = .22
            for _ in range(9):
                particles.append(Particle(self.x+17, self.y+30, BLUE))

        if attack and self.attack_cool <= 0:
            self.attack_timer = .22
            self.attack_cool = .34
            self.attack_hit = False

        self.x += self.vx * dt
        self.x = max(35, min(2100-self.w, self.x))
        self.vy += 1450 * dt
        self.y += self.vy * dt
        if self.y + self.h >= 442:
            self.y = 442-self.h
            self.vy = 0
            self.grounded = True
        else:
            self.grounded = False

        # Một nhát kiếm trúng mỗi lần vung
        if self.attack_timer > 0 and not self.attack_hit and self.attack_timer < .17:
            hitbox = pygame.Rect(
                self.x + (self.w if self.face > 0 else -48),
                self.y+8, 48, 35)
            for enemy in enemies:
                if enemy.hp > 0 and hitbox.colliderect(enemy.rect):
                    enemy.hp -= 34
                    enemy.stun = .22
                    enemy.vx = self.face * 250
                    self.attack_hit = True
                    for _ in range(13):
                        particles.append(Particle(enemy.x+16, enemy.y+25, GOLD))
                    break

    def draw(self, surf, camera):
        x, y = int(self.x-camera), int(self.y)
        if self.invuln > 0 and int(self.anim*24) % 2 == 0:
            return
        # bóng
        pygame.draw.ellipse(surf, (8, 10, 19), (x-5, 438, 45, 9))
        # áo choàng
        pygame.draw.rect(surf, (112, 42, 54), (x+5, y+22, 25, 28))
        pygame.draw.rect(surf, (75, 31, 48), (x+8, y+28, 20, 22))
        # giáp chân
        pygame.draw.rect(surf, (115, 124, 143), (x+7, y+42, 9, 10))
        pygame.draw.rect(surf, (115, 124, 143), (x+21, y+42, 9, 10))
        # thân giáp
        pygame.draw.rect(surf, (158, 169, 184), (x+5, y+19, 25, 25))
        pygame.draw.rect(surf, (91, 105, 128), (x+9, y+23, 17, 17))
        pygame.draw.rect(surf, GOLD, (x+15, y+25, 5, 8))
        # đầu và mũ sắt
        pygame.draw.rect(surf, (219, 184, 145), (x+9, y+5, 18, 17))
        pygame.draw.rect(surf, (105, 119, 142), (x+7, y+2, 22, 9))
        pygame.draw.rect(surf, (75, 88, 111), (x+12, y-2, 12, 6))
        pygame.draw.rect(surf, GOLD, (x+17, y+10, 7, 3))
        # kiếm
        if self.attack_timer > 0:
            blade = pygame.Rect(x+(30 if self.face > 0 else -37), y+8, 43, 7)
            pygame.draw.rect(surf, GOLD, blade)
            pygame.draw.rect(surf, WHITE, (blade.x, blade.y, blade.w, 3))
            pygame.draw.rect(surf, (111, 75, 53),
                             (blade.x+(0 if self.face > 0 else 34), blade.y-3, 8, 13))
        else:
            sx = x+ (27 if self.face > 0 else -5)
            pygame.draw.rect(surf, (195, 204, 215), (sx, y+21, 6, 28))
            pygame.draw.rect(surf, GOLD, (sx-3, y+28, 12, 4))

class Enemy:
    def __init__(self, x):
        self.x, self.y = x, 390
        self.w, self.h = 38, 52
        self.hp = 70
        self.maxhp = 70
        self.vx = 0
        self.stun = 0
        self.cool = random.uniform(.5, 1.2)
        self.attack_flash = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, dt, player, particles):
        if self.hp <= 0:
            return
        self.stun = max(0, self.stun-dt)
        self.cool = max(0, self.cool-dt)
        self.attack_flash = max(0, self.attack_flash-dt)
        if self.stun > 0:
            self.x += self.vx*dt
            self.vx *= .86
            return
        dx = player.x-self.x
        if abs(dx) > 48:
            self.vx = 95 if dx > 0 else -95
            self.x += self.vx*dt
        else:
            self.vx = 0
            if self.cool <= 0 and player.invuln <= 0:
                player.hp = max(0, player.hp-9)
                player.invuln = .55
                player.vx = (1 if dx > 0 else -1)*210
                self.cool = 1.15
                self.attack_flash = .18
                for _ in range(6):
                    particles.append(Particle(player.x+16, player.y+25, RED))
        self.x = max(320, min(2050, self.x))

    def draw(self, surf, camera):
        if self.hp <= 0:
            return
        x, y = int(self.x-camera), int(self.y)
        pygame.draw.ellipse(surf, (8, 10, 19), (x-3, 438, 44, 9))
        # hiệp sĩ địch giáp tối
        pygame.draw.rect(surf, (61, 76, 91), (x+5, y+19, 28, 30))
        pygame.draw.rect(surf, (37, 48, 64), (x+9, y+24, 20, 19))
        pygame.draw.rect(surf, (172, 82, 76), (x+10, y+6, 19, 16))
        pygame.draw.rect(surf, (54, 63, 83), (x+6, y+2, 27, 9))
        pygame.draw.rect(surf, (222, 91, 78), (x+22, y+11, 5, 3))
        pygame.draw.rect(surf, (90, 99, 115), (x+8, y+43, 9, 9))
        pygame.draw.rect(surf, (90, 99, 115), (x+23, y+43, 9, 9))
        if self.attack_flash > 0:
            pygame.draw.rect(surf, RED, (x-8, y+20, 52, 5))
        # thanh máu
        pygame.draw.rect(surf, DARK, (x-3, y-12, 44, 6))
        pygame.draw.rect(surf, RED, (x-2, y-11, int(42*self.hp/self.maxhp), 4))

def draw_background(surf, camera):
    surf.fill(SKY)
    # trăng
    pygame.draw.circle(surf, (213, 207, 174), (790-int(camera*.08)%100, 90), 34)
    # núi xa
    for i in range(8):
        px = (i*210-int(camera*.18)) % 1200-100
        pygame.draw.polygon(surf, (31, 37, 59),
            [(px, 390), (px+95, 180+(i%3)*35), (px+205, 390)])
    # lâu đài
    for i in range(5):
        bx = 470+i*125-int(camera*.35)
        pygame.draw.rect(surf, (29, 33, 52), (bx, 220, 75, 190))
        pygame.draw.polygon(surf, (29, 33, 52), [(bx-8,220),(bx+37,170),(bx+83,220)])
        for wx in [bx+16, bx+48]:
            pygame.draw.rect(surf, (178, 133, 75), (wx, 265, 9, 18))
    # nền đất
    pygame.draw.rect(surf, STONE, (0, 442, W, H-442))
    pygame.draw.rect(surf, LIGHT_STONE, (0, 442, W, 7))
    for i in range(35):
        px = (i*53-int(camera)) % (W+50)
        pygame.draw.rect(surf, (37, 40, 56), (px, 465+(i%4)*15, 27, 4))
        pygame.draw.rect(surf, (65, 67, 82), (px+12, 490+(i%3)*12, 18, 3))
    # cột đổ
    for i in range(4):
        bx = (i*390+220-int(camera*.7)) % (W+150)-60
        pygame.draw.rect(surf, (53, 57, 73), (bx, 365, 18, 77))
        pygame.draw.rect(surf, (76, 78, 96), (bx-8, 359, 34, 9))

def draw_button(surf, rect, label, active=False):
    color = (102, 120, 153) if active else (43, 51, 73)
    pygame.draw.rect(surf, color, rect, border_radius=12)
    pygame.draw.rect(surf, (180, 190, 205), rect, 3, border_radius=12)
    draw_text(surf, label, FONT, WHITE, rect.center, True)

def main():
    global screen, W, H
    player = Knight()
    enemies = [Enemy(470), Enemy(760), Enemy(1100), Enemy(1450), Enemy(1780)]
    particles = []
    camera = 0
    touch = {"left":False, "right":False, "jump":False,
             "attack":False, "dash":False}
    buttons = {
        "left": pygame.Rect(28, H-105, 66, 66),
        "right": pygame.Rect(105, H-105, 66, 66),
        "jump": pygame.Rect(W-105, H-185, 72, 66),
        "attack": pygame.Rect(W-105, H-105, 72, 66),
        "dash": pygame.Rect(W-190, H-105, 72, 66)
    }
    won = False
    running = True
    while running:
        dt = min(clock.tick(60)/1000, .035)
        # Cập nhật vị trí nút theo kích thước cửa sổ
        W, H = screen.get_size()
        buttons["left"].topleft = (24, H-100)
        buttons["right"].topleft = (100, H-100)
        buttons["jump"].topleft = (W-98, H-180)
        buttons["attack"].topleft = (W-98, H-100)
        buttons["dash"].topleft = (W-184, H-100)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                player = Knight()
                enemies = [Enemy(470), Enemy(760), Enemy(1100), Enemy(1450), Enemy(1780)]
                particles.clear()
                won = False
            elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                pos = event.pos
                pressed = event.type == pygame.MOUSEBUTTONDOWN
                for name, rect in buttons.items():
                    if rect.collidepoint(pos):
                        touch[name] = pressed
            elif event.type in (pygame.FINGERDOWN, pygame.FINGERUP, pygame.FINGERMOTION):
                pos = (int(event.x*W), int(event.y*H))
                pressed = event.type != pygame.FINGERUP
                if event.type == pygame.FINGERMOTION:
                    # giữ nút khi ngón tay đang di chuyển
                    pass
                for name, rect in buttons.items():
                    if rect.collidepoint(pos):
                        touch[name] = pressed
                    elif event.type == pygame.FINGERUP:
                        touch[name] = False

        keys = pygame.key.get_pressed()
        if player.hp > 0 and not won:
            player.update(dt, keys, touch, enemies, particles)
            for enemy in enemies:
                enemy.update(dt, player, particles)
            if all(e.hp <= 0 for e in enemies):
                won = True
        for p in particles:
            p.update(dt)
        particles = [p for p in particles if p.life > 0]
        camera = max(0, min(2100-W, player.x-W*.38))

        draw_background(screen, camera)
        # cổng đá cuối màn
        gate_x = 2020-camera
        pygame.draw.rect(screen, (25, 29, 44), (gate_x, 280, 80, 162))
        pygame.draw.arc(screen, GOLD, (gate_x, 245, 80, 75), 0, math.pi, 5)
        for enemy in enemies:
            enemy.draw(screen, camera)
        player.draw(screen, camera)
        for p in particles:
            p.draw(screen, camera)

        # HUD
        pygame.draw.rect(screen, (10, 13, 25), (18, 16, 230, 31), border_radius=6)
        pygame.draw.rect(screen, RED, (23, 21, int(220*player.hp/player.maxhp), 21), border_radius=4)
        draw_text(screen, f"HP {player.hp}/{player.maxhp}", FONT, WHITE, (27, 21))
        defeated = sum(e.hp <= 0 for e in enemies)
        draw_text(screen, f"HIỆP SĨ: {defeated}/{len(enemies)}", FONT, GOLD, (20, 58))
        draw_text(screen, "A/D: Đi   SPACE: Nhảy   J: Chém   K: Lướt", FONT,
                  (205, 209, 220), (W//2, 18), True)

        # Nút điều khiển cảm ứng
        for name, label in [("left","◀"),("right","▶"),("jump","NHẢY"),
                            ("dash","LƯỚT"),("attack","CHÉM")]:
            draw_button(screen, buttons[name], label, touch[name])
        if player.hp <= 0 or won:
            shade = pygame.Surface((W,H), pygame.SRCALPHA)
            shade.fill((5,7,15,190))
            screen.blit(shade, (0,0))
            title = "CHIẾN THẮNG!" if won else "HIỆP SĨ GỤC NGÃ"
            draw_text(screen, title, BIG, GOLD if won else RED, (W//2,H//2-25), True)
            draw_text(screen, "Nhấn R để chơi lại", FONT, WHITE, (W//2,H//2+28), True)

        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()
