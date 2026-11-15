######################載入套件######################
import pygame
import sys
import random
######################物件類別######################
class Player:
    def __init__(self, x, y, width, height, color):
        """
        初始化玩家物件
        :param x: 玩家物件的x座標
        :param y: 玩家物件的y座標
        :param width: 玩家物件的寬度
        :param height: 玩家物件的高度
        :param color: 玩家物件的顏色
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = 5 # 玩家物件的移動速度
        self.velocity_y = 0 # 玩家物件的垂直速度
        self.jumping_power = -12 # 玩家物件的跳躍力量
        self.gravity = 0.5 # 玩家物件的重力加速度
        self.on_platform = False # 玩家物件是否在地面上
        self.previous_bottom = self.rect.bottom
        self.air_jumps = 0
        self.max_air_jumps = 3

    def draw(self, display_area):
        """
        在遊戲視窗上繪製玩家物件
        :param screen: 遊戲視窗
        """
        pygame.draw.rect(display_area, self.color, self.rect)

    def move(self, direction, bg_x):
        """
        移動玩家物件
        :param direction: 移動方向，'left'表示向左移動，'right'表示向右移動
        :param bg_x: 遊戲視窗的寬度，用於限制玩家物件的移動範圍
        """
        self.rect.x += direction * self.speed
        # 限制玩家物件的移動範圍，避免超出
        if self.rect.right < 0:
            self.rect.left = bg_x
        elif self.rect.left > bg_x:
            self.rect.right = 0

    def jump(self):
        if self.air_jumps >= self.max_air_jumps:
            return False
        self.velocity_y = self.jumping_power
        self.air_jumps += 1
        return True

    def apple_gravity(self):
        """
        讓玩家物件受到重力影響
        """
        self.previous_bottom = self.rect.bottom
        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y

    def check_platform_collision(self, platforms):
        """
        檢查玩家物件是否與平台物件碰撞
        :param platform: 平台物件
        """
        if self.velocity_y > 0:
            vertical_distance = self.rect.bottom - self.previous_bottom
            check_points = max(1, int(abs(vertical_distance) / 5))
            step_y = vertical_distance / check_points
            for i in range(1, check_points + 1):
                test_rect = self.rect.copy()
                test_rect.y = self.previous_bottom - self.rect.height + i * step_y
                previous_step_bottom = self.previous_bottom + (i - 1) * step_y
                for platform in platforms:
                    if (
                        test_rect.bottom >= platform.rect.top
                        and previous_step_bottom <= platform.rect.top
                        and test_rect.right > platform.rect.left
                        and test_rect.left < platform.rect.right
                    ):
                        self.rect.bottom = platform.rect.top
                        self.air_jumps = 0
                        self.velocity_y = -20 if platform.has_spring else self.jumping_power
                        self.on_platform = True
                        if platform.is_wooden:
                            platform.broken = True
                        if platform.is_shield:
                            platform.shield_jumps += 1
                            if platform.shield_jumps >= 5:
                                platform.broken = True
                        if platform.has_spring:
                            platform.has_spring = False
                        return platform
        self.on_platform = False
        return None

class Platform:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        color,
        has_spring=False,
        is_wooden=False,
        is_shield=False,
    ):
        """
        初始化平台物件
        :param x: 平台物件的x座標
        :param y: 平台物件的y座標
        :param width: 平台物件的寬度
        :param height: 平台物件的高度
        :param color: 平台物件的顏色
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.has_spring = has_spring
        self.is_wooden = is_wooden
        self.is_shield = is_shield
        self.shield_jumps = 0
        self.broken = False

    def draw(self, display_area):
        """
        在遊戲視窗上繪製平台物件
        :param screen: 遊戲視窗
        """
        pygame.draw.rect(display_area, self.color, self.rect)
        if self.is_shield:
            pygame.draw.polygon(
                display_area,
                (255, 255, 255),
                [
                    (self.rect.centerx, self.rect.top),
                    (self.rect.right - 8, self.rect.top + 3),
                    (self.rect.right - 10, self.rect.bottom - 3),
                    (self.rect.centerx, self.rect.bottom + 5),
                    (self.rect.left + 10, self.rect.bottom - 3),
                    (self.rect.left + 8, self.rect.top + 3),
                ],
                2,
            )
        elif self.is_wooden:
            pygame.draw.line(
                display_area,
                (105, 65, 30),
                (self.rect.left + 8, self.rect.centery),
                (self.rect.right - 8, self.rect.centery),
                2,
            )
            pygame.draw.line(
                display_area,
                (105, 65, 30),
                (self.rect.centerx, self.rect.top + 1),
                (self.rect.centerx + 5, self.rect.bottom - 1),
                2,
            )
        elif self.has_spring:
            spring_y = self.rect.top - 8
            pygame.draw.lines(
                display_area,
                (255, 190, 40),
                False,
                [
                    (self.rect.left + 18, self.rect.top),
                    (self.rect.left + 22, spring_y),
                    (self.rect.left + 27, self.rect.top),
                    (self.rect.left + 32, spring_y),
                    (self.rect.left + 37, self.rect.top),
                    (self.rect.left + 42, spring_y),
                    (self.rect.left + 46, self.rect.top),
                ],
                3,
            )
######################初始化設定######################
pygame.init()
FPS = pygame.time.Clock()
######################遊戲視窗設定######################
bg_x = 400
bg_y = 600
bg_size = (bg_x, bg_y)
pygame.display.set_caption("Dood Jump")
screen = pygame.display.set_mode(bg_size)
score_font = pygame.font.Font(None, 32)
level_up_font = pygame.font.Font(None, 64)
game_over_font = pygame.font.Font(None, 56)
restart_font = pygame.font.Font(None, 32)
shield_button_font = pygame.font.Font(None, 24)
######################主角設定######################
player_w = 30
player_h = 30
player_x = (bg_x - player_w) // 2
player_y = bg_y - player_h - 50
######################平台設定######################
platform_w = 60
platform_h = 10
platform_count = random.randint(8, 15)+10  # 隨機生成平台數量
score = 0
level = 1
level_jumps = 0
level_up_until = 0
game_over = False
restart_button = pygame.Rect(bg_x // 2 - 75, bg_y // 2 + 35, 150, 44)
shield_button = pygame.Rect(bg_x - 120, 10, 110, 36)
shield_platform = None
shield_end_time = 0
shield_cooldown_until = 0

######################自訂函式######################
def create_platform(x, y):
    platform_kind = random.random()
    return Platform(
        x,
        y,
        platform_w,
        platform_h,
        (160, 105, 55) if 0.2 <= platform_kind < 0.4 else (255, 255, 255),
        has_spring=platform_kind < 0.2,
        is_wooden=0.2 <= platform_kind < 0.4,
    )


def reset_game():
    global player, platforms, score, level, level_jumps, level_up_until, game_over
    global shield_platform, shield_end_time, shield_cooldown_until
    player = Player(player_x, player_y, player_w, player_h, (0, 255, 0))
    platforms = [
        create_platform(
            (bg_x - platform_w) // 2,
            bg_y - platform_h - 10,
        )
    ]
    for i in range(platform_count):
        x = random.randint(0, bg_x - platform_w)
        y = (bg_y - 100) - i * 60
        platforms.append(create_platform(x, y))
    score = 0
    level = 1
    level_jumps = 0
    level_up_until = 0
    game_over = False
    shield_platform = None
    shield_end_time = 0
    shield_cooldown_until = 0


reset_game()


def record_platform_removals(count):
    global score, level, level_jumps, level_up_until
    score += count
    level_jumps += count
    while level_jumps >= level * 5:
        level_jumps -= level * 5
        level += 1
        level_up_until = pygame.time.get_ticks() + 1500


# 更新玩家物件的位置，並檢查是否與平台物件碰撞
def update_camera():
    """
    更新攝影機位置，讓玩家物件保持在視窗中間
    - 當玩家物件的y座標小於視窗高度的一半時，將攝影機向下移動，讓玩家物件保持在視窗中間
    - 當玩家物件的y座標大於視窗高度的一半時，將攝影機向上移動，讓玩家物件保持在視窗中間
    """
    screen_middle = bg_y // 2
    if player.rect.y < screen_middle:
        camera_move = screen_middle - player.rect.y
        player.rect.y = screen_middle

        for platform in platforms:
            platform.rect.y += camera_move
        if shield_platform is not None:
            shield_platform.rect.y += camera_move

        removed_platforms = [
            platform for platform in platforms if platform.rect.top > bg_y
        ]
        record_platform_removals(len(removed_platforms))
        platforms[:] = [platform for platform in platforms if platform.rect.top <= bg_y]
        y_min = min((platform.rect.top for platform in platforms), default=0)
    
        # 隨機生成新的平台，並將其添加到平台列表中
        if len(platforms) < platform_count:
            x = random.randint(0, bg_x - platform_w)
            y = y_min - 60
            platforms.append(create_platform(x, y))






######################主程式######################
while True:
    FPS.tick(60) #設定遊戲迴圈執行速度為每秒60次
    screen.fill((0, 0, 0)) #用黑色填滿整個遊戲視窗

    for event in pygame.event.get():
        if event.type == pygame.QUIT: #當使用者按下關閉視窗按鈕時
            sys.exit()
        if not game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            player.jump()
        shield_requested = (
            event.type == pygame.KEYDOWN and event.key == pygame.K_q
        ) or (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and shield_button.collidepoint(event.pos)
        )
        if (
            not game_over
            and level >= 3
            and shield_requested
            and pygame.time.get_ticks() >= shield_cooldown_until
        ):
            now = pygame.time.get_ticks()
            shield_platform = Platform(
                max(0, min(player.rect.centerx - 40, bg_x - 80)),
                player.rect.bottom + 12,
                80,
                8,
                (50, 210, 255),
                is_shield=True,
            )
            shield_end_time = now + 3000
            shield_cooldown_until = now + 7000
        if game_over and event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            reset_game()
        elif game_over and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if restart_button.collidepoint(event.pos):
                reset_game()

    if shield_platform is not None and (
        pygame.time.get_ticks() >= shield_end_time or shield_platform.broken
    ):
        shield_platform = None

    if not game_over:
        update_camera() #更新攝影機位置，讓玩家物件保持在視窗中間

        keys = pygame.key.get_pressed() #取得所有按鍵的狀態
        if keys[pygame.K_LEFT]:
            player.move(-1, bg_x)
        if keys[pygame.K_RIGHT]:
            player.move(1, bg_x)

        player.apple_gravity()
        collision_platforms = platforms + (
            [shield_platform] if shield_platform is not None else []
        )
        player.check_platform_collision(collision_platforms)
        if shield_platform is not None and shield_platform.broken:
            shield_platform = None
        broken_platforms = [platform for platform in platforms if platform.broken]
        record_platform_removals(len(broken_platforms))
        platforms[:] = [
            platform for platform in platforms if not platform.broken
        ]

        if player.rect.top > bg_y:
            game_over = True

    for platform in platforms:
        platform.draw(screen) #繪製平台物件
    if shield_platform is not None:
        shield_platform.draw(screen)

    player.draw(screen) #繪製玩家物件
    score_text = score_font.render(f"Score: {score}", True, (255, 255, 0))
    screen.blit(score_text, (10, 10))
    level_text = score_font.render(
        f"Level: {level}  Progress: {level_jumps}/{level * 5}",
        True,
        (255, 255, 255),
    )
    screen.blit(level_text, (10, 42))
    if level >= 3:
        cooldown_remaining = max(
            0, shield_cooldown_until - pygame.time.get_ticks()
        )
        button_color = (
            (30, 135, 175) if cooldown_remaining == 0 else (75, 85, 100)
        )
        pygame.draw.rect(screen, button_color, shield_button, border_radius=6)
        button_label = (
            "SHIELD"
            if cooldown_remaining == 0
            else f"CD {(cooldown_remaining + 999) // 1000}s"
        )
        shield_text = shield_button_font.render(button_label, True, (255, 255, 255))
        screen.blit(shield_text, shield_text.get_rect(center=shield_button.center))
    if pygame.time.get_ticks() < level_up_until:
        level_up_text = level_up_font.render("LEVEL UP!", True, (255, 220, 40))
        screen.blit(
            level_up_text,
            level_up_text.get_rect(center=(bg_x // 2, bg_y // 2)),
        )
    if game_over:
        game_over_text = game_over_font.render("Game Over", True, (255, 80, 80))
        screen.blit(game_over_text, game_over_text.get_rect(center=(bg_x // 2, bg_y // 2)))
        pygame.draw.rect(screen, (40, 130, 70), restart_button, border_radius=8)
        restart_text = restart_font.render("Restart (R)", True, (255, 255, 255))
        screen.blit(restart_text, restart_text.get_rect(center=restart_button.center))
    pygame.display.update() #更新整個遊戲視窗