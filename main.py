import pygame
import random
import math

pygame.init()
# Ses Gecikmesini Önlemek İçin Mixer Başlangıcı
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

# --- Oyun Ayarları ---
WIDTH, HEIGHT = 480, 640
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🎯 Mini Pençe Makinesi (Zamanlı ve Sesli)")
clock = pygame.time.Clock()

# --- Font ---
try:
    font = pygame.font.Font("assets/pressstart2p.ttf", 12)
    large_font = pygame.font.Font("assets/pressstart2p.ttf", 24)
except:
    font = pygame.font.Font(None, 28)
    large_font = pygame.font.Font(None, 48)

BACKGROUND_COLOR = (245, 238, 220)
MACHINE_FRAME_COLOR = (255, 180, 200)
GLASS_COLOR = (210, 240, 255)
FLOOR_COLOR = (180, 180, 180)
PANEL_COLOR = (100, 120, 160)
TEXT_COLOR = (40, 40, 60)
TIMER_COLOR = (255, 0, 0) # Kırmızı

# --- Oyun Alanı ---
PLAY_AREA_Y_MIN = 150
PLAY_AREA_Y_MAX = 500
PLAY_AREA_X_PADDING = 30
CLAW_START_Y = 100
GRAB_SUCCESS_CHANCE = 0.8
MAX_SWING_AMPLITUDE = 15 

# --- Zamanlayıcı Ayarları ---
GAME_TIME_SECONDS = 60
time_remaining = GAME_TIME_SECONDS
TIMER_EVENT = pygame.USEREVENT + 1 
pygame.time.set_timer(TIMER_EVENT, 1000) 

# --- Müzik ve Ses Efektleri ---

# Boş (Dummy) Ses Sınıfı: Eksik dosyalar için kullanılır.
class DummySound:
    def play(self): pass
    def set_volume(self, vol): pass

# Arka Plan Müziği Yükleme
try:
    pygame.mixer.music.load("assets/background_music.ogg") 
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1) 
except pygame.error as e:
    print(f"⚠️ Müzik yüklenemedi: {e}")
    pass 
    
# Ses Efektleri Yükleme
try:
    # MEVCUT DOSYALAR YÜKLENİYOR:
    sound_grab = pygame.mixer.Sound("assets/grab.wav")
    sound_drop = pygame.mixer.Sound("assets/drop.wav")
    sound_win = pygame.mixer.Sound("assets/win.wav")
    
    # EKSİK DOSYA: Dummy olarak tanımlanıyor
    sound_timer = DummySound() 
    
    sound_grab.set_volume(0.5)
    sound_drop.set_volume(0.5)
    sound_win.set_volume(0.6)
    
    # NOT: Eğer grab.wav, drop.wav veya win.wav dosyalarından biri eksikse,
    # Pygame hata verir ve program buradan sonra devam etmez. 
    # Bu nedenle bu seslerin varlığını doğrulayın.

except pygame.error as e:
    print(f"⚠️ Kritik Ses Efekti Hatası: {e}. Sesler kapatılıyor.")
    # Kritik hata durumunda tüm sesleri Dummy yapıyoruz
    sound_grab = DummySound()
    sound_drop = DummySound()
    sound_win = DummySound()
    sound_timer = DummySound()


# --- Görselleri Yükle ---
def load_img(path, size=None):
    img = pygame.image.load(path).convert_alpha()
    if size:
        img = pygame.transform.scale(img, size)
    return img

try:
    claw_open_img = load_img("assets/claw.png", (40, 40))
    claw_closed_img = pygame.transform.scale(claw_open_img, (34, 36))
    toy_bear = load_img("assets/toy_bear.png", (30, 30))
    toy_ball = load_img("assets/toy_ball.png", (30, 30))
    toy_duck = load_img("assets/toy_duck.png", (30, 30))
    toy_bunny = load_img("assets/toy_bunny.png", (30, 30))
except:
    claw_open_img = pygame.Surface((40, 40)); claw_open_img.fill((255, 255, 0))
    claw_closed_img = claw_open_img
    toy_bear = pygame.Surface((30, 30)); toy_bear.fill((0, 255, 0))
    toy_ball = pygame.Surface((30, 30)); toy_ball.fill((0, 0, 255))
    toy_duck = pygame.Surface((30, 30)); toy_duck.fill((255, 140, 0))
    toy_bunny = pygame.Surface((30, 30)); toy_bunny.fill((255, 0, 255))

toy_sprites = [toy_bear, toy_ball, toy_duck, toy_bunny]

# --- Nesneler ---
claw_base_x = WIDTH // 2
claw_x = claw_base_x
claw_y = CLAW_START_Y
claw_speed_h = 5
claw_speed_v = 8
game_state = 0 
grabbed_toy = None
score = 0

# Salınım kontrol değişkenleri
swing_time_offset = random.random() * 1000 
current_swing_amplitude = MAX_SWING_AMPLITUDE
is_swinging = True

toys = []
NUM_TOYS = 8
for _ in range(NUM_TOYS):
    x = random.randint(PLAY_AREA_X_PADDING, WIDTH - PLAY_AREA_X_PADDING - 30)
    y = random.randint(380, PLAY_AREA_Y_MAX - 30)
    img = random.choice(toy_sprites)
    toys.append({"rect": pygame.Rect(x, y, 30, 30), "img": img})

# --- Yardımcı Fonksiyonlar ---
def draw_machine(surface):
    # Dış çerçeve
    pygame.draw.rect(surface, MACHINE_FRAME_COLOR, (20, 100, WIDTH - 40, 500), border_radius=12)
    # Cam alan
    pygame.draw.rect(surface, GLASS_COLOR, (PLAY_AREA_X_PADDING, PLAY_AREA_Y_MIN,
                                             WIDTH - 2 * PLAY_AREA_X_PADDING, 420), border_radius=8)
    # Zemin
    pygame.draw.rect(surface, FLOOR_COLOR, (PLAY_AREA_X_PADDING, PLAY_AREA_Y_MAX - 50,
                                             WIDTH - 2 * PLAY_AREA_X_PADDING, 55), border_radius=6)
    # Gölge efekti 
    glass = pygame.Surface((WIDTH - 80, 400), pygame.SRCALPHA)
    for i in range(0, 400, 2):
        alpha = max(0, 60 - i // 8)
        pygame.draw.line(glass, (255, 255, 255, alpha), (0, i), (WIDTH, i))
    surface.blit(glass, (40, 160))

def draw_prize_zone(surface):
    zone_width, zone_height = 80, 35
    zone_x = (WIDTH - zone_width) // 2
    zone_y = PLAY_AREA_Y_MAX + 20

    zone_rect = pygame.Rect(zone_x, zone_y, zone_width, zone_height)

    pygame.draw.rect(surface, (255, 192, 203), zone_rect, 0, border_radius=6)
    pygame.draw.rect(surface, (150, 0, 150), zone_rect, 3, border_radius=6)

    text = font.render("ÖDÜL", True, (0, 0, 0))
    surface.blit(text, (zone_rect.centerx - text.get_width() // 2, zone_rect.centery - text.get_height() // 2))

def get_claw_jaw_rect(cx, cy):
    jaw_w, jaw_h = 50, 16
    return pygame.Rect(cx - jaw_w // 2, cy + 18, jaw_w, jaw_h)

# --- Oyun Döngüsü ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # --- ZAMANLAYICI OLAY KONTROLÜ ---
        if event.type == TIMER_EVENT and game_state not in [3]:
            time_remaining -= 1
            if time_remaining <= 10 and time_remaining > 0:
                sound_timer.play() # sound_timer (Dummy) çağrılır, ses çıkmaz
            
            if time_remaining <= 0:
                time_remaining = 0
                game_state = 3 
                pygame.mixer.music.stop()
                
        # --- KLAVYE KONTROLLERİ ---
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            if game_state == 0 and len(toys) > 0 and time_remaining > 0:
                game_state = 1
                claw_img = claw_open_img
                is_swinging = False 
                sound_grab.play() # Pençe indirme sesi
    
    keys = pygame.key.get_pressed()

    if game_state == 0:
        claw_img = claw_open_img
        
        # Yatay Hareket ve Salınım Mantığı 
        if keys[pygame.K_LEFT] or keys[pygame.K_RIGHT]:
            is_swinging = False 
            
            if keys[pygame.K_LEFT]:
                claw_base_x -= claw_speed_h
            if keys[pygame.K_RIGHT]:
                claw_base_x += claw_speed_h
        else:
            if not is_swinging:
                current_swing_amplitude = max(0, current_swing_amplitude - 0.5)
                if current_swing_amplitude < MAX_SWING_AMPLITUDE:
                     current_swing_amplitude += 0.5 
                if current_swing_amplitude >= MAX_SWING_AMPLITUDE:
                    is_swinging = True
            
        claw_base_x = max(PLAY_AREA_X_PADDING, min(WIDTH - PLAY_AREA_X_PADDING, claw_base_x))
        
        if is_swinging:
            time_now = (pygame.time.get_ticks() + swing_time_offset) / 300 
            swing_offset = math.sin(time_now) * current_swing_amplitude
            claw_x = claw_base_x + swing_offset 
        else:
            claw_x = claw_base_x
            
    elif game_state == 1:
        claw_y += claw_speed_v
        jaw_rect = get_claw_jaw_rect(claw_x, claw_y)
        hit_toy = None
        for toy in toys:
            if jaw_rect.colliderect(toy["rect"]):
                hit_toy = toy
                break
        
        if hit_toy:
            claw_img = claw_closed_img
            if random.random() < GRAB_SUCCESS_CHANCE:
                grabbed_toy = hit_toy
                # sound_grab tekrar çağrılabilir, ancak hareket başlangıcında çaldık
            else:
                sound_drop.play() # Başarısız yakalama sesi
            game_state = 2
        elif claw_y >= PLAY_AREA_Y_MAX:
            claw_y = PLAY_AREA_Y_MAX
            claw_img = claw_closed_img
            game_state = 2
            sound_drop.play() # Boş inme ve geri dönme sesi

    elif game_state == 2:
        claw_y -= claw_speed_v
        if grabbed_toy:
            grabbed_toy["rect"].x = claw_x - 15
            grabbed_toy["rect"].y = claw_y + 20
            
        if claw_y <= CLAW_START_Y:
            claw_y = CLAW_START_Y
            if time_remaining > 0:
                 game_state = 0 
            claw_img = claw_open_img
            current_swing_amplitude = MAX_SWING_AMPLITUDE
            is_swinging = True
            
            if grabbed_toy:
                prize_zone_x_min = (WIDTH - 80) // 2
                prize_zone_x_max = (WIDTH + 80) // 2
                
                if prize_zone_x_min <= claw_x <= prize_zone_x_max:
                    toys.remove(grabbed_toy)
                    score += 10
                    sound_win.play() # Kazanma sesi
                    if len(toys) == 0:
                        game_state = 3 
                        pygame.mixer.music.stop()
                else:
                    grabbed_toy["rect"].y = PLAY_AREA_Y_MAX - 30
                    sound_drop.play() # Oyuncak düşürme sesi
                grabbed_toy = None

    # --- Çizimler ---
    screen.fill(BACKGROUND_COLOR) 
    draw_machine(screen)
    draw_prize_zone(screen)

    # Oyuncaklar
    for toy in toys:
        shadow = pygame.Surface((30, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 50), shadow.get_rect())
        screen.blit(shadow, (toy["rect"].x, toy["rect"].y + 25))
        screen.blit(toy["img"], (toy["rect"].x, toy["rect"].y))

    # İp ve Pençe Çizimi
    pygame.draw.line(screen, (120, 120, 120),
                     (claw_base_x, 0),
                     (claw_x, claw_y - 20), 4)

    screen.blit(claw_img, (claw_x - claw_img.get_width() // 2,
                           claw_y - claw_img.get_height() // 2))


    # --- Üst Panel, Skor ve Zamanlayıcı ---
    pygame.draw.rect(screen, PANEL_COLOR, (0, 0, WIDTH, 40))
    
    # Skor
    score_text = font.render(f"SKOR: {score}", True, TEXT_COLOR)
    screen.blit(score_text, (20, 10))
    
    # Zamanlayıcı
    timer_color = TIMER_COLOR if time_remaining <= 10 else TEXT_COLOR
    timer_text = font.render(f"SÜRE: {time_remaining:02d}", True, timer_color)
    screen.blit(timer_text, (WIDTH - timer_text.get_width() - 20, 10))

    # Kontrol yazısı
    if game_state == 0 and time_remaining > 0:
        info_text = "← → (Hareket) | SPACE (Yakala)"
        if is_swinging:
            info_text = f"SALINIM! - {info_text}"
        
        info = font.render(info_text, True, TEXT_COLOR)
        screen.blit(info, (WIDTH // 2 - info.get_width() // 2, HEIGHT - 40))

    # --- Oyun Sonu Ekranı ---
    if game_state == 3:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150)) 
        screen.blit(overlay, (0, 0))
        
        final_message = "OYUN BİTTİ - SÜRE DOLDU!"
        if len(toys) == 0:
             final_message = "TEBRİKLER! TÜM OYUNCAKLARI YAKALADIN!"

        win_text = large_font.render(final_message, True, (255, 255, 0))
        score_final = large_font.render(f"FİNAL SKOR: {score}", True, (255, 255, 255))
        
        screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 40))
        screen.blit(score_final, (WIDTH // 2 - score_final.get_width() // 2, HEIGHT // 2 + 20))
        
        pygame.display.flip()
        pygame.time.wait(2000) 
        running = False


    pygame.display.flip()
    clock.tick(30)
    
pygame.quit()
print(f"Oyun bitti. Final skor: {score}")