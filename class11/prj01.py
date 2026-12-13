#############載入套件 / Import packages#############
import pygame  # 載入 pygame
import sys  # 載入系統功能
import os  # 載入作業系統功能
from pygame.locals import *  # 載入 pygame 常數


############定義函式 / Define functions#############
def roll_bg():
    """
    實現背景捲動效果
    持續更新roll_y變數
    並將背景圖片繪製在視窗上
    """
    global roll_y  # 使用全域變數
    # 繪製上半部背景圖片
    screen.blit(img_bg, [0, roll_y - bg_y])
    # 繪製下半部背景圖片
    screen.blit(img_bg, [0, roll_y])
    # 更新背景捲動位置
    roll_y = (roll_y + 10) % bg_y


##################初始化設定 / Setup##################
# 初始化遊戲
os.chdir(sys.path[0])  # 切換到程式所在資料夾
pygame.init()  # 初始化 pygame
clock = pygame.time.Clock()  # 建立遊戲時鐘

###############載入圖片 / Load images###############
# 載入背景圖片
img_bg = pygame.image.load("image/space.png")  # 載入背景圖片
img_player_m = pygame.image.load("image/fighter_M.png")  # 載入玩家圖片
img_player_l = pygame.image.load("image/fighter_L.png")  # 載入玩家圖片
img_player_r = pygame.image.load("image/fighter_R.png")  # 載入玩家圖片
player_sprites = {
    "fighter_M": img_player_m,
    "fighter_L": img_player_l,
    "fighter_R": img_player_r,
}

##########遊戲視窗設定 / Game window settings###########
# 設定視窗標題
pygame.display.set_caption("射擊遊戲")  # 設定視窗標題

# 取得背景圖片尺寸作為視窗大小
bg_x = img_bg.get_width()  # 取得背景圖片寬度
bg_y = img_bg.get_height()  # 取得背景圖片高度
bg_size = (bg_x, bg_y)  # 設定視窗大小

# 建立視窗
screen = pygame.display.set_mode(bg_size)  # 建立遊戲視窗

# 初始化背景捲動位置
roll_y = 0


##############物件類別 / Object classes###############
class Player:
    def __init__(self, x, y, width, height, color, sprites=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = 10
        self.sprites = sprites
        self.facing_direction = "M"

    def draw(self, screen):
        if self.sprites:
            sprite_key = f"fighter_{self.facing_direction}"
            if sprite_key in self.sprites:
                sprite = pygame.transform.scale(
                    self.sprites[sprite_key], (self.rect.width, self.rect.height)
                )
                screen.blit(sprite, self.rect)
                return
        else:
            pygame.draw.rect(screen, self.color, self.rect)

    def handle_input(self, keys):
        move = False
        if keys[K_LEFT] and self.rect.left > 0:

            self.rect.x -= self.speed
            self.facing_direction = "L"
            move = True
        if keys[K_RIGHT] and self.rect.right < bg_x:

            self.rect.x += self.speed
            self.facing_direction = "R"
            move = True
        if not move:
            self.facing_direction = "M"
        if keys[K_UP] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[K_DOWN] and self.rect.bottom < bg_y:
            self.rect.y += self.speed


##############玩家設定 / Player settings###############
player_w = 80
player_h = 80
player_x = (bg_x - player_w) // 2
player_y = bg_y - player_h - 50
player = Player(player_x, player_y, player_w, player_h, (0, 255, 0), player_sprites)

##############主程式 / Main program###############

# 取得使用者輸入
while True:  # 持續執行遊戲
    clock.tick(60)  # 限制每秒更新 60 次
    # 檢查按鍵事件
    for event in pygame.event.get():  # 取得所有事件
        if event.type == QUIT:  # 檢查是否關閉視窗
            sys.exit()  # 結束程式
        elif event.type == KEYDOWN:  # 檢查按鍵是否按下
            if event.key == K_F1:  # 檢查是否按下 F1
                screen = pygame.display.set_mode(bg_size, FULLSCREEN)  # 切換全螢幕
            elif event.key == K_ESCAPE:  # 檢查是否按下 Esc
                screen = pygame.display.set_mode(bg_size)  # 切回視窗模式

    keys = pygame.key.get_pressed()  # 取得所有按鍵狀態
    player.handle_input(keys)

    # 更新遊戲畫面
    roll_bg()  # 繪製背景
    player.draw(screen)
    pygame.display.update()  # 更新顯示畫面
