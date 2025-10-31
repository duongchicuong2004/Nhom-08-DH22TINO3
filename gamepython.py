import pygame, random, sys, json, os, math

# === Đường dẫn thư mục ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RANK_FILE = os.path.join(BASE_DIR, "ranking.json")
show_settings = False
# === Lưu & đọc bảng xếp hạng ===
def load_ranking():
    if os.path.exists(RANK_FILE):
        try:
            with open(RANK_FILE, "r", encoding="utf-8") as f:
                data = f.read().strip()
                if not data:
                    return []
                return json.loads(data)
        except Exception:
            return []
    return []

def save_ranking(ranking):
    with open(RANK_FILE, "w", encoding="utf-8") as f:
        json.dump(ranking, f, indent=4, ensure_ascii=False)

def nhap_ten_nguoi_choi(man_hinh, font_big, font):
    ten = ""
    active = True
    input_active = False
    cursor_visible = True
    cursor_timer = 0
    clock = pygame.time.Clock()

    SCREEN_W, SCREEN_H = man_hinh.get_size()

    # Tạo surface overlay một lần; nhưng background sẽ được vẽ lại mỗi frame
    overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))

    box_w, box_h = 520, 260
    box_x = (SCREEN_W - box_w) // 2
    box_y = (SCREEN_H - box_h) // 2
    box_rect = pygame.Rect(box_x, box_y, box_w, box_h)

    btn_w, btn_h = 160, 54
    btn_rect = pygame.Rect(box_x + (box_w-btn_w)//2, box_y + box_h - btn_h - 28, btn_w, btn_h)

    input_rect = pygame.Rect(box_x + 38, box_y + 88, box_w - 76, 54)

    while active:
        dt = clock.tick(30)
        cursor_timer += dt
        if cursor_timer >= 500:  # 0.5s nháy 1 lần
            cursor_visible = not cursor_visible
            cursor_timer = 0

        # Vẽ lại background mỗi frame (ảnh datten hoặc gradient fallback)
        if name_bg:
            man_hinh.blit(name_bg, (0, 0))
        else:
            ve_gradient(man_hinh, (30, 40, 50), (60, 80, 100))

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if ev.type == pygame.MOUSEBUTTONDOWN:
                if input_rect.collidepoint(ev.pos):
                    input_active = True
                else:
                    input_active = False

                if btn_rect.collidepoint(ev.pos):
                    return ten.strip() or "Người chơi"

            if ev.type == pygame.KEYDOWN and input_active:
                if ev.key == pygame.K_RETURN:
                    return ten.strip() or "Người chơi"
                elif ev.key == pygame.K_BACKSPACE:
                    ten = ten[:-1]
                else:
                    if len(ten) < 12 and ev.unicode.isprintable():
                        ten += ev.unicode

        # --- Vẽ giao diện ---
        man_hinh.blit(overlay, (0, 0))

        shadow_rect = box_rect.move(6, 8)
        pygame.draw.rect(man_hinh, (0, 0, 0, 60), shadow_rect, border_radius=22)
        pygame.draw.rect(man_hinh, (245, 245, 255), box_rect, border_radius=22)
        pygame.draw.rect(man_hinh, (200, 200, 220), box_rect, width=3, border_radius=22)

        text_title = font_big.render("Nhập tên người chơi", True, (255, 220, 80))
        man_hinh.blit(text_title, (box_x + (box_w - text_title.get_width()) // 2, box_y + 28))

        # Ô nhập tên
        color_bg = (255, 255, 255) if input_active else (235, 235, 235)
        pygame.draw.rect(man_hinh, color_bg, input_rect, border_radius=12)
        pygame.draw.rect(man_hinh, (180, 180, 180), input_rect, width=2, border_radius=12)

        text_surface = font_big.render(ten or "Nhập tên tại đây...", True,
                                       (80, 80, 80) if ten else (180, 180, 180))
        man_hinh.blit(text_surface, (input_rect.x + 16, input_rect.y + 8))

        # Con trỏ nháy
        if input_active and cursor_visible:
            cursor_x = input_rect.x + 16 + text_surface.get_width() + 2
            cursor_y = input_rect.y + 10
            pygame.draw.line(man_hinh, (80, 80, 80),
                             (cursor_x, cursor_y),
                             (cursor_x, cursor_y + text_surface.get_height() - 6), 2)

        # Hint
        text_hint = font.render("Nhấn Enter hoặc bấm nút để xác nhận", True, (90, 90, 90))
        man_hinh.blit(text_hint, (box_x + (box_w - text_hint.get_width()) // 2, btn_rect.y - 30))

        # Nút xác nhận
        mouse_over_btn = btn_rect.collidepoint(pygame.mouse.get_pos())
        btn_color = (255, 206, 86) if mouse_over_btn else (230, 200, 80)
        pygame.draw.rect(man_hinh, btn_color, btn_rect, border_radius=14)
        pygame.draw.rect(man_hinh, (180, 160, 60), btn_rect, width=2, border_radius=14)
        btn_text = font_big.render("Xác nhận", True, (60, 60, 60))
        man_hinh.blit(btn_text, (btn_rect.x + (btn_w - btn_text.get_width()) // 2,
                                 btn_rect.y + (btn_h - btn_text.get_height()) // 2))

        pygame.display.flip()

    return ten.strip() or "Người chơi"

pygame.mixer.init()

# --- Âm thanh ---
sound_place = pygame.mixer.Sound(os.path.join(BASE_DIR, "âmthanh", "datblock_moi.mp3"))
sound_clear = pygame.mixer.Sound(os.path.join(BASE_DIR, "âmthanh", "Xoa_block.mp3"))
pygame.mixer.music.load(os.path.join(BASE_DIR, "âmthanh", "nhac_nen.mp3"))
pygame.mixer.music.set_volume(0.4)
pygame.mixer.music.play(-1)  # Loop vô hạn
music_on = True

# --- Âm thanh combo ---
try:
    combo_2_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "âmthanh", "combo2.mp3"))
    combo_3_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "âmthanh", "combo3.mp3"))
except Exception:
    combo_2_sound = combo_3_sound = None
if not music_on:
    pygame.mixer.music.pause()

effect_on = True

# Combo sound (khi xóa 3 lần liên tiếp)
try:
    combo_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "âmthanh", "combo.mp3"))
except Exception:
    combo_sound = None

# Game over sound
try:
    # try common names
    gameover_sound = None
    for name in ("gameover.mp3", "game-over.mp3", "game-over-39-199830.mp3", "game-over-39-199830.mp3"):
        path = os.path.join(BASE_DIR, "âmthanh", name)
        if os.path.exists(path):
            gameover_sound = pygame.mixer.Sound(path)
            break
    # fallback: attempt to load generic file
    if gameover_sound is None:
        gameover_sound = pygame.mixer.Sound(os.path.join(BASE_DIR, "âmthanh", "gameover.mp3"))
except Exception:
    gameover_sound = None

# --- Hình ảnh (load raw; will scale to window later preserving aspect) ---
try:
    background_img_raw = pygame.image.load(os.path.join(BASE_DIR, "hình ảnh", "bg.jpg"))
except Exception:
    background_img_raw = None
try:
    name_bg_raw = pygame.image.load(os.path.join(BASE_DIR, "hình ảnh", "datten.jpg"))
except Exception:
    name_bg_raw = None
try:
    gameover_bg_raw = pygame.image.load(os.path.join(BASE_DIR, "hình ảnh", "background_gameover.jpg"))
except Exception:
    gameover_bg_raw = None

if name_bg_raw:
    print("Loaded name background: datten.jpg")

# module-level final images (will be set in main())
background_img = None
name_bg = None
gameover_bg = None


def scale_preserve_aspect_and_center(img, target_w, target_h):
    """Scale `img` to fit inside (target_w,target_h) preserving aspect ratio.
    Returns a surface of size (target_w,target_h) with the scaled image centered (letterbox)."""
    if img is None:
        return None
    iw, ih = img.get_size()
    scale = max(target_w / iw, target_h / ih)
    new_w = max(1, int(iw * scale + 0.5))
    new_h = max(1, int(ih * scale + 0.5))
    try:
        scaled = pygame.transform.smoothscale(img, (new_w, new_h))
    except Exception:
        scaled = pygame.transform.scale(img, (new_w, new_h))
    # Tính offset crop để luôn căn giữa, không để lộ pixel nền
    x = (target_w - new_w) // 2
    y = (target_h - new_h) // 2
    # Nếu offset dương (ảnh nhỏ hơn màn hình), ép về 0 để không lộ nền
    if x > 0:
        x = 0
    if y > 0:
        y = 0

    # Tạo surface đúng kích thước màn hình
    surf = pygame.Surface((target_w, target_h)).convert()
    # Blit ảnh đã scale, crop phần dư
    surf.blit(scaled, (x, y))
    return surf

def ve_gradient(man_hinh, mau_tren, mau_duoi):
    h = man_hinh.get_height()
    w = man_hinh.get_width()
    for y in range(h):
        ti_le = y / h
        r = int(mau_tren[0] * (1 - ti_le) + mau_duoi[0] * ti_le)
        g = int(mau_tren[1] * (1 - ti_le) + mau_duoi[1] * ti_le)
        b = int(mau_tren[2] * (1 - ti_le) + mau_duoi[2] * ti_le)
        pygame.draw.line(man_hinh, (r, g, b), (0, y), (w, y))

# =========================
# Cau hinh
# =========================
LUOI_KICH_THUOC = 8
O_KICH_THUOC = 42   # <-- giảm kích thước ô để lưới nhỏ hơn
KHE_O = 4
LE_MAN_HINH = 20
HUD_CAO = 200
HUD_SCALE = 0.80
MAU_NEN = (20, 24, 28)
MAU_LUOI = (34, 39, 46)
MAU_VIEN_LUOI = (64, 72, 84)
DO_DAY_VIEN = 6
MAU_O_TRONG = (48, 55, 66)
MAU_BONG = (120, 220, 160)
MAU_CHU = (230, 235, 243)
MAU_DO_XAU = (220, 80, 80)
MAU_VANG = (255, 206, 86)
FPS = 60
HS_FILE = "highscore.json"

HINH_DANGS = [
    # 1 ô
    [(0,0)],

    # 2 ô
    [(0,0),(1,0)],
    [(0,0),(0,1)],

    # 3 ô
    [(0,0),(1,0),(2,0)],
    [(0,0),(0,1),(0,2)],
    [(0,0),(1,0),(1,1)],
    [(1,0),(0,1),(1,1)],

    # 4 ô
    [(0,0),(1,0),(2,0),(3,0)],
    [(0,0),(0,1),(0,2),(0,3)],
    [(0,0),(1,0),(0,1),(1,1)],
    [(0,0),(1,0),(1,1),(2,1)],
    [(1,0),(0,1),(1,1),(2,0)],
    [(0,0),(1,0),(2,0),(2,1)],
    [(0,1),(1,1),(2,1),(0,0)],

    #3x3
    [(0,0),(1,0),(2,0),
     (0,1),(1,1),(2,1),
     (0,2),(1,2),(2,2),]
]


PALETTE = [
    (220, 60, 60),     # Đỏ
    (250, 180, 40),    # Vàng cam
    (90, 200, 100),    # Xanh lá
    (70, 150, 255),    # Xanh dương
    (160, 80, 255),    # Tím
    (255, 120, 200),   # Hồng
]

# =========================
# High score helpers
# =========================
def load_high_score():
    try:
        if os.path.exists(HS_FILE):
            with open(HS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return int(data.get("high_score", 0))
    except Exception:
        pass
    return 0

def save_high_score(score):
    try:
        with open(HS_FILE, "w", encoding="utf-8") as f:
            json.dump({"high_score": int(score)}, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

# =========================
# Tien ich
# =========================
def kich_thuoc_hinh(shape):
    mx = max(x for x,_ in shape)
    my = max(y for _,y in shape)
    return mx+1, my+1

def kich_thuoc_luoi_px():
    w = LUOI_KICH_THUOC*O_KICH_THUOC + (LUOI_KICH_THUOC-1)*KHE_O
    h = LUOI_KICH_THUOC*O_KICH_THUOC + (LUOI_KICH_THUOC-1)*KHE_O
    return w, h

def hcn_luoi_can_giua(screen_w, screen_h):
    grid_w, grid_h = kich_thuoc_luoi_px()
    top_area_h = screen_h - HUD_CAO - LE_MAN_HINH
    top_y = max(LE_MAN_HINH, (top_area_h - grid_h)//2)
    left_x = (screen_w - grid_w)//2
    return pygame.Rect(left_x, top_y, grid_w, grid_h)

def pixel_thanh_o(px, py, gr):
    if not gr.collidepoint(px, py): return None
    x = px - gr.x; y = py - gr.y
    buoc = O_KICH_THUOC + KHE_O
    cx = x // buoc; cy = y // buoc
    if (x % buoc) >= O_KICH_THUOC or (y % buoc) >= O_KICH_THUOC: return None
    cx = int(cx); cy = int(cy)
    if 0 <= cx < LUOI_KICH_THUOC and 0 <= cy < LUOI_KICH_THUOC: return cx, cy
    return None

def co_the_dat(ban_co, shape, goc):
    ox, oy = goc
    for (sx, sy) in shape:
        x, y = ox + sx, oy + sy
        if not (0 <= x < LUOI_KICH_THUOC and 0 <= y < LUOI_KICH_THUOC): return False
        if ban_co[y][x] != 0: return False
    return True

def dat_mieng(ban_co, shape, goc, chi_so_mau):
    ox, oy = goc
    for (sx, sy) in shape:
        x, y = ox + sx, oy + sy
        ban_co[y][x] = chi_so_mau + 1

def dong_cot_day(ban_co):
    rows = [r for r in range(LUOI_KICH_THUOC) if all(ban_co[r][c] != 0 for c in range(LUOI_KICH_THUOC))]
    cols = [c for c in range(LUOI_KICH_THUOC) if all(ban_co[r][c] != 0 for r in range(LUOI_KICH_THUOC))]
    return rows, cols

def xoa_dong_cot(ban_co, rows, cols):
    dem = 0
    for r in rows:
        for c in range(LUOI_KICH_THUOC):
            ban_co[r][c] = 0; dem += 1
    for c in cols:
        for r in range(LUOI_KICH_THUOC):
            ban_co[r][c] = 0; dem += 1
    return dem

def con_nuoc_di(ban_co, slots):
    for slot in slots:
        p = slot["piece"]
        for y in range(LUOI_KICH_THUOC):
            for x in range(LUOI_KICH_THUOC):
                if co_the_dat(ban_co, p.shape, (x,y)):
                    return True
    return False

# =========================
# Lop MiengGhep (co 2 che do: HUD scale & FULL size)
# =========================
class MiengGhep:
    def __init__(self, shape, mau):
        self.shape = shape[:]                # Danh sách tọa độ ô [(x, y), ...]
        self.mau = mau                       # Màu (R, G, B)
        self.dang_keo = False
        self.offset_full = (0, 0)

        sx, sy = kich_thuoc_hinh(self.shape)
        self.rong_full = sx * O_KICH_THUOC + (sx - 1) * KHE_O
        self.cao_full = sy * O_KICH_THUOC + (sy - 1) * KHE_O
        self.rong_hud = int(self.rong_full * HUD_SCALE)
        self.cao_hud = int(self.cao_full * HUD_SCALE)

        self.vitri = (0, 0)
        self.vitri_mac_dinh = (0, 0)
        self.che_do_full = False

    def current_rect(self):
        x, y = self.vitri
        if self.che_do_full:
            return pygame.Rect(x, y, self.rong_full, self.cao_full)
        else:
            return pygame.Rect(x, y, self.rong_hud, self.cao_hud)

    def ve(self, man_hinh, alpha=255):
        x0, y0 = self.vitri

        # Kích thước và khoảng cách tùy theo chế độ
        if self.che_do_full:
            size = O_KICH_THUOC
            gap = KHE_O
        else:
            size = int(O_KICH_THUOC * HUD_SCALE)
            gap = max(1, int(KHE_O * HUD_SCALE))

        # Tính lại kích thước surface đủ chứa toàn bộ shape
        max_x = max([p[0] for p in self.shape])
        max_y = max([p[1] for p in self.shape])
        rong = (max_x + 1) * (size + gap)
        cao = (max_y + 1) * (size + gap)

        s = pygame.Surface((rong, cao), pygame.SRCALPHA)

        # Vẽ từng ô trong shape
        for (sx, sy) in self.shape:
            rx = sx * (size + gap)
            ry = sy * (size + gap)
            rect = pygame.Rect(rx, ry, size, size)
            mau = self.mau

            # --- Bóng đổ mềm (dưới phải) ---
            shadow_rect = rect.move(4, 4)
            shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            pygame.draw.rect(shadow, (0, 0, 0, 100), shadow.get_rect(), border_radius=8)
            s.blit(shadow, shadow_rect.topleft)

            # --- Nền block với gradient dọc (sáng trên, tối dưới) ---
            surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            for y in range(rect.height):
                t = y / rect.height
                grad_color = (
                    int(mau[0] * (0.9 - 0.3 * t)),
                    int(mau[1] * (0.9 - 0.3 * t)),
                    int(mau[2] * (0.9 - 0.3 * t)),
                    alpha
                )
                pygame.draw.line(surface, grad_color, (0, y), (rect.width, y))
            s.blit(surface, rect.topleft)

            # --- Ánh sáng đổ xiên (trái trên → phải dưới) ---
            highlight = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            for i in range(rect.width):
                a = int(90 * (1 - i / rect.width))
                pygame.draw.line(
                    highlight,
                    (255, 255, 255, a),
                    (i - 6, 0),
                    (i + rect.height, rect.height),
                    2
                )
            s.blit(highlight, rect.topleft)

            # --- Viền tối mềm quanh block (tạo chiều sâu) ---
            edge = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
            for j in range(4):
                a = 70 - j * 15
                pygame.draw.rect(
                    edge,
                    (0, 0, 0, a),
                    (j, j, rect.width - j * 2, rect.height - j * 2),
                    width=1,
                    border_radius=8
                )
            s.blit(edge, rect.topleft)

        # Hiển thị toàn bộ shape
        man_hinh.blit(s, (x0, y0))

# =========================
# Bo bai & HUD layout
# =========================
def tao_mieng(diem_hien_tai=0):
    ds = HINH_DANGS[:]
    # Dưới 300: xuất hiện tất cả
    if diem_hien_tai < 300:
        pass
    # Dưới 500: ẩn block 1 và 2
    elif diem_hien_tai < 500:
        ds = ds[2:]
    # Dưới 1000: ẩn block 1,2,3
    elif diem_hien_tai < 1000:
        ds = ds[3:]
    return MiengGhep(random.choice(ds), random.choice(PALETTE))

def tao_bo_bai(diem_hien_tai=0):
    return [ {"piece": tao_mieng(diem_hien_tai), "used": False} for _ in range(3) ]

def sap_xep_tren_hud(bo_bai, screen_w, gr):
    spacing_min, spacing_max = 28, 64
    total_pieces_w = sum(slot["piece"].rong_hud for slot in bo_bai)
    n = len(bo_bai)
    hud_left, hud_right = LE_MAN_HINH, screen_w - LE_MAN_HINH
    hud_w = hud_right - hud_left
    spacing_between = (hud_w - total_pieces_w) // max(1, (n + 1))
    spacing_between = max(spacing_min, min(spacing_max, spacing_between))
    total_block = total_pieces_w + spacing_between * (n - 1)
    start_x = hud_left + (hud_w - total_block) // 2
    y = gr.bottom + max(12, (HUD_CAO - max(slot["piece"].cao_hud for slot in bo_bai)) // 2)

    x = start_x
    for slot in bo_bai:
        p = slot["piece"]
        if not p.dang_keo:
            p.che_do_full = False
            p.vitri = (x, y)
            p.vitri_mac_dinh = (x, y)
        x += p.rong_hud + spacing_between

# =========================
# Ve luoi + vien + ban co
# =========================
def ve_luoi_trong(man_hinh, gr):
    vien = gr.inflate(DO_DAY_VIEN*2, DO_DAY_VIEN*2)

    # Bóng đổ cho viền (đậm hơn và lệch nhẹ)
    vien_shadow = vien.copy().move(6, 6)
    pygame.draw.rect(man_hinh, (0, 0, 0), vien_shadow, border_radius=16)

    # Viền chính (màu sáng hơn ở góc trên trái → giả ánh sáng chiếu)
    pygame.draw.rect(man_hinh, (80, 80, 90), vien, border_radius=14)
    pygame.draw.rect(man_hinh, MAU_LUOI, gr, border_radius=12)

    # Vẽ các ô lưới 3D (nổi nhẹ)
    for r in range(LUOI_KICH_THUOC):
        for c in range(LUOI_KICH_THUOC):
            px = gr.x + c*(O_KICH_THUOC + KHE_O)
            py = gr.y + r*(O_KICH_THUOC + KHE_O)
            rect = pygame.Rect(px, py, O_KICH_THUOC, O_KICH_THUOC)

            # Tạo bóng đổ (giả lập ánh sáng trên trái)
            shadow_rect = rect.move(3, 3)
            pygame.draw.rect(man_hinh, (0, 0, 0, 60), shadow_rect, border_radius=8)

            # Ô chính
            pygame.draw.rect(man_hinh, MAU_O_TRONG, rect, border_radius=8)

            # Vẽ viền sáng để tạo chiều sâu
            border_color = (
                min(255, MAU_O_TRONG[0] + 50),
                min(255, MAU_O_TRONG[1] + 50),
                min(255, MAU_O_TRONG[2] + 50)
            )
            pygame.draw.line(man_hinh, border_color, rect.topleft, (rect.right - 2, rect.top), 2)
            pygame.draw.line(man_hinh, border_color, rect.topleft, (rect.left, rect.bottom - 2), 2)


def ve_o_da_to(man_hinh, ban_co, gr):
    for r in range(LUOI_KICH_THUOC):
        for c in range(LUOI_KICH_THUOC):
            val = ban_co[r][c]
            if val:
                px = gr.x + c * (O_KICH_THUOC + KHE_O)
                py = gr.y + r * (O_KICH_THUOC + KHE_O)
                rect = pygame.Rect(px, py, O_KICH_THUOC, O_KICH_THUOC)

                mau = PALETTE[(val - 1) % len(PALETTE)]

                # --- Bóng đổ mềm (dưới phải) ---
                shadow_rect = rect.move(5, 5)
                shadow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                pygame.draw.rect(shadow, (0, 0, 0, 120), shadow.get_rect(), border_radius=8)
                man_hinh.blit(shadow, shadow_rect.topleft)

                # --- Nền block với gradient dọc (sáng trên, tối dưới) ---
                surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                for y in range(rect.height):
                    t = y / rect.height
                    grad_color = (
                        int(mau[0] * (0.9 - 0.3 * t)),
                        int(mau[1] * (0.9 - 0.3 * t)),
                        int(mau[2] * (0.9 - 0.3 * t)),
                        255
                    )
                    pygame.draw.line(surface, grad_color, (0, y), (rect.width, y))
                man_hinh.blit(surface, rect.topleft)

                # --- Ánh sáng đổ xiên (từ trái trên xuống phải dưới) ---
                highlight = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                for i in range(rect.width):
                    alpha = int(100 * (1 - i / rect.width))
                    pygame.draw.line(
                        highlight,
                        (255, 255, 255, alpha),
                        (i - 8, 0),
                        (i + rect.height, rect.height),
                        3
                    )
                man_hinh.blit(highlight, rect.topleft)

                # --- Viền tối mềm quanh block (tạo chiều sâu) ---
                edge = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                for j in range(5):
                    alpha = 80 - j * 15
                    pygame.draw.rect(
                        edge,
                        (0, 0, 0, alpha),
                        (j, j, rect.width - j * 2, rect.height - j * 2),
                        width=1,
                        border_radius=8
                    )
                man_hinh.blit(edge, rect.topleft)

def ve_chu(man_hinh, font, text, x, y, mau=(255, 255, 255), can_giua=False):
    surf = font.render(text, True, mau)
    rect = surf.get_rect()
    if can_giua:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    man_hinh.blit(surf, rect)

# =========================
# Man hinh GAME OVER
# =========================
def render_game_over(man_hinh, screen_w, screen_h, font_big, font, score, high_score):
    # Vẽ background gameover
    if gameover_bg:
        man_hinh.blit(gameover_bg, (0, 0))
    else:
        # Fallback to gradient if no background
        ve_gradient(man_hinh, (40, 20, 20), (80, 30, 30))

    # Dim background
    overlay = pygame.Surface((screen_w, screen_h), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    man_hinh.blit(overlay, (0, 0))

    # Panel chính ở giữa
    panel_w, panel_h = min(700, screen_w-80), min(420, screen_h-120)
    panel_x = (screen_w - panel_w)//2
    panel_y = (screen_h - panel_h)//2
    panel_rect = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
    pygame.draw.rect(man_hinh, (30,30,36), panel_rect, border_radius=14)
    pygame.draw.rect(man_hinh, (60,60,70), panel_rect.inflate(-6, -6), 2, border_radius=12)

    # Title
    title_surf = font_big.render("GAME OVER", True, MAU_DO_XAU)
    title_rect = title_surf.get_rect(center=(screen_w//2, panel_y + 48))
    # shadow
    man_hinh.blit(font_big.render("GAME OVER", True, (10,10,10)), (title_rect.x+2, title_rect.y+2))
    man_hinh.blit(title_surf, title_rect)

    score_text = f"Điểm đạt được: {score}"
    score_surf = font.render(score_text, True, MAU_VANG)  # nhỏ hơn
    score_rect = score_surf.get_rect(center=(screen_w//2, panel_y + 110))  # cao hơn tí
    man_hinh.blit(score_surf, score_rect)


    hs_text = f"Điểm cao nhất: {high_score}"
    hs_surf = font.render(hs_text, True, MAU_VANG)
    hs_rect = hs_surf.get_rect(center=(screen_w//2, panel_y + 160))
    man_hinh.blit(hs_surf, hs_rect)

    # Nút hành động (chơi lại / thoát)
    btn_w, btn_h = 180, 44
    btn_x = screen_w//2 - btn_w - 12
    btn_y = panel_y + panel_h - 80
    retry_rect = pygame.Rect(btn_x, btn_y, btn_w, btn_h)
    quit_rect = pygame.Rect(screen_w//2 + 12, btn_y, btn_w, btn_h)
    pygame.draw.rect(man_hinh, (80,140,240), retry_rect, border_radius=8)
    pygame.draw.rect(man_hinh, (120,120,120), quit_rect, border_radius=8)
    # center text on buttons
    ve_chu(man_hinh, font, "Chơi lại", retry_rect.centerx, retry_rect.centery-6, (255,255,255), can_giua=True)
    ve_chu(man_hinh, font, "(Enter / R)", retry_rect.centerx, retry_rect.centery+12, (230,230,230), can_giua=True)
    ve_chu(man_hinh, font, "Thoát", quit_rect.centerx, quit_rect.centery-6, (255,255,255), can_giua=True)
    ve_chu(man_hinh, font, "(Esc)", quit_rect.centerx, quit_rect.centery+12, (230,230,230), can_giua=True)

    # Bảng xếp hạng nhỏ bên phải trong panel
    ranking = load_ranking()
    top_scores = sorted(ranking, key=lambda x: x["score"], reverse=True)[:5]
    list_x = panel_x + 24
    list_y = panel_y + 160  # moved up from 200 to 160 to make leaderboard higher
    ve_chu(man_hinh, font, "🏆 TOP 5", list_x, list_y, MAU_VANG)
    for i, item in enumerate(top_scores):
        name = item.get("name", "-")
        sc = item.get("score", 0)
        ve_chu(man_hinh, font, f"{i+1}. {name} - {sc}", list_x, list_y + 26*(i+1), MAU_CHU)

    pygame.display.flip()

def ve_bang_xep_hang(man_hinh, font, diem_hien_tai, high_score):
    top_scores = sorted([diem_hien_tai, high_score], reverse=True)[:3]
    x = 20; y = 80
    ve_chu(man_hinh, font, "BẢNG XẾP HẠNG:", x, y, MAU_VANG)
    for i, s in enumerate(top_scores):
        ve_chu(man_hinh, font, f"{i+1}. {s}", x+30, y + 30*(i+1), MAU_CHU)
# =========================
# Hiệu ứng hạt (particle) 
# =========================
class HatHieuUng:
    def __init__(self, x, y, mau, van_toc=(0,0)):
        self.x = x
        self.y = y
        self.mau = mau 
        self.van_toc_x = van_toc[0] 
        self.van_toc_y = van_toc[1]
        self.kich_thuoc = random.randint(4, 8)
        self.toc_do_giam = 0.95
        self.trong_luc = 0.3
        self.tg_song = 60  # số frame tồn tại

    def cap_nhat(self):
        self.x += self.van_toc_x
        self.y += self.van_toc_y
        self.van_toc_y += self.trong_luc
        self.van_toc_x *= self.toc_do_giam
        self.van_toc_y *= self.toc_do_giam
        self.tg_song -= 1
        return self.tg_song > 0

    def ve(self, man_hinh):
        # Vẽ hạt với độ trong suốt dựa trên thời gian sống
        alpha = int(255 * (self.tg_song / 60))
        surface = pygame.Surface((self.kich_thuoc, self.kich_thuoc), pygame.SRCALPHA)
        pygame.draw.circle(surface, (*self.mau, alpha), 
                       (self.kich_thuoc//2, self.kich_thuoc//2), 
                       self.kich_thuoc//2)
        man_hinh.blit(surface, (int(self.x), int(self.y)))

class ComboHieuUng:
    def __init__(self, x, y, combo):
        self.x = x
        self.y = y
        self.combo = combo
        self.tg_song = 90  # Hiển thị trong 1.5 giây (90 frames ở 60fps)
        self.mau = (255, 220, 60)  # Màu vàng
        self.ti_le = 0  # Tỉ lệ phóng to/thu nhỏ
        
    def cap_nhat(self):
        self.tg_song -= 1
        # Hiệu ứng phóng to rồi thu nhỏ
        if self.tg_song > 75:  # 0.25s đầu
            self.ti_le = (90 - self.tg_song) / 15  # Phóng to
        else:
            self.ti_le = self.tg_song / 75  # Thu nhỏ dần
        return self.tg_song > 0

    def ve(self, man_hinh, font_big):
        if self.tg_song <= 0: return
        
        text = f"COMBO x{self.combo}!"
        alpha = int(255 * self.ti_le)
        
        # Tạo surface với alpha
        text_surf = font_big.render(text, True, (*self.mau, 255))
        size = text_surf.get_size()
        scaled_size = (int(size[0] * (1 + (1-self.ti_le))), 
                      int(size[1] * (1 + (1-self.ti_le))))
        
        if scaled_size[0] > 0 and scaled_size[1] > 0:  # Tránh lỗi scale về 0
            text_surf = pygame.transform.scale(text_surf, scaled_size)
        
        # Surface trong suốt để vẽ text
        alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)
        alpha_surf.fill((255, 255, 255, alpha))
        text_surf.blit(alpha_surf, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
        
        # Vẽ text đã scale với anchor ở giữa
        dest_x = self.x - text_surf.get_width()//2
        dest_y = self.y - text_surf.get_height()//2
        man_hinh.blit(text_surf, (dest_x, dest_y))

# =========================
# Game loop  
# =========================
def main():
    # Gợi ý: mỗi ván 3 lần
    goi_y_con_lai = 3
    goi_y_bong = []  # danh sách ô sẽ highlight khi gợi ý
    goi_y_slot_idx = None
    goi_y_timer = 0  # thời gian còn lại để hiển thị gợi ý (ms)
    global music_on, effect_on, show_settings
    pygame.init()
    pygame.display.set_caption("Block Blast 8x8 (Tieng Viet)")
    font = pygame.font.SysFont("consolas", 20)
    font_big = pygame.font.SysFont("consolas", 32, bold=True)
    font_hud_title = pygame.font.SysFont("consolas", 28, bold=True)

    grid_w, grid_h = kich_thuoc_luoi_px()
    SCREEN_W = max(grid_w + 2*LE_MAN_HINH, 900)   # <-- tăng chiều rộng tối thiểu
    SCREEN_H = grid_h + HUD_CAO + 2*LE_MAN_HINH
    man_hinh = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    clock = pygame.time.Clock()

    # Scale raw background images to window size preserving aspect ratio
    global background_img, name_bg, gameover_bg
    try:
        background_img = scale_preserve_aspect_and_center(background_img_raw, SCREEN_W, SCREEN_H) if 'background_img_raw' in globals() else None
    except Exception:
        background_img = None
    try:
        name_bg = scale_preserve_aspect_and_center(name_bg_raw, SCREEN_W, SCREEN_H) if 'name_bg_raw' in globals() else None
    except Exception:
        name_bg = None
    try:
        gameover_bg = scale_preserve_aspect_and_center(gameover_bg_raw, SCREEN_W, SCREEN_H) if 'gameover_bg_raw' in globals() else None
    except Exception:
        gameover_bg = None

    # Trang thai
    STATE = "menu"   # "menu" | "play" | "over" | "settings"
    high_score = load_high_score()

    def ve_menu_chinh(man_hinh, font_big, font, show_settings=False, music_on=True, effect_on=True):
        # Vẽ background và overlay tối
        if background_img:
            man_hinh.blit(background_img, (0, 0))
        else:
            ve_gradient(man_hinh, (15, 32, 39), (44, 83, 100))

        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        man_hinh.blit(overlay, (0, 0))

        # Panel chính chứa menu
        panel_w, panel_h = 500, 400
        panel_x = (SCREEN_W - panel_w) // 2
        panel_y = (SCREEN_H - panel_h) // 2
        panel = pygame.Rect(panel_x, panel_y, panel_w, panel_h)

        # Vẽ panel với viền và bóng
        shadow = panel.copy().move(8, 8)
        pygame.draw.rect(man_hinh, (0, 0, 0, 100), shadow, border_radius=20)
        pygame.draw.rect(man_hinh, (40, 45, 50), panel, border_radius=20)
        pygame.draw.rect(man_hinh, (60, 65, 70), panel, width=2, border_radius=20)

        # Tiêu đề game
        title = font_big.render("BLOCK BLAST", True, MAU_VANG)
        subtitle = font.render("Chào mừng đến với trò chơi!", True, MAU_CHU)
        man_hinh.blit(title, (panel_x + (panel_w - title.get_width()) // 2, panel_y + 40))
        man_hinh.blit(subtitle, (panel_x + (panel_w - subtitle.get_width()) // 2, panel_y + 90))

        # Các nút menu
        btn_w, btn_h = 200, 50
        btn_x = panel_x + (panel_w - btn_w) // 2
        start_y = panel_y + 150
        spacing = 70  # Khoảng cách giữa các nút

        buttons = []
        labels = ["Bắt đầu chơi", "Cài đặt", "Thoát"]
        
        for i, label in enumerate(labels):
            btn_rect = pygame.Rect(btn_x, start_y + i * spacing, btn_w, btn_h)
            # Check if mouse is hovering
            hover = btn_rect.collidepoint(pygame.mouse.get_pos())
            
            # Vẽ nút với màu khác khi hover
            if hover:
                pygame.draw.rect(man_hinh, (80, 180, 255), btn_rect, border_radius=10)
                pygame.draw.rect(man_hinh, (100, 200, 255), btn_rect, width=2, border_radius=10)
            else:
                pygame.draw.rect(man_hinh, (60, 140, 220), btn_rect, border_radius=10)
                pygame.draw.rect(man_hinh, (80, 160, 240), btn_rect, width=2, border_radius=10)

            # Vẽ text
            text = font.render(label, True, (255, 255, 255))
            text_rect = text.get_rect(center=btn_rect.center)
            man_hinh.blit(text, text_rect)
            
            buttons.append((btn_rect, label))

        # Nếu show_settings True thì vẽ panel cài đặt ngay bên dưới các nút
        rect_music = None
        rect_effect = None
        if show_settings:
            menu_w = 320
            menu_h = 120
            menu_x = panel_x + (panel_w - menu_w)//2
            menu_y = start_y + len(labels)*spacing - 10
            menu_rect = pygame.Rect(menu_x, menu_y, menu_w, menu_h)
            pygame.draw.rect(man_hinh, (30,30,34), menu_rect, border_radius=12)
            pygame.draw.rect(man_hinh, (60,60,70), menu_rect, width=2, border_radius=12)

            # Toggle rects
            rect_music = pygame.Rect(menu_x + 20, menu_y + 20, menu_w - 40, 36)
            rect_effect = pygame.Rect(menu_x + 20, menu_y + 64, menu_w - 40, 36)

            # Background for toggles
            pygame.draw.rect(man_hinh, (45,45,50), rect_music, border_radius=8)
            pygame.draw.rect(man_hinh, (45,45,50), rect_effect, border_radius=8)

            # Text and state
            ve_chu(man_hinh, font, f"Nhạc: {'Bật' if music_on else 'Tắt'}", rect_music.x + 12, rect_music.y + 6, MAU_CHU)
            ve_chu(man_hinh, font, f"Hiệu ứng: {'Bật' if effect_on else 'Tắt'}", rect_effect.x + 12, rect_effect.y + 6, MAU_CHU)

            # Draw small indicator box on right
            ind_w = 56; ind_h = 28
            ind_x = rect_music.right - ind_w - 12
            ind_y = rect_music.y + (rect_music.height - ind_h)//2
            pygame.draw.rect(man_hinh, (80,200,120) if music_on else (120,120,120), (ind_x, ind_y, ind_w, ind_h), border_radius=6)
            ind_x2 = rect_effect.right - ind_w - 12
            ind_y2 = rect_effect.y + (rect_effect.height - ind_h)//2
            pygame.draw.rect(man_hinh, (80,200,120) if effect_on else (120,120,120), (ind_x2, ind_y2, ind_w, ind_h), border_radius=6)

        pygame.display.flip()
        return buttons, rect_music, rect_effect

    # Khoi tao van choi
    gr = hcn_luoi_can_giua(SCREEN_W, SCREEN_H)
    ban_co = [[0]*LUOI_KICH_THUOC for _ in range(LUOI_KICH_THUOC)]
    diem = 0
    bo_bai = tao_bo_bai(diem)
    sap_xep_tren_hud(bo_bai, SCREEN_W, gr)
    slot_keo = None
    bong = []
    clear_streak = 0
    hat_hieu_ungs = []  # Danh sách các hạt hiệu ứng
    combo_hieu_ungs = [] # Danh sách các hiệu ứng combo

    def restart():
        nonlocal gr, ban_co, diem, bo_bai, slot_keo, bong, STATE, clear_streak, goi_y_con_lai, goi_y_bong, goi_y_slot_idx, hat_hieu_ungs, combo_hieu_ungs
        gr = hcn_luoi_can_giua(SCREEN_W, SCREEN_H)
        ban_co = [[0]*LUOI_KICH_THUOC for _ in range(LUOI_KICH_THUOC)]
        diem = 0
        bo_bai = tao_bo_bai(diem)
        sap_xep_tren_hud(bo_bai, SCREEN_W, gr)
        slot_keo = None
        bong = []
        clear_streak = 0
        STATE = "play"
        goi_y_con_lai = 3
        goi_y_bong = []
        goi_y_slot_idx = None
        hat_hieu_ungs = []
        combo_hieu_ungs = []
    # Nút gợi ý trên HUD
    hint_btn_rect = pygame.Rect(LE_MAN_HINH, HUD_CAO//2 - 18, 110, 36)
    show_settings = False
    rect_music = pygame.Rect(650, 60, 180, 40)
    rect_effect = pygame.Rect(650, 110, 180, 40)

    # ✅ Thêm đoạn này ở đây
    icon_setting = pygame.image.load(os.path.join(BASE_DIR, "hình ảnh", "setting.png"))
    icon_setting = pygame.transform.scale(icon_setting, (40, 40))
    setting_rect = icon_setting.get_rect(topright=(780, 10))


    while True:
        clock.tick(FPS)
        mx, my = pygame.mouse.get_pos()

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # ------------- STATE: MENU -------------
            if STATE == "menu":
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    buttons, mrect, erect = ve_menu_chinh(man_hinh, font_big, font, show_settings, music_on, effect_on)
                    # Handle clicks on main buttons
                    for btn_rect, label in buttons:
                        if btn_rect.collidepoint(ev.pos):
                            if label == "Bắt đầu chơi":
                                STATE = "play"
                                restart()  # Reset game state
                            elif label == "Cài đặt":
                                show_settings = not show_settings
                            elif label == "Thoát":
                                pygame.quit(); sys.exit()
                    # If settings panel visible, check toggles
                    if show_settings:
                        if mrect and mrect.collidepoint(ev.pos):
                            music_on = not music_on
                            if music_on:
                                pygame.mixer.music.unpause()
                            else:
                                pygame.mixer.music.pause()
                        elif erect and erect.collidepoint(ev.pos):
                            effect_on = not effect_on
                    # prevent fallthrough
                continue

            # Xử lý phím gợi ý (H)
            if STATE == "play" and ev.type == pygame.KEYDOWN and ev.key == pygame.K_h and goi_y_con_lai > 0:
                # Tìm nước đi hợp lệ đầu tiên
                goi_y_bong = []
                goi_y_slot_idx = None
                for idx, slot in enumerate(bo_bai):
                    if slot["used"]: continue
                    p = slot["piece"]
                    found = False
                    for y in range(LUOI_KICH_THUOC):
                        for x in range(LUOI_KICH_THUOC):
                            if co_the_dat(ban_co, p.shape, (x, y)):
                                goi_y_bong = [(x+sx, y+sy) for (sx,sy) in p.shape]
                                goi_y_slot_idx = idx
                                found = True
                                break
                        if found: break
                    if found: break
                if goi_y_bong:
                    goi_y_con_lai -= 1
                    goi_y_timer = pygame.time.get_ticks() + 1200  # 1.2 giây
            # Click nút gợi ý trên HUD
            if STATE == "play" and ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and hint_btn_rect.collidepoint(ev.pos) and goi_y_con_lai > 0:
                # Tìm nước đi hợp lệ đầu tiên
                goi_y_bong = []
                goi_y_slot_idx = None
                for idx, slot in enumerate(bo_bai):
                    if slot["used"]: continue
                    p = slot["piece"]
                    found = False
                    for y in range(LUOI_KICH_THUOC):
                        for x in range(LUOI_KICH_THUOC):
                            if co_the_dat(ban_co, p.shape, (x, y)):
                                goi_y_bong = [(x+sx, y+sy) for (sx,sy) in p.shape]
                                goi_y_slot_idx = idx
                                found = True
                                break
                        if found: break
                    if found: break
                if goi_y_bong:
                    goi_y_con_lai -= 1
                    goi_y_timer = pygame.time.get_ticks() + 1200  # 1.2 giây
            if ev.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            # ------------- STATE: OVER -------------
            if STATE == "over":
                # compute panel and button rects same as render_game_over
                panel_w, panel_h = min(700, SCREEN_W-80), min(420, SCREEN_H-120)
                panel_x = (SCREEN_W - panel_w)//2
                panel_y = (SCREEN_H - panel_h)//2
                btn_w, btn_h = 180, 44
                btn_x = SCREEN_W//2 - btn_w - 12
                btn_y = panel_y + panel_h - 80
                retry_rect = pygame.Rect(btn_x, btn_y, btn_w, btn_h)
                quit_rect = pygame.Rect(SCREEN_W//2 + 12, btn_y, btn_w, btn_h)

                # keyboard handling in OVER
                if ev.type == pygame.KEYDOWN:
                    if ev.key in (pygame.K_RETURN, pygame.K_r):
                        restart()
                        continue
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()

                # mouse click handling on buttons
                if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                    if retry_rect.collidepoint(ev.pos):
                        restart()
                    elif quit_rect.collidepoint(ev.pos):
                        pygame.quit(); sys.exit()
                # skip other events for play state
                continue

            # ------------- STATE: PLAY -------------
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_r:
                restart()
            # Phím O để mô phỏng GAME OVER (dùng khi test UI)
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_o:
                STATE = "over"
                if effect_on and gameover_sound:
                    try:
                        gameover_sound.play()
                    except Exception:
                        pass

            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for slot in bo_bai:
                    if slot["used"]: continue
                    p = slot["piece"]
                    if p.current_rect().collidepoint(mx, my):
                        slot_keo = slot
                        off_scaled = (mx - p.vitri[0], my - p.vitri[1])
                        p.offset_full = (int(off_scaled[0]/HUD_SCALE), int(off_scaled[1]/HUD_SCALE))
                        p.che_do_full = True
                        p.vitri = (mx - p.offset_full[0], my - p.offset_full[1])
                        p.dang_keo = True
                        break

            if ev.type == pygame.MOUSEMOTION and slot_keo and slot_keo["piece"].dang_keo:
                p = slot_keo["piece"]
                p.vitri = (mx - p.offset_full[0], my - p.offset_full[1])
                bong = []
                # khi kéo hiển thị preview: dùng toạ độ trung tâm ô
                cell = pixel_thanh_o(mx - p.offset_full[0] + O_KICH_THUOC//2,
                                     my - p.offset_full[1] + O_KICH_THUOC//2, gr)
                if cell and co_the_dat(ban_co, p.shape, cell):
                    for (sx,sy) in p.shape:
                        bong.append((cell[0]+sx, cell[1]+sy))

            if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                if slot_keo:
                    p = slot_keo["piece"]
                    cell = pixel_thanh_o(mx - p.offset_full[0] + O_KICH_THUOC//2,
                                         my - p.offset_full[1] + O_KICH_THUOC//2, gr)
                    if cell and co_the_dat(ban_co, p.shape, cell):
                        idx = PALETTE.index(p.mau) % len(PALETTE)
                        dat_mieng(ban_co, p.shape, cell, idx)
                        if effect_on:
                            sound_place.play()

                        rows, cols = dong_cot_day(ban_co)
                        diem += len(p.shape)
                        cleared = xoa_dong_cot(ban_co, rows, cols)
                        if cleared:
                            # tăng streak nếu xóa thành công, ngắt nếu không xóa
                            clear_streak += 1
                            if effect_on:
                                sound_clear.play()

                            diem += cleared*2 + (len(rows)+len(cols)-1)*5

                            # Thêm hiệu ứng hạt cho mỗi ô được xóa
                            for r in rows:
                                for c in range(LUOI_KICH_THUOC):
                                    x = gr.x + c*(O_KICH_THUOC + KHE_O) + O_KICH_THUOC//2
                                    y = gr.y + r*(O_KICH_THUOC + KHE_O) + O_KICH_THUOC//2
                                    for _ in range(5):  # 5 hạt mỗi ô
                                        goc = random.uniform(0, 2*math.pi)
                                        toc_do = random.uniform(3, 7)
                                        van_toc = (math.cos(goc)*toc_do, math.sin(goc)*toc_do)
                                        hat_hieu_ungs.append(HatHieuUng(x, y, PALETTE[random.randint(0, len(PALETTE)-1)], van_toc))
                            
                            for c in cols:
                                for r in range(LUOI_KICH_THUOC):
                                    x = gr.x + c*(O_KICH_THUOC + KHE_O) + O_KICH_THUOC//2
                                    y = gr.y + r*(O_KICH_THUOC + KHE_O) + O_KICH_THUOC//2
                                    for _ in range(5):
                                        goc = random.uniform(0, 2*math.pi)
                                        toc_do = random.uniform(3, 7)
                                        van_toc = (math.cos(goc)*toc_do, math.sin(goc)*toc_do)
                                        hat_hieu_ungs.append(HatHieuUng(x, y, PALETTE[random.randint(0, len(PALETTE)-1)], van_toc))

                            # Hiệu ứng combo text
                            combo_count = len(rows) + len(cols)
                            if combo_count >= 2:
                                # Thêm hiệu ứng text ở giữa màn hình
                                x = gr.x + (LUOI_KICH_THUOC * (O_KICH_THUOC + KHE_O)) // 2
                                y = gr.y + (LUOI_KICH_THUOC * (O_KICH_THUOC + KHE_O)) // 2
                                combo_hieu_ungs.append(ComboHieuUng(x, y, combo_count))
                                
                                # Play combo sound
                                if effect_on:
                                    if combo_count == 2 and combo_2_sound:
                                        try:
                                            combo_2_sound.play()
                                        except Exception:
                                            pass
                                    elif combo_count >= 3 and combo_3_sound:
                                        try:
                                            combo_3_sound.play()
                                        except Exception:
                                            pass
                        else:
                            clear_streak = 0
                        slot_keo["used"] = True

                    p.dang_keo = False
                    p.che_do_full = False
                    p.vitri = p.vitri_mac_dinh
                    slot_keo = None
                    bong = []

                    if all(s["used"] for s in bo_bai):
                        bo_bai = tao_bo_bai(diem)
                        sap_xep_tren_hud(bo_bai, SCREEN_W, gr)

                    # HẾT NƯỚC -> Man hinh GAME OVER
                    if not con_nuoc_di(ban_co, [s for s in bo_bai if not s["used"]]):
    # thử tạo bộ mới 1 lần (giữ trải nghiệm giống 1 số game)
                        if all(s["used"] for s in bo_bai):
                            bo_bai = tao_bo_bai(diem)
                            sap_xep_tren_hud(bo_bai, SCREEN_W, gr)
                        # nếu vẫn không có nước đi -> over
                        if not con_nuoc_di(ban_co, [s for s in bo_bai if not s["used"]]):
                            # cập nhật high score
                            file_hs = load_high_score()
                            if diem > max(high_score, file_hs):
                                save_high_score(diem)
                                high_score = diem
                            else:
                                high_score = max(high_score, file_hs)

                            # 👉 Lưu bảng xếp hạng
                            ten = nhap_ten_nguoi_choi(man_hinh, font_big, font)
                            ranking = load_ranking()
                            ranking.append({"name": ten, "score": diem})
                            ranking = sorted(ranking, key=lambda x: x["score"], reverse=True)[:10]
                            save_ranking(ranking)
                            # play game over sound when the game ends naturally
                            if effect_on and gameover_sound:
                                try:
                                    gameover_sound.play()
                                except Exception:
                                    pass

                            STATE = "over"
                        # Xử lý nút cài đặt & âm thanh
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if setting_rect.collidepoint(ev.pos):
                    show_settings = not show_settings
                elif show_settings:
                    # Kiểm tra click vào nút bật/tắt
                    if rect_music.collidepoint(ev.pos):
                        music_on = not music_on
                        if music_on:
                            pygame.mixer.music.unpause()
                        else:
                            pygame.mixer.music.pause()
                    elif rect_effect.collidepoint(ev.pos):
                        effect_on = not effect_on


        # Cập nhật các hiệu ứng hạt
        hat_hieu_ungs = [hat for hat in hat_hieu_ungs if hat.cap_nhat()]
        combo_hieu_ungs = [combo for combo in combo_hieu_ungs if combo.cap_nhat()]

        # MENU: Vẽ menu chính
        if STATE == "menu":
            ve_menu_chinh(man_hinh, font_big, font, show_settings, music_on, effect_on)
            continue
        
        # OVER: Vẽ màn hình game over và lặp event tiếp
        if STATE == "over":
            render_game_over(man_hinh, SCREEN_W, SCREEN_H, font_big, font, diem, high_score)
            continue

        # Vẽ nền
        if background_img:
            man_hinh.blit(background_img, (0, 0))
        else:
            ve_gradient(man_hinh, (15, 32, 39), (44, 83, 100))

        # Vẽ lưới và các ô đã đặt
        ve_luoi_trong(man_hinh, gr)
        ve_o_da_to(man_hinh, ban_co, gr)

        # Vẽ bóng (preview khi kéo)
        # Vẽ gợi ý nếu có và trong thời gian cho phép
        now_tick = pygame.time.get_ticks()
        if goi_y_bong and goi_y_timer > now_tick:
            for (x, y) in goi_y_bong:
                px = gr.x + x*(O_KICH_THUOC + KHE_O)
                py = gr.y + y*(O_KICH_THUOC + KHE_O)
                pygame.draw.rect(
                    man_hinh, (255, 100, 180),
                    pygame.Rect(px, py, O_KICH_THUOC, O_KICH_THUOC),
                    border_radius=8
                )
        elif goi_y_bong:
            goi_y_bong = []
            goi_y_slot_idx = None
        # Vẽ bóng (preview khi kéo)
        if bong:
            for (x, y) in bong:
                px = gr.x + x*(O_KICH_THUOC + KHE_O)
                py = gr.y + y*(O_KICH_THUOC + KHE_O)
                pygame.draw.rect(
                    man_hinh, MAU_BONG,
                    pygame.Rect(px, py, O_KICH_THUOC, O_KICH_THUOC),
                    border_radius=8
                )
        # Vẽ nút gợi ý trên HUD
        if STATE == "play":
            pygame.draw.rect(man_hinh, (255, 206, 86), hint_btn_rect, border_radius=10)
            pygame.draw.rect(man_hinh, (180, 160, 60), hint_btn_rect, width=2, border_radius=10)
            hint_text = font.render(f"Gợi ý ({goi_y_con_lai})", True, (60, 60, 60))
            man_hinh.blit(hint_text, (hint_btn_rect.x + (hint_btn_rect.width-hint_text.get_width())//2, hint_btn_rect.y + 7))
        # Nếu đã dùng gợi ý, highlight mảnh tương ứng trên HUD (chỉ khi còn thời gian)
        if goi_y_slot_idx is not None and 0 <= goi_y_slot_idx < len(bo_bai) and goi_y_bong:
            slot = bo_bai[goi_y_slot_idx]
            p = slot["piece"]
            rect = p.current_rect()
            pygame.draw.rect(man_hinh, (255, 100, 180, 120), rect, border_radius=10, width=6)

        # Vẽ 3 mảnh ở HUD
        sap_xep_tren_hud(bo_bai, SCREEN_W, gr)
        for slot in bo_bai:
            p = slot["piece"]
            if not p.dang_keo:
                p.che_do_full = False
            p.ve(man_hinh, alpha=(80 if slot["used"] else 255))

        # =====================
        # Vẽ High Score + Điểm
        # =====================

        # Tính vị trí lưới
        grid_top = gr.y
        grid_center_x = gr.x + (LUOI_KICH_THUOC * (O_KICH_THUOC + KHE_O)) // 2

        # High Score (góc trái trên màn hình)
        text_hs = f"High Score {high_score}"
        surf_hs = font.render(text_hs, True, MAU_VANG)
        rect_hs = surf_hs.get_rect()
        rect_hs.topleft = (LE_MAN_HINH, LE_MAN_HINH)
        man_hinh.blit(surf_hs, rect_hs)

        # Điểm hiện tại (góc phải trên màn hình)
        text_now = f"Score {diem}"
        surf_now = font.render(text_now, True, MAU_CHU)
        rect_now = surf_now.get_rect()
        rect_now.topright = (SCREEN_W - LE_MAN_HINH, LE_MAN_HINH)
        man_hinh.blit(surf_now, rect_now)

        # Điểm lớn (căn giữa phía trên lưới)
        text_diem = str(diem)
        surf_diem = font_big.render(text_diem, True, MAU_CHU)
        rect_diem = surf_diem.get_rect()
        rect_diem.midtop = (grid_center_x, grid_top - 60)  # cách lưới 60px
                # --- Menu cài đặt ---
        man_hinh.blit(icon_setting, setting_rect)
        # Khi show_settings = True
        if show_settings:
            # Lấy vị trí hiển thị menu (ngay cạnh bánh răng)
            menu_x = setting_rect.x - 120
            menu_y = setting_rect.y + setting_rect.height + 5
            menu_w = 140
            menu_h = 70

            # Vẽ nền menu
            pygame.draw.rect(man_hinh, (40, 40, 40), (menu_x, menu_y, menu_w, menu_h), border_radius=8)

            # Các nút bên trong menu
            rect_music = pygame.Rect(menu_x + 10, menu_y + 10, 120, 25)
            rect_effect = pygame.Rect(menu_x + 10, menu_y + 40, 120, 25)

            pygame.draw.rect(man_hinh, (60, 60, 60), rect_music, border_radius=5)
            pygame.draw.rect(man_hinh, (60, 60, 60), rect_effect, border_radius=5)

            ve_chu(man_hinh, font, f"Nhạc: {'Bật' if music_on else 'Tắt'}", rect_music.x + 10, rect_music.y + 5)
            ve_chu(man_hinh, font, f"Hiệu ứng: {'Bật' if effect_on else 'Tắt'}", rect_effect.x + 10, rect_effect.y + 5)
        # Vẽ các hiệu ứng hạt và combo
        for hat in hat_hieu_ungs:
            hat.ve(man_hinh)
        for combo in combo_hieu_ungs:
            combo.ve(man_hinh, font_big)

        pygame.display.flip()

if __name__ == "__main__":
    main()
