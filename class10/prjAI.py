######################載入套件######################
import pygame
import sys
import random
import os

os.chdir(sys.path[0])  # 將工作目錄切換到當前腳本所在的目錄

######################全域變數#####################
score = 0
coin_count = 0
highest_score = 0
game_over = False
initial_player_y = 0
spring_chance = 5  # 彈簧出現的機率
special_platform_chance = 0.2  # 特殊平台出現的機率"
flight_hat_chance = 0.1  # 飛行帽出現的機率
coin_chance = 1  # 金幣出現的機率
air_jump_unlock_coins = 10
air_jump_limit = 3
free_platform_unlock_coins = 20
free_platform_cooldown = 5000
free_platform_ready_time = 0
springs = []  # 儲存彈簧物件的列表
flight_hats = []  # 儲存飛行帽物件的列表
coins = []
coin_pickup_effects = []
flight_end_time = 0
flight_score_remainder = 0


######################函式定義#####################
def load_doodle_sprites():
    img_path = os.path.join("image", "src.png")
    source_image = pygame.image.load(img_path).convert_alpha()

    sprite_data = {
        "std_platform": (0, 0, 116, 30),
        "free_platform": (0, 36, 116, 30),
        "break_platform": (0, 145, 124, 33),
        "spring_normal": (376, 188, 71, 35),
        "flight_hat": (664, 472, 58, 43),
        "player_left_jumping": os.path.join("image", "l.png"),
        "player_left_falling": os.path.join("image", "ls.png"),
        "player_right_jumping": os.path.join("image", "r.png"),
        "player_right_falling": os.path.join("image", "rs.png"),
    }

    sprites = {}
    for name, date in sprite_data.items():
        if name.startswith("player"):
            try:
                sprites[name] = pygame.image.load(date).convert_alpha()
            except pygame.error as e:
                print(f"無法載入圖片 {name}: {e}")
        else:
            try:
                x, y, width, height = date
                sprites[name] = source_image.subsurface(
                    pygame.Rect(x, y, width, height)
                )
            except ValueError as e:
                print(f"無法切割 {name}: {e}")

    return sprites


######################物件類別######################
class Player:
    def __init__(self, x, y, width, height, color, sprites=None):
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
        self.speed = 5  # 玩家物件的移動速度
        self.velocity_y = 0  # 玩家物件的垂直速度
        self.jumping_power = -12  # 玩家物件的跳躍力量
        self.gravity = 0.5  # 玩家物件的重力加速度
        self.on_platform = False  # 玩家物件是否在地面上
        self.sprites = sprites  # 玩家物件的精靈圖片
        self.facing_right = True  # 玩家物件的面向方向，True表示向左，False表示向右
        self.jumping = True  # 玩家物件是否正在跳躍
        self.air_jumps_used = 0
        self.riding_platform = None

    def draw(self, display_area, flying=False):
        """
        在遊戲視窗上繪製玩家物件
        :param screen: 遊戲視窗
        """

        direction = "right" if self.facing_right else "left"
        state = "jumping" if self.jumping else "falling"
        sprite_key = f"player_{direction}_{state}"

        if self.sprites and sprite_key in self.sprites:
            sprite = self.sprites[sprite_key]
            sprite = pygame.transform.scale(sprite, (self.rect.width, self.rect.height))
            sprite_rect = sprite.get_rect(center=self.rect.center)
            display_area.blit(sprite, sprite_rect)

        else:
            pygame.draw.rect(display_area, self.color, self.rect)

        if flying and self.sprites and "flight_hat" in self.sprites:
            hat = pygame.transform.scale(self.sprites["flight_hat"], (36, 27))
            hat_rect = hat.get_rect(midbottom=(self.rect.centerx, self.rect.top + 8))
            display_area.blit(hat, hat_rect)

    def move(self, direction, bg_x):
        """
        移動玩家物件
        :param direction: 移動方向，'left'表示向左移動，'right'表示向右移動
        :param bg_x: 遊戲視窗的寬度，用於限制玩家物件的移動範圍
        """
        self.rect.x += direction * self.speed

        # 更新玩家物件的面向方向
        if direction > 0:
            self.facing_right = True
        elif direction < 0:
            self.facing_right = False

        # 限制玩家物件的移動範圍，避免超出
        if self.rect.right < 0:
            self.rect.left = bg_x
        elif self.rect.left > bg_x:
            self.rect.right = 0

    def apple_gravity(self):
        """
        讓玩家物件受到重力影響
        """
        self.velocity_y += self.gravity
        self.rect.y += self.velocity_y
        # 根據垂直速度更新玩家物件的跳躍狀態
        self.jumping = self.velocity_y < 0  # 更新玩家物件的跳躍狀態

    def check_platform_collision(self, platforms):
        """
        檢查玩家物件是否與平台物件碰撞
        :param platform: 平台物件
        """
        if self.velocity_y > 0:
            cheak_points = max(
                1, int(abs(self.velocity_y) / 5)
            )  # 計算檢查點的數量，至少為1
            step_y = self.velocity_y / cheak_points  # 計算每個檢查點的垂直位移
            for platform in platforms:
                if platform.is_special and platform.is_touched:
                    continue  # 如果是特殊平台且已被觸碰過，跳過檢查
                for i in range(cheak_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y  # 計算檢查點的y座標
                    if (
                        test_rect.bottom >= platform.rect.top
                        and test_rect.bottom <= platform.rect.bottom
                        and test_rect.right >= platform.rect.left
                        and test_rect.left <= platform.rect.right
                    ):

                        if platform.is_special:
                            platform.is_touched = True  # 標記特殊平台已被觸碰過

                        self.rect.bottom = platform.rect.top
                        self.velocity_y = self.jumping_power
                        self.air_jumps_used = 0
                        self.on_platform = True
                        return True
        return False

    def check_moving_platform_collision(self, platforms):
        if self.velocity_y > 0:
            check_points = max(1, int(abs(self.velocity_y) / 5))
            step_y = self.velocity_y / check_points
            for platform in platforms:
                for i in range(check_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y
                    if (
                        platform.is_moving
                        and test_rect.bottom >= platform.rect.top
                        and test_rect.bottom <= platform.rect.bottom
                        and test_rect.right >= platform.rect.left
                        and test_rect.left <= platform.rect.right
                    ):
                        self.rect.bottom = platform.rect.top
                        self.velocity_y = 0
                        self.air_jumps_used = 0
                        self.riding_platform = platform
                        return True
        return False

    def check_spring_collision(self, springs):
        if self.velocity_y > 0:
            # 檢查玩家物件是否與彈簧物件碰撞
            check_points = max(
                1, int(abs(self.velocity_y) / 5)
            )  # 計算檢查點的數量，至少為1
            step_y = self.velocity_y / check_points  # 計算每個檢

            for spring in springs:
                for i in range(check_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y  # 計算檢查點的y座標
                    if (
                        test_rect.bottom >= spring.rect.top
                        and test_rect.bottom <= spring.rect.bottom
                        and test_rect.right >= spring.rect.left
                        and test_rect.left <= spring.rect.right
                    ):
                        self.rect.bottom = spring.rect.top
                        self.velocity_y = self.jumping_power * 3
                        self.air_jumps_used = 0
                        # 彈簧跳躍力量為原本的1.5倍
                        return True
        return False


class Platform:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        color,
        is_special=False,
        sprites=None,
        sprite_key=None,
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
        self.is_special = is_special  # 是否為特殊平台
        self.is_touched = False  # 特殊平台是否被觸碰過
        self.sprites = sprites  # 平台物件的精靈圖片
        self.sprite_key = sprite_key or (
            "break_platform" if is_special else "std_platform"
        )
        self.is_moving = False
        self.speed = 0
        self.direction = 1

    def draw(self, display_area):
        """
        在遊戲視窗上繪製平台物件
        :param screen: 遊戲視窗
        """

        if self.is_special and self.is_touched:
            # 如果是特殊平台且已被觸碰過，改變顏色
            return

        # 根據平台物件的類型選擇精靈圖片
        # 如果有精靈圖片，則使用精靈圖片繪製平台物件
        if self.sprites and self.sprite_key in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites[self.sprite_key], (self.rect.width, self.rect.height)
            )
            display_area.blit(sprite, self.rect)
        else:
            fallback_color = (0, 120, 255) if self.is_moving else self.color
            pygame.draw.rect(display_area, fallback_color, self.rect)

    def update(self, screen_width):
        if not self.is_moving:
            return 0

        previous_x = self.rect.x
        self.rect.x += self.speed * self.direction
        if self.rect.left < 0:
            self.rect.left = 0
            self.direction = 1
        elif self.rect.right > screen_width:
            self.rect.right = screen_width
            self.direction = -1
        return self.rect.x - previous_x

    def move_with_camera(self, dy):
        self.rect.y += dy


def maybe_spawn_moving_platform(platform):
    if not platform.is_special and score > 50 and random.random() < 0.25:
        platform.is_moving = True
        platform.speed = 2
        platform.direction = random.choice((-1, 1))
        platform.sprite_key = "free_platform"
        platform.color = (0, 120, 255)


class Spring:
    def __init__(self, x, y, width, height, color, sprites=None, platform=None):
        """
        初始化彈簧物件
        :param x: 彈簧物件的x座標
        :param y: 彈簧物件的y座標
        :param width: 彈簧物件的寬度
        :param height: 彈簧物件的高度
        :param color: 彈簧物件的顏色
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.sprites = sprites  # 彈簧物件的精靈圖片
        self.platform = platform
        self.offset_x = x - platform.rect.x if platform is not None else 0

    def draw(self, display_area):
        """
        在遊戲視窗上繪製彈簧物件
        :param screen: 遊戲視窗
        """
        if self.sprites and "spring_normal" in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites["spring_normal"], (self.rect.width, self.rect.height)
            )
            display_area.blit(sprite, self.rect)
        else:
            pygame.draw.rect(display_area, self.color, self.rect)

    def move_with_platform(self, dy):
        """讓彈簧物件跟隨平台物件垂直移動。"""
        self.rect.y += dy

    def follow_platform(self):
        if self.platform is not None:
            self.rect.x = self.platform.rect.x + self.offset_x


class FlightHat:
    def __init__(self, x, y, width, height, sprites=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.sprites = sprites

    def draw(self, display_area):
        if self.sprites and "flight_hat" in self.sprites:
            sprite = pygame.transform.scale(self.sprites["flight_hat"], self.rect.size)
            display_area.blit(sprite, self.rect)
        else:
            pygame.draw.ellipse(display_area, (255, 215, 0), self.rect)

    def move_with_platform(self, dy):
        self.rect.y += dy


class Coin:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 24, 24)

    def draw(self, display_area):
        pygame.draw.ellipse(display_area, (205, 145, 0), self.rect)
        inner_rect = self.rect.inflate(-4, -4)
        pygame.draw.ellipse(display_area, (255, 205, 40), inner_rect)
        pygame.draw.ellipse(
            display_area,
            (255, 245, 160),
            pygame.Rect(self.rect.x + 6, self.rect.y + 4, 5, 7),
        )

    def move_with_platform(self, dy):
        self.rect.y += dy


class CoinPickupEffect:
    duration = 500

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.start_time = pygame.time.get_ticks()

    def move_with_platform(self, dy):
        self.y += dy

    def draw(self, display_area, now, effect_font):
        progress = (now - self.start_time) / self.duration
        if progress >= 1:
            return False

        center = (self.x, self.y)
        radius = 8 + int(progress * 20)
        pygame.draw.circle(display_area, (255, 205, 40), center, radius, 3)

        for offset_x, offset_y in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            particle_x = self.x + offset_x * int(12 + progress * 18)
            particle_y = self.y + offset_y * int(12 + progress * 18)
            pygame.draw.circle(
                display_area, (255, 175, 20), (particle_x, particle_y), 3
            )

        label = effect_font.render("+1", True, (210, 145, 0))
        label.set_alpha(int(255 * (1 - progress)))
        display_area.blit(
            label, label.get_rect(center=(self.x, self.y - 20 - int(progress * 15)))
        )
        return True


######################初始化設定######################
pygame.init()
FPS = pygame.time.Clock()
######################遊戲視窗設定######################
bg_x = 400
bg_y = 600
bg_size = (bg_x, bg_y)
pygame.display.set_caption("Dood Jump")
screen = pygame.display.set_mode(bg_size)

######################載入圖片######################
try:
    sprites = load_doodle_sprites()
    use_sprites = True
    print(f"成功載入 {len(sprites)} 個精靈圖片")
except Exception as e:
    print(f"載入精靈圖片失敗: {e}")
    print("將使用簡單的矩形圖形代替精靈圖片")
    sprites = None
    use_sprites = False

######################主角設定######################
player_w = 50
player_h = 50
player_x = (bg_x - player_w) // 2
player_y = bg_y - player_h - 50
# 創建玩家物件
player = Player(player_x, player_y, player_w, player_h, (0, 255, 0), sprites)

######################平台設定######################
platform_w = 80
platform_h = 20
platforms = []
platform_x = (bg_x - platform_w) // 2
platform_y = bg_y - platform_h - 10
platform = Platform(
    platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
)
platforms.append(platform)

# 隨機生成其他平台
platform_count = random.randint(8, 15) + 10  # 隨機生成平台數量
for i in range(platform_count):
    x = random.randint(0, bg_x - platform_w)
    y = (bg_y - 100) - (i * 60)  # 平台間隔為60像素
    platform = Platform(x, y, platform_w, platform_h, (100, 100, 100), False, sprites)
    platforms.append(platform)
    maybe_spawn_moving_platform(platform)
    if random.random() < coin_chance:
        coin_x = random.randint(0, bg_x - 24)
        coin_y = platform.rect.y - random.randint(35, 90)
        coins.append(Coin(coin_x, coin_y))

######################字形設定######################
font = pygame.font.Font("../fonts/NotoSansTC-VF.ttf", 24)


######################自訂函式######################
# 更新玩家物件的位置，並檢查是否與平台物件碰撞
def update_camera():
    """
    更新攝影機位置，讓玩家物件保持在視窗中間
    - 當玩家物件的y座標小於視窗高度的一半時，將攝影機向下移動，讓玩家物件保持在視窗中間
    - 當玩家物件的y座標大於視窗高度的一半時，將攝影機向上移動，讓玩家物件保持在視窗中間
    """
    global score, initial_player_y, springs, flight_hats, coins, coin_pickup_effects
    global flight_score_remainder
    screen_middle = bg_y // 2
    if player.rect.y < screen_middle:
        camera_move = screen_middle - player.rect.y
        player.rect.y = screen_middle

        # 讓平台物件隨著攝影機移動
        if pygame.time.get_ticks() < flight_end_time:
            flight_score_remainder += camera_move
            score += flight_score_remainder // 10
            flight_score_remainder %= 10
        else:
            flight_score_remainder = 0
            score += int(camera_move / 10)

        for platform in platforms:
            platform.rect.y += camera_move

        for spring in springs:
            spring.move_with_platform(camera_move)

        for flight_hat in flight_hats:
            flight_hat.move_with_platform(camera_move)

        for coin in coins:
            coin.move_with_platform(camera_move)

        for effect in coin_pickup_effects:
            effect.move_with_platform(camera_move)

        y_min = bg_y
        for platform in platforms[:]:
            if platform.rect.top > bg_y:
                if player.riding_platform is platform:
                    player.riding_platform = None
                platforms.remove(platform)

            if platform.rect.top < y_min:
                y_min = platform.rect.top

        for spring in springs[:]:
            if spring.rect.top > bg_y or spring.platform not in platforms:
                springs.remove(spring)

        for flight_hat in flight_hats[:]:
            if flight_hat.rect.top > bg_y:
                flight_hats.remove(flight_hat)

        for coin in coins[:]:
            if coin.rect.top > bg_y:
                coins.remove(coin)

        # 隨機生成新的平台，並將其添加到平台列表中
        if len(platforms) < platform_count:
            x = random.randint(0, bg_x - platform_w)
            y = y_min - 60

            if score > 100 and random.random() < special_platform_chance:
                platform = Platform(
                    x, y, platform_w, platform_h, (255, 0, 0), True, sprites
                )
            else:
                platform = Platform(
                    x, y, platform_w, platform_h, (100, 100, 100), False, sprites
                )
            platforms.append(platform)
            maybe_spawn_moving_platform(platform)

            if random.random() < coin_chance:
                coin_x = random.randint(0, bg_x - 24)
                coin_y = platform.rect.y - random.randint(35, 90)
                coins.append(Coin(coin_x, coin_y))

            # 隨機生成彈簧，並將其添加到彈簧列表中
            has_spring = random.random() < spring_chance
            if has_spring:
                spring_w = 35
                spring_h = 20
                spring_x = (
                    platform.rect.x + (platform_w - spring_w) // 2
                )  # 彈簧水平置中於平台
                spring_y = platform.rect.y - spring_h  # 彈簧位於平台上方
                spring = Spring(
                    spring_x,
                    spring_y,
                    spring_w,
                    spring_h,
                    (255, 215, 0),
                    sprites,
                    platform,
                )
                springs.append(spring)

            if score > 100 and not has_spring and random.random() < flight_hat_chance:
                hat_w = 36
                hat_h = 27
                hat_x = platform.rect.x + (platform_w - hat_w) // 2
                hat_y = platform.rect.y - hat_h
                flight_hats.append(FlightHat(hat_x, hat_y, hat_w, hat_h, sprites))


def reset_game():
    global score, coin_count, game_over, platforms, initial_player_y, highest_score, springs
    global flight_hats, flight_end_time, flight_score_remainder, free_platform_ready_time
    global coins, coin_pickup_effects
    player.rect.x = (bg_x - player_w) // 2
    player.rect.y = bg_y - player_h - 50
    player.velocity_y = 0
    player.air_jumps_used = 0
    player.riding_platform = None
    platforms.clear()
    springs.clear()
    flight_hats.clear()
    coins.clear()
    coin_pickup_effects.clear()
    coin_count = 0
    free_platform_ready_time = 0
    flight_end_time = 0
    flight_score_remainder = 0
    platform_x = (bg_x - platform_w) // 2
    platform_y = bg_y - platform_h - 10
    platform = Platform(
        platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
    )
    platforms.append(platform)
    maybe_spawn_moving_platform(platform)

    for i in range(platform_count - 1):
        x = random.randint(0, bg_x - platform_w)
        y = (bg_y - 100) - (i * 60)  # 平台間隔為60像素
        platform = Platform(
            x, y, platform_w, platform_h, (100, 100, 100), False, sprites
        )
        platforms.append(platform)
        maybe_spawn_moving_platform(platform)

        if random.random() < coin_chance:
            coin_x = random.randint(0, bg_x - 24)
            coin_y = platform.rect.y - random.randint(35, 90)
            coins.append(Coin(coin_x, coin_y))

        if random.random() < spring_chance:
            spring_w = 35
            spring_h = 20
            spring_x = (
                platform.rect.x + (platform_w - spring_w) // 2
            )  # 彈簧水平置中於平台
            spring_y = platform.rect.y - spring_h  # 彈簧位於平台上方
            spring = Spring(
                spring_x,
                spring_y,
                spring_w,
                spring_h,
                (255, 215, 0),
                sprites,
                platform,
            )
            springs.append(spring)

        score = 0
        game_over = False
        initial_player_y = player.rect.y


######################主選單######################
menu_start_rect = pygame.Rect(125, 515, 150, 48)
pause_continue_rect = pygame.Rect(125, 350, 150, 48)
pause_menu_rect = pygame.Rect(125, 420, 150, 48)


def draw_main_menu():
    screen.fill((240, 248, 255))

    title = menu_title_font.render("Doodle Jump", True, (45, 95, 155))
    screen.blit(title, title.get_rect(center=(bg_x // 2, 55)))

    pygame.draw.rect(screen, (255, 255, 255), (20, 90, 360, 330), border_radius=12)
    pygame.draw.rect(screen, (120, 170, 210), (20, 90, 360, 330), 2, border_radius=12)

    section_titles = (
        (105, "遊戲規則"),
        (295, "板子與道具功能"),
    )
    for y, text in section_titles:
        label = menu_heading_font.render(text, True, (45, 95, 155))
        screen.blit(label, (35, y))

    rule_lines = (
        "左右方向鍵：移動角色",
        "SPACE：站在板上跳躍或空中二段跳",
        "收集金幣：解鎖空中跳躍與自由板",
        "C：花費解鎖條件放置自由板",
        "掉出畫面：遊戲結束",
        "ESC：暫停遊戲",
    )
    for index, text in enumerate(rule_lines):
        label = menu_text_font.render(text, True, (35, 35, 35))
        screen.blit(label, (35, 135 + index * 24))

    board_lines = (
        "灰色板：普通踩踏板",
        "紅色板：踩一次後消失",
        "藍灰板：可左右移動",
        "金色彈簧：大幅彈跳",
        "飛行帽：飛行約 5 秒",
        "灰色自由板：按 C 放置",
    )
    for index, text in enumerate(board_lines):
        label = menu_text_font.render(text, True, (35, 35, 35))
        screen.blit(label, (35, 325 + index * 18))

    mouse_pos = pygame.mouse.get_pos()
    start_color = (70, 150, 90) if menu_start_rect.collidepoint(mouse_pos) else (55, 125, 75)
    pygame.draw.rect(screen, start_color, menu_start_rect, border_radius=10)
    start_text = menu_heading_font.render("開始遊戲", True, (255, 255, 255))
    screen.blit(start_text, start_text.get_rect(center=menu_start_rect.center))

    hint = menu_text_font.render("或按 Enter / Space 開始", True, (80, 80, 80))
    screen.blit(hint, hint.get_rect(center=(bg_x // 2, 575)))
    pygame.display.update()


def draw_pause_menu():
    overlay = pygame.Surface((bg_x, bg_y), pygame.SRCALPHA)
    overlay.fill((20, 30, 50, 170))
    screen.blit(overlay, (0, 0))

    pause_title = menu_title_font.render("遊戲暫停", True, (255, 255, 255))
    screen.blit(pause_title, pause_title.get_rect(center=(bg_x // 2, 180)))

    mouse_pos = pygame.mouse.get_pos()

    continue_color = (
        (70, 150, 90)
        if pause_continue_rect.collidepoint(mouse_pos)
        else (55, 125, 75)
    )
    pygame.draw.rect(screen, continue_color, pause_continue_rect, border_radius=10)
    continue_text = menu_heading_font.render("繼續遊戲", True, (255, 255, 255))
    screen.blit(
        continue_text,
        continue_text.get_rect(center=pause_continue_rect.center),
    )

    menu_color = (
        (190, 95, 95)
        if pause_menu_rect.collidepoint(mouse_pos)
        else (150, 75, 75)
    )
    pygame.draw.rect(screen, menu_color, pause_menu_rect, border_radius=10)
    menu_text = menu_heading_font.render("回主頁面", True, (255, 255, 255))
    screen.blit(menu_text, menu_text.get_rect(center=pause_menu_rect.center))

    hint = menu_text_font.render("按 ESC 或 Enter 繼續", True, (255, 255, 255))
    screen.blit(hint, hint.get_rect(center=(bg_x // 2, 510)))
    pygame.display.update()


######################主程式######################
menu_title_font = pygame.font.Font("../fonts/NotoSansTC-VF.ttf", 38)
menu_heading_font = pygame.font.Font("../fonts/NotoSansTC-VF.ttf", 20)
menu_text_font = pygame.font.Font("../fonts/NotoSansTC-VF.ttf", 16)
game_state = "menu"

while True:
    FPS.tick(60)  # 設定遊戲迴圈執行速度為每秒60次
    for event in pygame.event.get():
        if event.type == pygame.QUIT:  # 當使用者按下關閉視窗按鈕時
            sys.exit()

        elif event.type == pygame.KEYDOWN:
            if game_state == "menu":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    reset_game()
                    game_state = "game"
            elif game_state == "paused":
                if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                    game_state = "game"
            elif event.key == pygame.K_ESCAPE:
                game_state = "paused"
            elif game_over:
                reset_game()
            elif (
                event.key == pygame.K_SPACE
                and pygame.time.get_ticks() >= flight_end_time
            ):
                if player.riding_platform is not None:
                    player.velocity_y = player.jumping_power
                    player.jumping = True
                    player.riding_platform = None
                elif (
                    coin_count >= air_jump_unlock_coins
                    and player.air_jumps_used < air_jump_limit
                ):
                    player.velocity_y = player.jumping_power
                    player.jumping = True
                    player.air_jumps_used += 1
            elif (
                event.key == pygame.K_c
                and coin_count >= free_platform_unlock_coins
                and pygame.time.get_ticks() >= free_platform_ready_time
            ):
                board_x = max(
                    0,
                    min(
                        bg_x - platform_w,
                        player.rect.centerx - platform_w // 2,
                    ),
                )
                board_y = player.rect.bottom + 2
                platforms.append(
                    Platform(
                        board_x,
                        board_y,
                        platform_w,
                        platform_h,
                        (100, 100, 100),
                        sprites=sprites,
                        sprite_key="free_platform",
                    )
                )
                free_platform_ready_time = (
                    pygame.time.get_ticks() + free_platform_cooldown
                )

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "menu" and menu_start_rect.collidepoint(event.pos):
                reset_game()
                game_state = "game"
            elif game_state == "paused":
                if pause_continue_rect.collidepoint(event.pos):
                    game_state = "game"
                elif pause_menu_rect.collidepoint(event.pos):
                    game_state = "menu"

    if game_state == "menu":
        draw_main_menu()
        continue
    if game_state == "paused":
        draw_pause_menu()
        continue

    screen.fill((255, 255, 255))  # 用白色填滿整個遊戲視窗

    if not game_over:
        update_camera()  # 更新攝影機位置，讓玩家物件保持在視窗中間

        for platform in platforms:
            dx = platform.update(bg_x)
            if player.riding_platform is platform:
                player.rect.x += dx
                player.rect.bottom = platform.rect.top

        for spring in springs:
            spring.follow_platform()

        keys = pygame.key.get_pressed()  # 取得所有按鍵的狀態

        if keys[pygame.K_LEFT]:
            player.move(-1, bg_x)
        if keys[pygame.K_RIGHT]:
            player.move(1, bg_x)

        if player.riding_platform is not None:
            riding_platform = player.riding_platform
            if (
                player.rect.right <= riding_platform.rect.left
                or player.rect.left >= riding_platform.rect.right
            ):
                player.riding_platform = None
            else:
                player.rect.bottom = riding_platform.rect.top
                player.velocity_y = 0
                player.jumping = False

        flying = pygame.time.get_ticks() < flight_end_time
        if flying:
            player.riding_platform = None
            player.velocity_y = 0
            player.rect.y -= 5
            player.jumping = True
        elif player.riding_platform is None:
            player.apple_gravity()
            if not player.check_moving_platform_collision(platforms):
                if not player.check_spring_collision(springs):
                    player.check_platform_collision(platforms)

        for flight_hat in flight_hats[:]:
            if player.rect.colliderect(flight_hat.rect):
                flight_hats.remove(flight_hat)
                flight_end_time = pygame.time.get_ticks() + 5000
                flight_score_remainder = 0
                flying = True
                player.velocity_y = 0
                player.riding_platform = None
                break

        for coin in coins[:]:
            if player.rect.colliderect(coin.rect):
                coins.remove(coin)
                coin_count += 1
                coin_pickup_effects.append(
                    CoinPickupEffect(coin.rect.centerx, coin.rect.centery)
                )

        if player.rect.top > bg_y:
            game_over = True
            if score > highest_score:
                highest_score = score

    for platform in platforms:
        platform.draw(screen)

    for spring in springs:
        spring.draw(screen)

    for flight_hat in flight_hats:
        flight_hat.draw(screen)

    for coin in coins:
        coin.draw(screen)

    now = pygame.time.get_ticks()
    coin_pickup_effects = [
        effect for effect in coin_pickup_effects if effect.draw(screen, now, font)
    ]

    flying = now < flight_end_time
    player.draw(screen, flying)

    score_text = font.render(f"score: {score}", True, (0, 0, 0))
    screen.blit(score_text, (10, 10))
    coin_text = font.render(f"coins: {coin_count}", True, (210, 145, 0))
    screen.blit(coin_text, (10, 40))

    if coin_count >= air_jump_unlock_coins:
        air_jump_text = font.render(
            f"air jumps: {player.air_jumps_used}/{air_jump_limit}", True, (0, 0, 0)
        )
        screen.blit(air_jump_text, (10, 70))

    if coin_count >= free_platform_unlock_coins:
        if now >= free_platform_ready_time:
            free_platform_label = "free board (C): ready"
        else:
            cooldown_seconds = (free_platform_ready_time - now + 999) // 1000
            free_platform_label = f"free board (C): {cooldown_seconds}s"
        free_platform_text = font.render(free_platform_label, True, (0, 0, 0))
        screen.blit(free_platform_text, (10, 100))

    if flying:
        remaining_seconds = (flight_end_time - now + 999) // 1000
        flight_text = font.render(f"flight: {remaining_seconds}s", True, (0, 0, 0))
        screen.blit(flight_text, (10, 130))

    if game_over:
        game_over_text = font.render("game over", True, (0, 0, 0))
        highest_score_text = font.render(
            f"highest_score: {highest_score}", True, (0, 0, 0)
        )
        text_rect = game_over_text.get_rect(center=(bg_x / 2, bg_y / 2))
        score_rect = highest_score_text.get_rect(center=(bg_x / 2, bg_y / 2 + 40))
        screen.blit(game_over_text, text_rect)
        screen.blit(highest_score_text, score_rect)

    pygame.display.update()
