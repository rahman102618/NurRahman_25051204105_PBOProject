import pygame
import sys 
import math  
import random 

pygame.init()
judul_font = pygame.font.Font("freesansbold.ttf", 80)
font_upgrade = pygame.font.Font("freesansbold.ttf", 50)
font_gameover = pygame.font.Font("freesansbold.ttf", 60)

WARNA = (70,70,70) 
HOVER = (120,120,120) 

clock = pygame.time.Clock()
LEBAR, TINGGI = 740, 1000

layar = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("Game Piw-piw")
font = pygame.font.SysFont(None, 30)

def gambar_exp_bar(pemain):
    bar_lebar = LEBAR - 40
    bar_tinggi = 15

    x = 20
    y = 20 

    # background
    pygame.draw.rect(layar, (50, 50, 50), (x, y, bar_lebar, bar_tinggi))

    # exp (putih)
    exp_lebar = int((pemain.exp / pemain.batas_exp) * bar_lebar)
    pygame.draw.rect(layar, (255, 255, 255), (x, y, exp_lebar, bar_tinggi))
    
gambar_player = pygame.image.load("Player.png").convert_alpha()
gambar_player = pygame.transform.scale(gambar_player, (80, 80))
gambar_musuh_list = [
    pygame.image.load("Musuh 1.png").convert_alpha(),
    pygame.image.load("Musuh 2.png").convert_alpha(),
    pygame.image.load("Musuh 3.png").convert_alpha(),
    pygame.image.load("Musuh 4.png").convert_alpha(),
    pygame.image.load("Musuh 5.png").convert_alpha()
]

# resize musuh
gambar_musuh_list = [pygame.transform.scale(img, (80, 80)) for img in gambar_musuh_list]

# background
background = pygame.image.load("Bacground makam.jpg")
background = pygame.transform.scale(background, (LEBAR, TINGGI))

# WARNA
PENEMBAK_WARNA = (255, 200, 120)
PELURU_WARNA = (255, 80, 80)
LEVEL_WARNA = (255, 255, 0)

def gambar_tombol(teks, x, y, w, h, warna, warna_hover):
    mouse = pygame.mouse.get_pos()
    klik = pygame.mouse.get_pressed()

    rect = pygame.Rect(x, y, w, h)

    if rect.collidepoint(mouse):
        pygame.draw.rect(layar, warna_hover, rect)
        if klik[0]:
            return True
    else:
        pygame.draw.rect(layar, warna, rect)

    tulisan = font.render(teks, True, (255,255,255))
    text_rect = tulisan.get_rect(center=(x + w//2, y + h//2))
    layar.blit(tulisan, text_rect)

    return False

# LIST OBJEK
daftar_peluru = []
daftar_musuh = []
daftar_level = []

TEMBAK_EVENT = pygame.USEREVENT + 1

# =========================
# ENTITAS DASAR
# =========================
class Entitas:
    def __init__(self, x, y, w, h, warna):
        self.x, self.y = x, y
        self.w, self.h = w, h
        self.warna = warna

    def rect(self):
        return pygame.Rect(self.x, self.y, self.w, self.h)

    def gambar(self):
        pygame.draw.rect(layar, self.warna, (self.x, self.y, self.w, self.h))
        
# =========================
# PENEMBAK (PLAYER)
# =========================
class Penembak(Entitas):
    def __init__(self, x, y):
        super().__init__(x, y, 60, 60, PENEMBAK_WARNA)
        self.max_hp = 100
        self.hp = 100
        self.kecepatan = 2
        self.flip = False
        # arah
        self.arah_x = 1
        self.arah_y = 0
        # level
        self.exp = 0
        self.level = 1
        self.batas_exp = 5
        # upgrade tembak
        self.level_tembak = 1

    def gerak(self, tombol):
        dx, dy = 0, 0

        # WASD + ARROW
        if (tombol[pygame.K_a] or tombol[pygame.K_LEFT]) and self.x > 0:
            self.x -= self.kecepatan
            dx = -1
            self.flip = True
        if (tombol[pygame.K_d] or tombol[pygame.K_RIGHT]) and self.x < LEBAR - self.w:
            self.x += self.kecepatan
            dx = 1
            self.flip = False
        if (tombol[pygame.K_w] or tombol[pygame.K_UP]) and self.y > 0:
            self.y -= self.kecepatan
            dy = -1
        if (tombol[pygame.K_s] or tombol[pygame.K_DOWN]) and self.y < TINGGI - self.h:
            self.y += self.kecepatan
            dy = 1

        # update arah terakhir
        if dx != 0 or dy != 0:
            panjang = math.hypot(dx, dy)
            self.arah_x = dx / panjang
            self.arah_y = dy / panjang
            
    def gambar_hp(self):
        bar_lebar = 60
        bar_tinggi = 8

        # posisi di atas player
        x = self.x
        y = self.y - 10

        # background (merah)
        pygame.draw.rect(layar, (255, 0, 0), (x, y, bar_lebar, bar_tinggi))

        # hp (hijau)
        hp_lebar = int((self.hp / self.max_hp) * bar_lebar)
        pygame.draw.rect(layar, (0, 255, 0), (x, y, hp_lebar, bar_tinggi))

    def tambah_exp(self):
        global level_up_mode

        self.exp += 1
        if self.exp >= self.batas_exp:
            self.exp = 0
            self.level += 1
            self.batas_exp = int(self.batas_exp * 1.5)

            level_up_mode = True
            
    def gambar(self):
        if self.flip:
            img = pygame.transform.flip(gambar_player, True, False)
        else:
            img = gambar_player

        layar.blit(img, (self.x, self.y))

# =========================
# PELURU
# =========================
class Peluru(Entitas):
    def __init__(self, x, y, sudut):
        super().__init__(x, y, 8, 8, PELURU_WARNA)
        self.kecepatan = 5
        self.dx = math.cos(sudut) * self.kecepatan
        self.dy = math.sin(sudut) * self.kecepatan

    def gerak(self):
        self.x += self.dx
        self.y += self.dy
    
# =========================
# MUSUH
# =========================
class Musuh(Entitas):
    def __init__(self):
        x = random.choice([-20, LEBAR + 20])
        y = random.randint(0, TINGGI)

        self.kecepatan = 0.3 + (pemain.level * 0.05)

        # pilih gambar random
        self.gambar_musuh = random.choice(gambar_musuh_list)
        self.w = self.gambar_musuh.get_width()
        self.h = self.gambar_musuh.get_height()

        super().__init__(x, y, self.w, self.h, (255, 0, 0))
        self.kecepatan = 0.3 + (pemain.level * 0.05)
        
    def kejar(self, target):
        dx = target.x - self.x
        dy = target.y - self.y
        jarak = math.hypot(dx, dy)

        if jarak != 0:
            self.x += (dx/jarak) * self.kecepatan
            self.y += (dy/jarak) * self.kecepatan

    def gambar(self):
        layar.blit(self.gambar_musuh, (self.x, self.y))

# =========================
# LEVEL (XP)
# =========================
class Level(Entitas):
    def __init__(self, x, y):
        super().__init__(x, y, 8, 8, LEVEL_WARNA)

# =========================
# SISTEM TEMBAK
# =========================
def tembak(pemain):
    cx = pemain.x + pemain.w//2
    cy = pemain.y + pemain.h//2 + 15

    sudut_dasar = math.atan2(pemain.arah_y, pemain.arah_x)

    for i in range(pemain.level_tembak):
        sebar = 0.2
        sudut = sudut_dasar + (i - pemain.level_tembak//2) * sebar
        daftar_peluru.append(Peluru(cx, cy, sudut))

# =========================
# INISIALISASI
# =========================
pemain = Penembak(LEBAR//2, TINGGI//2)
pygame.time.set_timer(TEMBAK_EVENT, 500)
game_over = False
# menghentikan game untuk upgrade
level_up_mode = False
game_state = "menu"
damage = 0.2

# =========================
# GAME LOOP
# =========================
jalan = True
while jalan:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            jalan = False

        if event.type == TEMBAK_EVENT:
            tembak(pemain)
            
        if game_over:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    pemain = Penembak(LEBAR//2, TINGGI//2)
                    daftar_musuh.clear()
                    daftar_peluru.clear()
                    daftar_level.clear()
                    game_over = False

                if event.key == pygame.K_ESCAPE:
                    game_state = "menu"

    tombol = pygame.key.get_pressed()

    if game_state == "main" and not level_up_mode:
        pemain.gerak(tombol)

    # spawn musuh
    if game_state == "main" and not level_up_mode and not game_over:
        if random.random() < 0.02:
            daftar_musuh.append(Musuh())

    # cek mati
    if pemain.hp <= 0:
        game_over = True
    
    if game_state == "main" and not level_up_mode and not game_over:

        # update musuh
        for m in daftar_musuh:
            m.kejar(pemain)
        # kalau kena musuh
        for m in daftar_musuh:
            if m.rect().colliderect(pemain.rect()):
                pemain.hp -= damage
        # update peluru
        for p in daftar_peluru[:]:
            p.gerak()

            if p.x < 0 or p.x > LEBAR or p.y < 0 or p.y > TINGGI:
                daftar_peluru.remove(p)
                continue

            for m in daftar_musuh[:]:
                if p.rect().colliderect(m.rect()):
                    daftar_musuh.remove(m)
                    daftar_peluru.remove(p)
                    daftar_level.append(Level(m.x, m.y))
                    break
        # ambil level (XP)
        for l in daftar_level[:]:
            if l.rect().colliderect(pemain.rect()):
                daftar_level.remove(l)
                pemain.tambah_exp()
    # GAMBAR
    layar.blit(background, (0, 0))

    if game_state == "menu":
        overlay = pygame.Surface((LEBAR, TINGGI))
        overlay.set_alpha(180)
        overlay.fill((0,0,0))
        layar.blit(overlay, (0,0))
        
        judul = judul_font.render("GAME PIW PIW", True, (255,255,255))
        layar.blit(judul, (LEBAR//2 - judul.get_width()//2, 200))

        # posisi tombol
        tombol_w, tombol_h = 200, 60
        jarak = 20

        main_y = TINGGI//2 - 40
        keluar_y = main_y + tombol_h + jarak

        # hitung box otomatis
        box_w = 450
        box_h = (tombol_h * 2) + jarak + 80
        box_x = LEBAR//2 - box_w//2
        box_y = main_y - 40

        # gambar box
        pygame.draw.rect(layar, (30,30,30), (box_x, box_y, box_w, box_h))
        pygame.draw.rect(layar, (255,255,255), (box_x, box_y, box_w, box_h), 2)

        # tombol
        if gambar_tombol("MAIN", LEBAR//2 - tombol_w//2, main_y, tombol_w, tombol_h, WARNA, HOVER):
            game_state = "main"

        if gambar_tombol("KELUAR", LEBAR//2 - tombol_w//2, keluar_y, tombol_w, tombol_h, WARNA, HOVER):
            pygame.quit()
            sys.exit()
    if game_state == "main" and not game_over:
        pemain.gambar()
        pemain.gambar_hp()
        
        for m in daftar_musuh:
            m.gambar()
        for p in daftar_peluru:
            p.gambar()
        for l in daftar_level:
            l.gambar()

        gambar_exp_bar(pemain)
        
        if game_state == "main":
            if gambar_tombol("II", LEBAR - 60, 10, 40, 40, (100,100,100), (150,150,150)):
                game_state = "pause"

        text = font.render(f"Level: {pemain.level}", True, (255,255,255))
        layar.blit(text, (20, 40))
        
    elif game_over:
        overlay = pygame.Surface((LEBAR, TINGGI))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        layar.blit(overlay, (0, 0))

        box_w, box_h = 400, 250
        box_x = LEBAR//2 - box_w//2
        box_y = TINGGI//2 - box_h//2

        pygame.draw.rect(layar, (40, 40, 40), (box_x, box_y, box_w, box_h))
        pygame.draw.rect(layar, (255, 255, 255), (box_x, box_y, box_w, box_h), 2)

        teks1 = font_gameover.render("GAME OVER", True, (255, 0, 0))
        rect_teks = teks1.get_rect(center=(LEBAR//2, box_y + 60))
        layar.blit(teks1, rect_teks)

        # 🔘 tombol restart
        if gambar_tombol("RESTART", box_x + 100, box_y + 100, 200, 50, WARNA, HOVER):
            pemain = Penembak(LEBAR//2, TINGGI//2)
            daftar_musuh.clear()
            daftar_peluru.clear()
            daftar_level.clear()
            game_over = False

        # 🔘 tombol keluar
        if gambar_tombol("KELUAR", box_x + 100, box_y + 170, 200, 50, WARNA, HOVER):
            game_state = "menu"
        
    if level_up_mode:
        overlay = pygame.Surface((LEBAR, TINGGI))
        overlay.set_alpha(180)
        overlay.fill((0,0,0))
        layar.blit(overlay, (0,0))

        box_w, box_h = 500, 320
        box_x = LEBAR//2 - box_w//2
        box_y = TINGGI//2 - box_h//2

        pygame.draw.rect(layar, (40,40,40), (box_x, box_y, box_w, box_h))
        pygame.draw.rect(layar, (255,255,255), (box_x, box_y, box_w, box_h), 2)
        
        title = font_upgrade.render("PILIH UPGRADE", True, (255,255,255))
        rect_title = title.get_rect(center=(LEBAR//2, box_y + 50))
        layar.blit(title, rect_title)

        if gambar_tombol("TAMBAH HP", box_x + 150, box_y + 90, 200, 50, WARNA, HOVER):
            pemain.hp = min(pemain.max_hp, pemain.hp + 30)
            level_up_mode = False

        if gambar_tombol("PELURU UP", box_x + 150, box_y + 160, 200, 50, WARNA, HOVER):
            if pemain.level_tembak < 5:
                pemain.level_tembak += 1
            level_up_mode = False

        if gambar_tombol("SPEED UP", box_x + 150, box_y + 230, 200, 50, WARNA, HOVER):
            pemain.kecepatan += 1
            level_up_mode = False

    if game_state == "pause":
        overlay = pygame.Surface((LEBAR, TINGGI))
        overlay.set_alpha(180)
        overlay.fill((0,0,0))
        layar.blit(overlay, (0,0))

        if gambar_tombol("LANJUT", LEBAR//2 - 100, 350, 200, 50, (50,150,50), (70,200,70)):
            game_state = "main"

        if gambar_tombol("RESTART", LEBAR//2 - 100, 420, 200, 50, (50,50,150), (70,70,200)):
            pemain = Penembak(LEBAR//2, TINGGI//2)
            daftar_musuh.clear()
            daftar_peluru.clear()
            daftar_level.clear()
            game_state = "main"

        if gambar_tombol("KELUAR", LEBAR//2 - 100, 490, 200, 50, (150,50,50), (200,70,70)):
            pemain = Penembak(LEBAR//2, TINGGI//2)  
            daftar_musuh.clear()   
            daftar_peluru.clear()  
            daftar_level.clear()   
            game_over = False      
            level_up_mode = False  
            game_state = "menu"    

    pygame.display.flip()
    continue
pygame.quit()
sys.exit()