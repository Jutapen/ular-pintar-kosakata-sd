import array
import json
import math
import os
import random
import sys
import pygame

# Inisialisasi Audio Mixer & Pygame
pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()
try:
    pygame.mixer.init()
except Exception:
    pass

# Ukuran Layar dan Grid Presisi (Kelipatan 40)
GRID_SIZE = 40
GRID_W = 23
GRID_H = 17
WIDTH = GRID_W * GRID_SIZE      # 920
HEIGHT = GRID_H * GRID_SIZE     # 680
TOP_BAR_HEIGHT = 120            # 3 baris grid untuk HUD yang lega
MIN_GRID_Y = TOP_BAR_HEIGHT // GRID_SIZE  # Baris ke-3

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Petualangan Ular Pintar: Jelajah Kosakata SD")
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "progress_snake.json")

# Palet Warna Ramah Anak & Kontras Tinggi
COLOR_BG_MENU = (242, 247, 253)
COLOR_ARENA_A = (243, 249, 243)
COLOR_ARENA_B = (233, 243, 235)
COLOR_ARENA_BORDER = (67, 160, 102)

COLOR_TOPBAR = (36, 98, 166)
COLOR_TOPBAR_DARK = (25, 72, 126)
COLOR_TOPBAR_CHIP = (50, 118, 190)

COLOR_SNAKE_HEAD = (34, 153, 84)
COLOR_SNAKE_HEAD_HURT = (214, 69, 65)
COLOR_SNAKE_BODY_START = (46, 204, 113)
COLOR_SNAKE_BODY_END = (108, 224, 154)
COLOR_SNAKE_OUTLINE = (24, 114, 62)
COLOR_EYE_WHITE = (255, 255, 255)
COLOR_EYE_PUPIL = (30, 42, 56)
COLOR_TONGUE = (231, 76, 60)

COLOR_CARD_BG = (235, 92, 64)
COLOR_CARD_SHADOW = (182, 56, 35)
COLOR_CARD_TEXT = (255, 255, 255)
COLOR_CARD_HINT = (245, 196, 24)
COLOR_CARD_HINT_ALT = (235, 138, 28)

COLOR_TEXT_LIGHT = (255, 255, 255)
COLOR_TEXT_DARK = (38, 52, 70)
COLOR_TEXT_MUTED = (102, 118, 138)
COLOR_ACCENT = (248, 206, 52)
COLOR_SUCCESS = (40, 180, 99)
COLOR_DANGER = (224, 72, 62)

LEVEL_CARD_COLORS = [
    ((46, 148, 218), (33, 122, 184), (24, 90, 138)),
    ((39, 174, 126), (30, 145, 104), (20, 108, 76)),
    ((230, 126, 34), (202, 106, 22), (156, 80, 15)),
    ((142, 86, 194), (118, 66, 168), (88, 46, 128)),
]

# Font
font_hero = pygame.font.SysFont("Segoe UI", 28, bold=True)
font_title = pygame.font.SysFont("Segoe UI", 19, bold=True)
font_subtitle = pygame.font.SysFont("Segoe UI", 15, bold=True)
font_body = pygame.font.SysFont("Segoe UI", 14)
font_small = pygame.font.SysFont("Segoe UI", 12, bold=True)
font_small_reg = pygame.font.SysFont("Segoe UI", 12)
font_button = pygame.font.SysFont("Segoe UI", 16, bold=True)
font_floating = pygame.font.SysFont("Segoe UI", 17, bold=True)

font_cards = {
    "large": pygame.font.SysFont("Segoe UI", 18, bold=True),
    "medium": pygame.font.SysFont("Segoe UI", 15, bold=True),
    "small": pygame.font.SysFont("Segoe UI", 13, bold=True),
}


# Generator SFX Sintetis dengan Envelope Halus (bebas suara klik kasar)
def generate_tone(freqs, duration=0.15, volume=0.22):
    sample_rate = 44100
    total_samples = max(1, int(sample_rate * duration))
    buf = array.array("h", [0] * total_samples)
    samples_per_freq = max(1, total_samples // len(freqs))
    fade_len = min(int(sample_rate * 0.012), samples_per_freq // 3)

    for idx, f in enumerate(freqs):
        start = idx * samples_per_freq
        end = (idx + 1) * samples_per_freq if idx != len(freqs) - 1 else total_samples
        seg_len = max(1, end - start)
        for i in range(start, end):
            local_i = i - start
            t = local_i / sample_rate
            env = 1.0
            if fade_len > 0:
                if local_i < fade_len:
                    env = local_i / fade_len
                elif local_i > seg_len - fade_len:
                    env = (seg_len - local_i) / fade_len
            wave = math.sin(2.0 * math.pi * f * t)
            buf[i] = int(volume * env * 32767.0 * wave)
    return pygame.mixer.Sound(buf)


try:
    SOUND_CORRECT = generate_tone([523, 659, 784], duration=0.22, volume=0.24)
    SOUND_WRONG = generate_tone([240, 175], duration=0.24, volume=0.26)
    SOUND_HINT = generate_tone([659, 880], duration=0.18, volume=0.22)
    SOUND_WIN = generate_tone([523, 659, 784, 1047], duration=0.45, volume=0.28)
    SOUND_GAMEOVER = generate_tone([330, 294, 247, 196], duration=0.45, volume=0.25)
    SOUND_CLICK = generate_tone([600], duration=0.05, volume=0.14)
    SOUND_STEP = generate_tone([320], duration=0.025, volume=0.06)
    AUDIO_AVAILABLE = True
except Exception:
    AUDIO_AVAILABLE = False


# Bank Soal Permainan (4 Level x 5 Soal = 20 Soal Edukatif SD)
GAME_DATABASE = [
    {
        "level_id": 1,
        "level_title": "LEVEL 1: SUKU KATA DASAR",
        "short_title": "Level 1 - Suku Kata Dasar",
        "description": "Susun 2 suku kata terbuka yang mudah dibaca",
        "words": [
            {
                "target_word": "BATU",
                "category": "Benda Alam",
                "clue": "Benda keras yang sering ada di sungai atau jalan.",
                "steps": [
                    {"correct": "BA", "options": ["BA", "SA", "RU"]},
                    {"correct": "TU", "options": ["TU", "KA", "SI"]},
                ],
            },
            {
                "target_word": "BOLA",
                "category": "Olahraga",
                "clue": "Benda bulat yang ditendang atau dilempar saat bermain.",
                "steps": [
                    {"correct": "BO", "options": ["BO", "DO", "KO"]},
                    {"correct": "LA", "options": ["LA", "MA", "TA"]},
                ],
            },
            {
                "target_word": "MEJA",
                "category": "Perabot Kelas",
                "clue": "Tempat meletakkan buku saat belajar di kelas.",
                "steps": [
                    {"correct": "ME", "options": ["ME", "LE", "SE"]},
                    {"correct": "JA", "options": ["JA", "RA", "BA"]},
                ],
            },
            {
                "target_word": "BUKU",
                "category": "Alat Sekolah",
                "clue": "Berisi lembaran kertas untuk membaca atau menulis.",
                "steps": [
                    {"correct": "BU", "options": ["BU", "DU", "SU"]},
                    {"correct": "KU", "options": ["KU", "LU", "MU"]},
                ],
            },
            {
                "target_word": "SAPI",
                "category": "Hewan Ternak",
                "clue": "Hewan pemakan rumput penghasil susu segar.",
                "steps": [
                    {"correct": "SA", "options": ["SA", "PA", "RA"]},
                    {"correct": "PI", "options": ["PI", "BI", "TI"]},
                ],
            },
        ],
    },
    {
        "level_id": 2,
        "level_title": "LEVEL 2: SUKU KATA TERTUTUP",
        "short_title": "Level 2 - Suku Kata Tertutup",
        "description": "Susun kata berakhiran huruf konsonan",
        "words": [
            {
                "target_word": "SALAK",
                "category": "Buah Segar",
                "clue": "Buah berkulit sisik cokelat dengan rasa manis sepat.",
                "steps": [
                    {"correct": "SA", "options": ["SA", "MA", "TA"]},
                    {"correct": "LAK", "options": ["LAK", "TAK", "BAK"]},
                ],
            },
            {
                "target_word": "GAJAH",
                "category": "Hewan Darat",
                "clue": "Hewan darat besar yang punya belalai panjang.",
                "steps": [
                    {"correct": "GA", "options": ["GA", "DA", "BA"]},
                    {"correct": "JAH", "options": ["JAH", "KAH", "LAH"]},
                ],
            },
            {
                "target_word": "BEBEK",
                "category": "Unggas",
                "clue": "Unggas yang suka berenang dan berbunyi kwek-kwek.",
                "steps": [
                    {"correct": "BE", "options": ["BE", "DE", "ME"]},
                    {"correct": "BEK", "options": ["BEK", "TEK", "SEK"]},
                ],
            },
            {
                "target_word": "KAPAL",
                "category": "Transportasi",
                "clue": "Kendaraan besar yang berlayar di lautan.",
                "steps": [
                    {"correct": "KA", "options": ["KA", "PA", "TA"]},
                    {"correct": "PAL", "options": ["PAL", "BAL", "MAL"]},
                ],
            },
            {
                "target_word": "RUMAH",
                "category": "Tempat Tinggal",
                "clue": "Tempat tinggal kita bersama keluarga tercinta.",
                "steps": [
                    {"correct": "RU", "options": ["RU", "LU", "SU"]},
                    {"correct": "MAH", "options": ["MAH", "NAH", "RAH"]},
                ],
            },
        ],
    },
    {
        "level_id": 3,
        "level_title": "LEVEL 3: KATA 3 SUKU KATA",
        "short_title": "Level 3 - 3 Suku Kata",
        "description": "Rangkai 3 suku kata menjadi kosakata utuh",
        "words": [
            {
                "target_word": "SEPEDA",
                "category": "Transportasi",
                "clue": "Kendaraan beroda dua yang dikayuh dengan kaki.",
                "steps": [
                    {"correct": "SE", "options": ["SE", "PE", "KE"]},
                    {"correct": "PE", "options": ["PE", "TE", "LE"]},
                    {"correct": "DA", "options": ["DA", "BA", "RA"]},
                ],
            },
            {
                "target_word": "KELAPA",
                "category": "Tumbuhan",
                "clue": "Buah besar dari pohon tinggi di tepi pantai.",
                "steps": [
                    {"correct": "KE", "options": ["KE", "SE", "ME"]},
                    {"correct": "LA", "options": ["LA", "MA", "NA"]},
                    {"correct": "PA", "options": ["PA", "TA", "KA"]},
                ],
            },
            {
                "target_word": "PERAHU",
                "category": "Transportasi Air",
                "clue": "Kendaraan air kecil yang didayung di sungai atau danau.",
                "steps": [
                    {"correct": "PE", "options": ["PE", "BE", "DE"]},
                    {"correct": "RA", "options": ["RA", "SA", "LA"]},
                    {"correct": "HU", "options": ["HU", "KU", "MU"]},
                ],
            },
            {
                "target_word": "BENDERA",
                "category": "Kebangsaan",
                "clue": "Kain Merah Putih yang dikibarkan saat upacara.",
                "steps": [
                    {"correct": "BEN", "options": ["BEN", "DEN", "KEN"]},
                    {"correct": "DE", "options": ["DE", "BE", "TE"]},
                    {"correct": "RA", "options": ["RA", "LA", "SA"]},
                ],
            },
            {
                "target_word": "SEKOLAH",
                "category": "Pendidikan",
                "clue": "Tempat kita menuntut ilmu bersama guru dan teman.",
                "steps": [
                    {"correct": "SE", "options": ["SE", "KE", "ME"]},
                    {"correct": "KO", "options": ["KO", "BO", "LO"]},
                    {"correct": "LAH", "options": ["LAH", "KAH", "RAH"]},
                ],
            },
        ],
    },
    {
        "level_id": 4,
        "level_title": "LEVEL 4: MENYUSUN KALIMAT",
        "short_title": "Level 4 - Menyusun Kalimat",
        "description": "Rangkai kata menjadi kalimat bahasa Indonesia yang utuh",
        "words": [
            {
                "target_word": "IBU MEMASAK NASI",
                "category": "Kegiatan di Rumah",
                "clue": "Aktivitas ibu di dapur menyiapkan makanan pokok.",
                "steps": [
                    {"correct": "IBU", "options": ["IBU", "AYAH", "ADIK"]},
                    {"correct": "MEMASAK", "options": ["MEMASAK", "MEMBELI", "MEMBACA"]},
                    {"correct": "NASI", "options": ["NASI", "ROTI", "KUE"]},
                ],
            },
            {
                "target_word": "BUDI MEMBACA BUKU",
                "category": "Kegiatan Belajar",
                "clue": "Budi sedang belajar di perpustakaan sekolah.",
                "steps": [
                    {"correct": "BUDI", "options": ["BUDI", "SITI", "DONI"]},
                    {"correct": "MEMBACA", "options": ["MEMBACA", "MENULIS", "MELIHAT"]},
                    {"correct": "BUKU", "options": ["BUKU", "KORAN", "KOMIK"]},
                ],
            },
            {
                "target_word": "KUCING MAKAN IKAN",
                "category": "Dunia Hewan",
                "clue": "Hewan peliharaan lucu yang menyukai lauk dari laut.",
                "steps": [
                    {"correct": "KUCING", "options": ["KUCING", "ANJING", "BURUNG"]},
                    {"correct": "MAKAN", "options": ["MAKAN", "MINUM", "LARI"]},
                    {"correct": "IKAN", "options": ["IKAN", "RUMPUT", "SUSU"]},
                ],
            },
            {
                "target_word": "ADIK MINUM SUSU",
                "category": "Kebiasaan Sehat",
                "clue": "Minuman bergizi berwarna putih sebelum tidur.",
                "steps": [
                    {"correct": "ADIK", "options": ["ADIK", "KAKAK", "PAMAN"]},
                    {"correct": "MINUM", "options": ["MINUM", "MAKAN", "BAWA"]},
                    {"correct": "SUSU", "options": ["SUSU", "KOPI", "ROTI"]},
                ],
            },
            {
                "target_word": "AYAH MENANAM BUNGA",
                "category": "Berkebun",
                "clue": "Kegiatan merawat taman di halaman rumah.",
                "steps": [
                    {"correct": "AYAH", "options": ["AYAH", "KAKEK", "BIBI"]},
                    {"correct": "MENANAM", "options": ["MENANAM", "MENYAPU", "MENCUCI"]},
                    {"correct": "BUNGA", "options": ["BUNGA", "BATU", "MEJA"]},
                ],
            },
        ],
    },
]

STATE_LEVEL_SELECT = 0
STATE_WORD_SELECT = 1
STATE_PLAYING = 2
STATE_PAUSED = 3
STATE_GAME_OVER = 4
STATE_VICTORY = 5

MODE_STEP = "santai"
MODE_AUTO = "klasik"


def load_progress():
    if not os.path.exists(SAVE_FILE):
        return {}
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_progress(progress_data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(progress_data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def progress_key(level_id, target_word):
    return f"L{level_id}:{target_word}"


# Sistem Partikel
class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, count=25, colors=None):
        if colors is None:
            colors = [
                (245, 196, 24),
                (235, 92, 64),
                (46, 204, 113),
                (52, 152, 219),
                (155, 89, 182),
            ]
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(1.8, 5.4)
            self.particles.append(
                {
                    "x": float(x),
                    "y": float(y),
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed - 0.6,
                    "radius": random.uniform(3.0, 6.5),
                    "life": random.randint(18, 32),
                    "color": random.choice(colors),
                }
            )

    def update_and_draw(self, surface):
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["vy"] += 0.12
            p["life"] -= 1
            p["radius"] = max(1.0, p["radius"] - 0.14)
            if p["life"] <= 0:
                self.particles.remove(p)
            else:
                pygame.draw.circle(
                    surface,
                    p["color"],
                    (int(p["x"]), int(p["y"])),
                    int(p["radius"]),
                )


# Sistem Teks Melayang
class FloatingTextSystem:
    def __init__(self):
        self.texts = []

    def spawn(self, x, y, text, color=COLOR_SUCCESS):
        self.texts.append(
            {"x": float(x), "y": float(y), "text": text, "color": color, "life": 40}
        )

    def update_and_draw(self, surface):
        for t in self.texts[:]:
            t["y"] -= 1.15
            t["life"] -= 1
            if t["life"] <= 0:
                self.texts.remove(t)
            else:
                shadow = font_floating.render(t["text"], True, (30, 40, 50))
                surf = font_floating.render(t["text"], True, t["color"])
                rect = surf.get_rect(center=(int(t["x"]), int(t["y"])))
                surface.blit(shadow, (rect.x + 1, rect.y + 2))
                surface.blit(surf, rect)


# Ikon Vektor (Tajam di Semua OS tanpa risiko emoji kotak)
def draw_custom_heart(surface, cx, cy, size=16, active=True):
    color = (235, 77, 75) if active else (130, 152, 178)
    border_color = (179, 45, 43) if active else (95, 118, 145)
    r = max(3, size // 4)
    left_c = (cx - r, cy - r // 2)
    right_c = (cx + r, cy - r // 2)
    bottom_pt = (cx, cy + size // 2 + 2)
    left_tan = (cx - 2 * r, cy - r // 2 + 2)
    right_tan = (cx + 2 * r, cy - r // 2 + 2)

    pygame.draw.circle(surface, color, left_c, r)
    pygame.draw.circle(surface, color, right_c, r)
    pygame.draw.polygon(surface, color, [left_tan, right_tan, bottom_pt])
    pygame.draw.circle(surface, border_color, left_c, r, 1)
    pygame.draw.circle(surface, border_color, right_c, r, 1)


def draw_star(surface, cx, cy, r_outer=18, r_inner=8, active=True):
    color = (248, 206, 52) if active else (206, 214, 224)
    border_color = (204, 158, 12) if active else (164, 174, 188)
    pts = []
    for i in range(10):
        r = r_outer if i % 2 == 0 else r_inner
        ang = (i * math.pi / 5) - (math.pi / 2)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    pygame.draw.polygon(surface, color, pts)
    pygame.draw.polygon(surface, border_color, pts, 2)


def draw_sparkle(surface, cx, cy, radius=7, color=(255, 240, 130)):
    pts = [
        (cx, cy - radius),
        (cx + radius * 0.28, cy - radius * 0.28),
        (cx + radius, cy),
        (cx + radius * 0.28, cy + radius * 0.28),
        (cx, cy + radius),
        (cx - radius * 0.28, cy + radius * 0.28),
        (cx - radius, cy),
        (cx - radius * 0.28, cy - radius * 0.28),
    ]
    pygame.draw.polygon(surface, color, pts)


def draw_speaker_icon(surface, cx, cy, muted=False, color=COLOR_TEXT_LIGHT):
    body = [
        (cx - 7, cy - 3),
        (cx - 3, cy - 3),
        (cx + 2, cy - 7),
        (cx + 2, cy + 7),
        (cx - 3, cy + 3),
        (cx - 7, cy + 3),
    ]
    pygame.draw.polygon(surface, color, body)
    if muted:
        pygame.draw.line(surface, (255, 130, 120), (cx + 4, cy - 5), (cx + 10, cy + 5), 2)
        pygame.draw.line(surface, (255, 130, 120), (cx + 10, cy - 5), (cx + 4, cy + 5), 2)
    else:
        pygame.draw.arc(surface, color, (cx + 1, cy - 5, 6, 10), -0.9, 0.9, 2)
        pygame.draw.arc(surface, color, (cx + 3, cy - 8, 9, 16), -0.9, 0.9, 2)


def draw_pause_icon(surface, cx, cy, paused=False, color=COLOR_TEXT_LIGHT):
    if paused:
        pts = [(cx - 4, cy - 6), (cx + 6, cy), (cx - 4, cy + 6)]
        pygame.draw.polygon(surface, color, pts)
    else:
        pygame.draw.rect(surface, color, (cx - 5, cy - 6, 4, 12), border_radius=1)
        pygame.draw.rect(surface, color, (cx + 2, cy - 6, 4, 12), border_radius=1)


def lerp_color(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def draw_button(surface, rect, text, bg, hover_bg, shadow_color, mouse_pos, font=font_button, radius=10):
    is_hover = rect.collidepoint(mouse_pos)
    fill = hover_bg if is_hover else bg
    y_offset = 1 if is_hover else 0
    draw_rect = pygame.Rect(rect.x, rect.y + y_offset, rect.w, rect.h)
    pygame.draw.rect(surface, shadow_color, (rect.x, rect.y + 4, rect.w, rect.h), border_radius=radius)
    pygame.draw.rect(surface, fill, draw_rect, border_radius=radius)
    txt = font.render(text, True, COLOR_TEXT_LIGHT)
    surface.blit(txt, txt.get_rect(center=draw_rect.center))
    return is_hover


class EducationalSnakeGame:
    def __init__(self):
        self.state = STATE_LEVEL_SELECT
        self.selected_level_idx = 0
        self.selected_word_idx = 0
        self.move_mode = MODE_STEP
        self.muted = False

        self.lives = 3
        self.score = 0
        self.streak = 0
        self.hints_remaining = 2
        self.hint_active_timer = 0
        self.animation_tick = 0
        self.shake_timer = 0
        self.hurt_timer = 0
        self.flash_timer = 0

        # Timing untuk gerak otomatis (Mode Klasik) & tahan tombol (Mode Santai)
        self.last_auto_move_ms = 0
        self.auto_move_interval_ms = 260
        self.held_dir = None
        self.last_hold_move_ms = 0
        self.hold_repeat_ms = 165
        self.queued_dir = None

        self.progress = load_progress()
        self.particles = ParticleSystem()
        self.floating_texts = FloatingTextSystem()

        # Rect tombol UI yang disinkronkan antara render & event
        self.level_rects = []
        self.word_rects = []
        self.mode_btn_santai = pygame.Rect(WIDTH // 2 - 195, 118, 185, 36)
        self.mode_btn_klasik = pygame.Rect(WIDTH // 2 + 10, 118, 185, 36)
        self.back_btn_rect = pygame.Rect(28, 24, 118, 38)
        self.hud_hint_rect = pygame.Rect(WIDTH - 156, 74, 136, 32)
        self.hud_mute_rect = pygame.Rect(WIDTH - 156, 14, 36, 32)
        self.hud_pause_rect = pygame.Rect(WIDTH - 112, 14, 36, 32)
        self.hud_menu_rect = pygame.Rect(WIDTH - 68, 14, 48, 32)
        self.overlay_buttons = {}

        self.reset_game_board()

    def play_sfx(self, sfx):
        if AUDIO_AVAILABLE and not self.muted:
            try:
                sfx.play()
            except Exception:
                pass

    def toggle_mute(self):
        self.muted = not self.muted
        if not self.muted:
            self.play_sfx(SOUND_CLICK)

    def get_card_font(self, text_str):
        if len(text_str) <= 2:
            return font_cards["large"]
        if len(text_str) <= 5:
            return font_cards["medium"]
        return font_cards["small"]

    def compute_card_rect(self, gx, gy, text_str):
        font_used = self.get_card_font(text_str)
        txt_w, _ = font_used.size(text_str)
        card_h = GRID_SIZE - 4
        card_w = max(GRID_SIZE - 4, txt_w + 18)
        card_x = gx * GRID_SIZE + (GRID_SIZE - card_w) // 2
        card_y = gy * GRID_SIZE + 2
        # Pastikan tidak keluar sisi kiri/kanan arena
        card_x = max(10, min(WIDTH - card_w - 10, card_x))
        return pygame.Rect(card_x, card_y, card_w, card_h)

    def reset_game_board(self):
        self.snake = [(5, MIN_GRID_Y + 6), (4, MIN_GRID_Y + 6), (3, MIN_GRID_Y + 6)]
        self.direction = (1, 0)
        self.queued_dir = None
        self.held_dir = None
        self.current_step_idx = 0
        self.assembled_text = []
        self.active_items = []
        self.feedback_msg = ""
        self.feedback_color = COLOR_ACCENT
        self.feedback_timer = 0
        self.shake_timer = 0
        self.hurt_timer = 0
        self.flash_timer = 0

    def start_game(self, level_idx, word_idx):
        self.selected_level_idx = level_idx
        self.selected_word_idx = word_idx
        self.lives = 3
        self.score = 0
        self.streak = 0
        self.hints_remaining = 2
        self.hint_active_timer = 0
        self.reset_game_board()
        self.spawn_choices()
        self.last_auto_move_ms = pygame.time.get_ticks()
        self.state = STATE_PLAYING

    def has_next_word(self):
        words = GAME_DATABASE[self.selected_level_idx]["words"]
        return self.selected_word_idx + 1 < len(words) or self.selected_level_idx + 1 < len(GAME_DATABASE)

    def start_next_word(self):
        words = GAME_DATABASE[self.selected_level_idx]["words"]
        if self.selected_word_idx + 1 < len(words):
            self.start_game(self.selected_level_idx, self.selected_word_idx + 1)
        elif self.selected_level_idx + 1 < len(GAME_DATABASE):
            self.start_game(self.selected_level_idx + 1, 0)
        else:
            self.state = STATE_LEVEL_SELECT

    def current_word_data(self):
        return GAME_DATABASE[self.selected_level_idx]["words"][self.selected_word_idx]

    def total_stars_for_level(self, level_idx):
        lvl = GAME_DATABASE[level_idx]
        earned = 0
        total = len(lvl["words"]) * 3
        for w in lvl["words"]:
            rec = self.progress.get(progress_key(lvl["level_id"], w["target_word"]), {})
            earned += int(rec.get("stars", 0))
        return earned, total

    def total_stars_all(self):
        earned = 0
        total = 0
        for i in range(len(GAME_DATABASE)):
            e, t = self.total_stars_for_level(i)
            earned += e
            total += t
        return earned, total

    def record_victory_progress(self):
        lvl = GAME_DATABASE[self.selected_level_idx]
        word_data = self.current_word_data()
        key = progress_key(lvl["level_id"], word_data["target_word"])
        prev = self.progress.get(key, {"stars": 0, "best_score": 0})
        new_stars = max(1, min(3, self.lives))
        self.progress[key] = {
            "stars": max(prev.get("stars", 0), new_stars),
            "best_score": max(prev.get("best_score", 0), self.score),
        }
        save_progress(self.progress)

    def find_safe_snake_spawn(self):
        """Cari posisi 3 sel horizontal untuk respawn ular yang aman dari kartu jawaban."""
        item_rects = [item["rect"].inflate(16, 16) for item in self.active_items]
        preferred_rows = [MIN_GRID_Y + 6, MIN_GRID_Y + 3, MIN_GRID_Y + 9, MIN_GRID_Y + 1, GRID_H - 2]
        for gy in preferred_rows:
            if not (MIN_GRID_Y <= gy < GRID_H):
                continue
            for start_x in range(4, GRID_W - 4):
                cells = [(start_x, gy), (start_x - 1, gy), (start_x - 2, gy)]
                safe = True
                for cx, cy in cells:
                    cell_rect = pygame.Rect(cx * GRID_SIZE, cy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                    if any(cell_rect.colliderect(ir) for ir in item_rects):
                        safe = False
                        break
                if safe:
                    return cells
        return [(5, MIN_GRID_Y + 6), (4, MIN_GRID_Y + 6), (3, MIN_GRID_Y + 6)]

    def spawn_choices(self):
        word_data = self.current_word_data()
        if self.current_step_idx >= len(word_data["steps"]):
            return

        cur_step = word_data["steps"][self.current_step_idx]
        self.active_items = []
        options = cur_step["options"].copy()
        random.shuffle(options)

        head_x, head_y = self.snake[0]
        snake_rects = [
            pygame.Rect(sx * GRID_SIZE, sy * GRID_SIZE, GRID_SIZE, GRID_SIZE)
            for sx, sy in self.snake
        ]

        placed_rects = []
        for opt in options:
            font_used = self.get_card_font(opt)
            txt_w, _ = font_used.size(opt)
            margin_cols = 2 if txt_w + 18 > GRID_SIZE else 1

            placed = False
            for attempt in range(250):
                gx = random.randint(margin_cols, GRID_W - 1 - margin_cols)
                gy = random.randint(MIN_GRID_Y + 1, GRID_H - 2)
                rect = self.compute_card_rect(gx, gy, opt)

                pad = 24 if attempt < 150 else 8
                padded = rect.inflate(pad, pad)

                # Jangan terlalu dekat dengan kepala ular pada percobaan awal
                if attempt < 180 and abs(gx - head_x) <= 2 and abs(gy - head_y) <= 2:
                    continue
                if any(padded.colliderect(sr) for sr in snake_rects):
                    continue
                if any(padded.colliderect(pr) for pr in placed_rects):
                    continue

                placed_rects.append(rect)
                self.active_items.append(
                    {
                        "text": opt,
                        "pos": (gx, gy),
                        "rect": rect,
                        "bob_phase": random.uniform(0, math.tau),
                    }
                )
                placed = True
                break

            if not placed:
                # Fallback aman jika papan penuh
                for gy in range(MIN_GRID_Y + 1, GRID_H - 1):
                    for gx in range(margin_cols, GRID_W - margin_cols):
                        if (gx, gy) not in self.snake:
                            rect = self.compute_card_rect(gx, gy, opt)
                            if not any(rect.colliderect(pr) for pr in placed_rects):
                                placed_rects.append(rect)
                                self.active_items.append(
                                    {
                                        "text": opt,
                                        "pos": (gx, gy),
                                        "rect": rect,
                                        "bob_phase": 0.0,
                                    }
                                )
                                placed = True
                                break
                    if placed:
                        break

    def activate_hint(self):
        if self.state != STATE_PLAYING:
            return
        if self.hints_remaining > 0 and self.hint_active_timer == 0:
            self.hints_remaining -= 1
            self.hint_active_timer = 110
            self.play_sfx(SOUND_HINT)
            self.set_feedback("Petunjuk aktif! Cari kotak yang bersinar emas!", COLOR_ACCENT, 70)
        elif self.hints_remaining == 0:
            self.set_feedback("Petunjuk sudah habis untuk soal ini.", COLOR_DANGER, 50)

    def set_feedback(self, msg, color, duration=60):
        self.feedback_msg = msg
        self.feedback_color = color
        self.feedback_timer = duration

    def is_opposite(self, d1, d2):
        return d1[0] == -d2[0] and d1[1] == -d2[1]

    def handle_damage(self, reason_game_over, reason_retry, respawn_snake=True):
        self.lives -= 1
        self.streak = 0
        self.shake_timer = 14
        self.hurt_timer = 28
        self.flash_timer = 12

        hx, hy = self.snake[0]
        self.floating_texts.spawn(
            hx * GRID_SIZE + GRID_SIZE // 2,
            hy * GRID_SIZE,
            "-1 Nyawa!",
            COLOR_DANGER,
        )

        if self.lives <= 0:
            self.play_sfx(SOUND_GAMEOVER)
            self.state = STATE_GAME_OVER
            self.set_feedback(reason_game_over, COLOR_DANGER, 999)
        else:
            self.play_sfx(SOUND_WRONG)
            self.set_feedback(f"{reason_retry} (Sisa Nyawa: {self.lives})", COLOR_DANGER, 75)
            if respawn_snake:
                self.snake = self.find_safe_snake_spawn()
                self.direction = (1, 0)
                self.queued_dir = None

    def step_snake(self, move_dir):
        if self.state != STATE_PLAYING:
            return
        if self.is_opposite(move_dir, self.direction):
            return

        self.direction = move_dir
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Tabrak Dinding Arena
        if not (0 <= new_head[0] < GRID_W and MIN_GRID_Y <= new_head[1] < GRID_H):
            self.handle_damage(
                "Ular menabrak batas arena!",
                "Aduh! Jangan sampai menabrak dinding ya!",
                respawn_snake=True,
            )
            return

        # Tabrak Badan Sendiri
        if new_head in self.snake[:-1]:
            self.handle_damage(
                "Ular menabrak badannya sendiri!",
                "Aduh! Hati-hati jangan menabrak badan sendiri!",
                respawn_snake=True,
            )
            return

        self.snake.insert(0, new_head)

        # Cek Item Dimakan berdasarkan posisi kepala menyentuh visual rect kartu
        head_center = (
            new_head[0] * GRID_SIZE + GRID_SIZE // 2,
            new_head[1] * GRID_SIZE + GRID_SIZE // 2,
        )
        eaten_item = None
        for item in self.active_items:
            if item["pos"] == new_head or item["rect"].collidepoint(head_center):
                eaten_item = item
                break

        if eaten_item:
            word_data = self.current_word_data()
            cur_step = word_data["steps"][self.current_step_idx]

            if eaten_item["text"] == cur_step["correct"]:
                self.play_sfx(SOUND_CORRECT)
                cx, cy = eaten_item["rect"].center

                self.streak += 1
                bonus = (self.streak - 1) * 25
                gained = 100 + bonus
                self.score += gained
                self.particles.emit(cx, cy, count=28)
                label = f"+{gained}! {eaten_item['text']}"
                self.floating_texts.spawn(cx, cy - 12, label, COLOR_SUCCESS)

                self.assembled_text.append(eaten_item["text"])
                self.current_step_idx += 1
                self.hint_active_timer = 0

                if self.current_step_idx >= len(word_data["steps"]):
                    self.play_sfx(SOUND_WIN)
                    self.score += self.lives * 50
                    self.record_victory_progress()
                    self.particles.emit(WIDTH // 2, HEIGHT // 2, count=70)
                    self.state = STATE_VICTORY
                    self.active_items = []
                    return

                self.set_feedback(f"Hebat! '{eaten_item['text']}' benar! Cari bagian berikutnya.", COLOR_SUCCESS, 65)
                self.spawn_choices()
            else:
                self.snake.pop()
                self.handle_damage(
                    f"Salah pilih '{eaten_item['text']}'! Seharusnya '{cur_step['correct']}'.",
                    f"Ups! '{eaten_item['text']}' kurang tepat, coba lagi!",
                    respawn_snake=False,
                )
                if self.state == STATE_PLAYING:
                    self.spawn_choices()
        else:
            self.snake.pop()
            self.play_sfx(SOUND_STEP)

    def request_direction(self, new_dir):
        if self.state != STATE_PLAYING:
            return
        if self.move_mode == MODE_STEP:
            self.step_snake(new_dir)
            self.held_dir = new_dir
            self.last_hold_move_ms = pygame.time.get_ticks() + 90
        else:
            if not self.is_opposite(new_dir, self.direction):
                self.queued_dir = new_dir

    def update(self):
        self.animation_tick += 1
        if self.shake_timer > 0:
            self.shake_timer -= 1
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        if self.flash_timer > 0:
            self.flash_timer -= 1

        if self.state != STATE_PLAYING:
            return

        now = pygame.time.get_ticks()
        if self.move_mode == MODE_AUTO:
            if now - self.last_auto_move_ms >= self.auto_move_interval_ms:
                self.last_auto_move_ms = now
                next_dir = self.queued_dir if self.queued_dir is not None else self.direction
                self.queued_dir = None
                self.step_snake(next_dir)
        else:
            # Mode Santai: mendukung tahan tombol panah/WASD agar nyaman
            if self.held_dir is not None and now - self.last_hold_move_ms >= self.hold_repeat_ms:
                keys = pygame.key.get_pressed()
                dir_still_held = (
                    (self.held_dir == (0, -1) and (keys[pygame.K_UP] or keys[pygame.K_w]))
                    or (self.held_dir == (0, 1) and (keys[pygame.K_DOWN] or keys[pygame.K_s]))
                    or (self.held_dir == (-1, 0) and (keys[pygame.K_LEFT] or keys[pygame.K_a]))
                    or (self.held_dir == (1, 0) and (keys[pygame.K_RIGHT] or keys[pygame.K_d]))
                )
                if dir_still_held:
                    self.last_hold_move_ms = now
                    self.step_snake(self.held_dir)
                else:
                    self.held_dir = None

    def get_level_rects(self):
        rects = []
        card_w, card_h = 400, 138
        gap_x, gap_y = 28, 24
        start_x = (WIDTH - (card_w * 2 + gap_x)) // 2
        start_y = 190
        for i in range(len(GAME_DATABASE)):
            col = i % 2
            row = i // 2
            rects.append(
                pygame.Rect(
                    start_x + col * (card_w + gap_x),
                    start_y + row * (card_h + gap_y),
                    card_w,
                    card_h,
                )
            )
        return rects

    def get_word_rects(self, count):
        rects = []
        card_w, card_h = 400, 118
        gap_x, gap_y = 28, 20
        start_x = (WIDTH - (card_w * 2 + gap_x)) // 2
        start_y = 148
        for i in range(count):
            row = i // 2
            col = i % 2
            if count % 2 == 1 and i == count - 1:
                x = (WIDTH - card_w) // 2
            else:
                x = start_x + col * (card_w + gap_x)
            y = start_y + row * (card_h + gap_y)
            rects.append(pygame.Rect(x, y, card_w, card_h))
        return rects

    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                self.toggle_mute()
                continue

            # Menu Pilih Level
            if self.state == STATE_LEVEL_SELECT:
                level_rects = self.get_level_rects()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.mode_btn_santai.collidepoint(mouse_pos):
                        self.move_mode = MODE_STEP
                        self.play_sfx(SOUND_CLICK)
                    elif self.mode_btn_klasik.collidepoint(mouse_pos):
                        self.move_mode = MODE_AUTO
                        self.play_sfx(SOUND_CLICK)
                    elif self.hud_mute_rect.collidepoint(mouse_pos):
                        self.toggle_mute()
                    else:
                        for i, rect in enumerate(level_rects):
                            if rect.collidepoint(mouse_pos):
                                self.play_sfx(SOUND_CLICK)
                                self.selected_level_idx = i
                                self.state = STATE_WORD_SELECT
                                break
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                        idx = event.key - pygame.K_1
                        if idx < len(GAME_DATABASE):
                            self.play_sfx(SOUND_CLICK)
                            self.selected_level_idx = idx
                            self.state = STATE_WORD_SELECT

            # Menu Pilih Kata
            elif self.state == STATE_WORD_SELECT:
                words = GAME_DATABASE[self.selected_level_idx]["words"]
                word_rects = self.get_word_rects(len(words))
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.back_btn_rect.collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_LEVEL_SELECT
                    elif self.hud_mute_rect.collidepoint(mouse_pos):
                        self.toggle_mute()
                    else:
                        for i, rect in enumerate(word_rects):
                            if rect.collidepoint(mouse_pos):
                                self.play_sfx(SOUND_CLICK)
                                self.start_game(self.selected_level_idx, i)
                                break
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_LEVEL_SELECT
                    elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                        idx = event.key - pygame.K_1
                        if idx < len(words):
                            self.play_sfx(SOUND_CLICK)
                            self.start_game(self.selected_level_idx, idx)

            # Bermain
            elif self.state == STATE_PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.request_direction((0, -1))
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.request_direction((0, 1))
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.request_direction((-1, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.request_direction((1, 0))
                    elif event.key == pygame.K_h:
                        self.activate_hint()
                    elif event.key == pygame.K_p:
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_PAUSED
                    elif event.key == pygame.K_ESCAPE:
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_WORD_SELECT
                elif event.type == pygame.KEYUP:
                    self.held_dir = None
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.hud_hint_rect.collidepoint(mouse_pos):
                        self.activate_hint()
                    elif self.hud_mute_rect.collidepoint(mouse_pos):
                        self.toggle_mute()
                    elif self.hud_pause_rect.collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_PAUSED
                    elif self.hud_menu_rect.collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_WORD_SELECT

            # Pause
            elif self.state == STATE_PAUSED:
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_p, pygame.K_SPACE, pygame.K_RETURN):
                        self.play_sfx(SOUND_CLICK)
                        self.last_auto_move_ms = pygame.time.get_ticks()
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_WORD_SELECT
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.overlay_buttons.get("resume") and self.overlay_buttons["resume"].collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.last_auto_move_ms = pygame.time.get_ticks()
                        self.state = STATE_PLAYING
                    elif self.overlay_buttons.get("restart") and self.overlay_buttons["restart"].collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.start_game(self.selected_level_idx, self.selected_word_idx)
                    elif self.overlay_buttons.get("menu") and self.overlay_buttons["menu"].collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_WORD_SELECT

            # Menang / Kalah
            elif self.state in (STATE_GAME_OVER, STATE_VICTORY):
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and self.state == STATE_VICTORY and self.has_next_word():
                        self.play_sfx(SOUND_CLICK)
                        self.start_next_word()
                    elif event.key == pygame.K_SPACE:
                        self.play_sfx(SOUND_CLICK)
                        self.start_game(self.selected_level_idx, self.selected_word_idx)
                    elif event.key == pygame.K_ESCAPE:
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_WORD_SELECT
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.overlay_buttons.get("next") and self.overlay_buttons["next"].collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.start_next_word()
                    elif self.overlay_buttons.get("restart") and self.overlay_buttons["restart"].collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.start_game(self.selected_level_idx, self.selected_word_idx)
                    elif self.overlay_buttons.get("menu") and self.overlay_buttons["menu"].collidepoint(mouse_pos):
                        self.play_sfx(SOUND_CLICK)
                        self.state = STATE_WORD_SELECT

    def draw_mini_snake_banner(self, cx, cy):
        """Ular dekoratif kecil yang bergerak lembut di menu utama."""
        for i in range(6, -1, -1):
            px = cx - i * 16
            py = cy + math.sin(self.animation_tick * 0.1 + i * 0.65) * 4
            r = 10 if i == 0 else max(5, 9 - i * 0.6)
            col = COLOR_SNAKE_HEAD if i == 0 else lerp_color(COLOR_SNAKE_BODY_START, COLOR_SNAKE_BODY_END, i / 6)
            pygame.draw.circle(screen, col, (int(px), int(py)), int(r))
            if i == 0:
                pygame.draw.circle(screen, COLOR_EYE_WHITE, (int(px + 3), int(py - 3)), 3)
                pygame.draw.circle(screen, COLOR_EYE_PUPIL, (int(px + 4), int(py - 3)), 1)
                if (self.animation_tick // 18) % 2 == 0:
                    pygame.draw.line(screen, COLOR_TONGUE, (int(px + 9), int(py)), (int(px + 15), int(py)), 2)

    def draw_menu_level_select(self):
        screen.fill(COLOR_BG_MENU)
        mouse_pos = pygame.mouse.get_pos()

        # Header Menu
        pygame.draw.rect(screen, COLOR_TOPBAR, (0, 0, WIDTH, 98))
        pygame.draw.line(screen, COLOR_TOPBAR_DARK, (0, 98), (WIDTH, 98), 4)

        self.draw_mini_snake_banner(132, 48)
        title_surf = font_hero.render("PETUALANGAN ULAR PINTAR", True, COLOR_TEXT_LIGHT)
        screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 34)))
        sub_surf = font_body.render("Jelajah Kosakata & Kalimat Bahasa Indonesia untuk Anak SD", True, (214, 234, 255))
        screen.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, 68)))

        # Total Bintang & Tombol Mute
        earned_all, total_all = self.total_stars_all()
        star_pill = pygame.Rect(WIDTH - 166, 54, 146, 30)
        pygame.draw.rect(screen, COLOR_TOPBAR_CHIP, star_pill, border_radius=15)
        draw_star(screen, star_pill.x + 20, star_pill.centery, r_outer=9, r_inner=4, active=True)
        star_txt = font_small.render(f"{earned_all} / {total_all} Bintang", True, COLOR_ACCENT)
        screen.blit(star_txt, (star_pill.x + 36, star_pill.y + 7))

        mute_bg = (58, 128, 200) if not self.hud_mute_rect.collidepoint(mouse_pos) else (76, 146, 218)
        pygame.draw.rect(screen, mute_bg, self.hud_mute_rect, border_radius=8)
        draw_speaker_icon(screen, self.hud_mute_rect.centerx, self.hud_mute_rect.centery, muted=self.muted)

        # Pemilih Mode Gerak
        mode_lbl = font_small.render("Mode Gerak Ular:", True, COLOR_TEXT_MUTED)
        screen.blit(mode_lbl, (self.mode_btn_santai.x - 115, self.mode_btn_santai.y + 10))

        for btn, mode_id, label in [
            (self.mode_btn_santai, MODE_STEP, "Santai (Per Langkah)"),
            (self.mode_btn_klasik, MODE_AUTO, "Klasik (Jalan Otomatis)"),
        ]:
            active = self.move_mode == mode_id
            bg = COLOR_SUCCESS if active else (218, 228, 240)
            fg = COLOR_TEXT_LIGHT if active else COLOR_TEXT_DARK
            pygame.draw.rect(screen, bg, btn, border_radius=18)
            if active:
                pygame.draw.rect(screen, (28, 136, 74), btn, width=2, border_radius=18)
            t = font_small.render(label, True, fg)
            screen.blit(t, t.get_rect(center=btn.center))

        # Kartu Level 2x2
        level_rects = self.get_level_rects()
        for i, lvl in enumerate(GAME_DATABASE):
            rect = level_rects[i]
            base_c, hover_c, shadow_c = LEVEL_CARD_COLORS[i % len(LEVEL_CARD_COLORS)]
            is_hover = rect.collidepoint(mouse_pos)
            y_off = -2 if is_hover else 0
            draw_r = pygame.Rect(rect.x, rect.y + y_off, rect.w, rect.h)

            pygame.draw.rect(screen, shadow_c, (rect.x, rect.y + 5, rect.w, rect.h), border_radius=16)
            pygame.draw.rect(screen, hover_c if is_hover else base_c, draw_r, border_radius=16)

            # Badge nomor
            badge = pygame.Rect(draw_r.x + 18, draw_r.y + 16, 36, 28)
            pygame.draw.rect(screen, (255, 255, 255), badge, border_radius=8)
            b_txt = font_subtitle.render(str(i + 1), True, base_c)
            screen.blit(b_txt, b_txt.get_rect(center=badge.center))

            t1 = font_button.render(lvl["level_title"], True, COLOR_TEXT_LIGHT)
            t2 = font_small_reg.render(lvl["description"], True, (235, 246, 255))
            screen.blit(t1, (draw_r.x + 64, draw_r.y + 18))
            screen.blit(t2, (draw_r.x + 20, draw_r.y + 56))

            # Progres Bintang Level
            earned, total = self.total_stars_for_level(i)
            pill = pygame.Rect(draw_r.x + 20, draw_r.y + 92, 175, 28)
            pygame.draw.rect(screen, shadow_c, pill, border_radius=14)
            draw_star(screen, pill.x + 18, pill.centery, r_outer=8, r_inner=4, active=earned > 0)
            p_txt = font_small.render(f"{earned}/{total} Bintang  ({len(lvl['words'])} Soal)", True, COLOR_TEXT_LIGHT)
            screen.blit(p_txt, (pill.x + 32, pill.y + 6))

        # Footer Panduan Singkat
        tip = font_small_reg.render(
            "Kontrol: Panah / WASD untuk bergerak  |  [H] Petunjuk  |  [P] Jeda  |  [M] Suara  |  Tekan [1]-[4] untuk pilih cepat",
            True,
            COLOR_TEXT_MUTED,
        )
        screen.blit(tip, tip.get_rect(center=(WIDTH // 2, HEIGHT - 30)))

    def draw_menu_word_select(self):
        screen.fill(COLOR_BG_MENU)
        mouse_pos = pygame.mouse.get_pos()
        lvl_data = GAME_DATABASE[self.selected_level_idx]
        base_c, hover_c, shadow_c = LEVEL_CARD_COLORS[self.selected_level_idx % len(LEVEL_CARD_COLORS)]

        # Header
        pygame.draw.rect(screen, COLOR_TOPBAR, (0, 0, WIDTH, 92))
        pygame.draw.line(screen, COLOR_TOPBAR_DARK, (0, 92), (WIDTH, 92), 4)

        draw_button(
            screen,
            self.back_btn_rect,
            "Kembali",
            (224, 86, 74),
            (198, 64, 54),
            (148, 42, 36),
            mouse_pos,
            font=font_subtitle,
            radius=8,
        )

        title_surf = font_hero.render(lvl_data["level_title"], True, COLOR_TEXT_LIGHT)
        screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, 32)))
        sub_surf = font_body.render("Pilih soal kata atau kalimat yang ingin kamu mainkan:", True, (214, 234, 255))
        screen.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, 66)))

        mute_bg = (58, 128, 200) if not self.hud_mute_rect.collidepoint(mouse_pos) else (76, 146, 218)
        pygame.draw.rect(screen, mute_bg, self.hud_mute_rect, border_radius=8)
        draw_speaker_icon(screen, self.hud_mute_rect.centerx, self.hud_mute_rect.centery, muted=self.muted)

        # Kartu Soal
        words = lvl_data["words"]
        word_rects = self.get_word_rects(len(words))
        for i, item in enumerate(words):
            rect = word_rects[i]
            is_hover = rect.collidepoint(mouse_pos)
            y_off = -2 if is_hover else 0
            draw_r = pygame.Rect(rect.x, rect.y + y_off, rect.w, rect.h)

            pygame.draw.rect(screen, (196, 208, 224), (rect.x, rect.y + 4, rect.w, rect.h), border_radius=14)
            pygame.draw.rect(screen, (255, 255, 255), draw_r, border_radius=14)
            pygame.draw.rect(screen, hover_c if is_hover else base_c, draw_r, width=3 if is_hover else 2, border_radius=14)

            # Strip warna kiri
            pygame.draw.rect(
                screen,
                base_c,
                (draw_r.x, draw_r.y, 10, draw_r.h),
                border_top_left_radius=14,
                border_bottom_left_radius=14,
            )

            w_surf = font_button.render(f"[{i+1}]  {item['target_word']}", True, COLOR_TEXT_DARK)
            cat_surf = font_small.render(f"Tema: {item['category']}", True, base_c)
            clue_text = item.get("clue", "")
            if len(clue_text) > 48:
                clue_text = clue_text[:45] + "..."
            clue_surf = font_small_reg.render(clue_text, True, COLOR_TEXT_MUTED)

            screen.blit(w_surf, (draw_r.x + 22, draw_r.y + 14))
            screen.blit(cat_surf, (draw_r.x + 22, draw_r.y + 42))
            screen.blit(clue_surf, (draw_r.x + 22, draw_r.y + 64))

            # Bintang & Skor Terbaik Soal
            rec = self.progress.get(progress_key(lvl_data["level_id"], item["target_word"]), {})
            stars = int(rec.get("stars", 0))
            best = int(rec.get("best_score", 0))
            for s in range(3):
                draw_star(screen, draw_r.right - 72 + s * 24, draw_r.y + 26, r_outer=9, r_inner=4, active=s < stars)
            if best > 0:
                best_surf = font_small.render(f"Skor: {best}", True, COLOR_SUCCESS)
                screen.blit(best_surf, (draw_r.x + 22, draw_r.y + 88))
            else:
                new_surf = font_small_reg.render("Belum dimainkan", True, (150, 162, 178))
                screen.blit(new_surf, (draw_r.x + 22, draw_r.y + 88))

        tip = font_small_reg.render(
            "Tekan angka [1]-[5] atau klik kartu untuk mulai  |  [ESC] Kembali ke Pilihan Level",
            True,
            COLOR_TEXT_MUTED,
        )
        screen.blit(tip, tip.get_rect(center=(WIDTH // 2, HEIGHT - 28)))

    def draw_header_hud(self, mouse_pos):
        lvl_data = GAME_DATABASE[self.selected_level_idx]
        word_data = self.current_word_data()

        pygame.draw.rect(screen, COLOR_TOPBAR, (0, 0, WIDTH, TOP_BAR_HEIGHT))
        pygame.draw.line(screen, COLOR_TOPBAR_DARK, (0, TOP_BAR_HEIGHT - 3), (WIDTH, TOP_BAR_HEIGHT - 3), 4)

        # Baris 1 Kiri: Level + Kategori + Mode
        mode_tag = "Santai" if self.move_mode == MODE_STEP else "Klasik"
        title_surf = font_subtitle.render(
            f"{lvl_data['short_title']}  |  {word_data['category']}  |  Mode: {mode_tag}",
            True,
            COLOR_ACCENT,
        )
        screen.blit(title_surf, (18, 12))

        # Baris 1 Tengah-Kanan: Skor & Nyawa
        score_pill = pygame.Rect(WIDTH - 418, 12, 122, 34)
        pygame.draw.rect(screen, COLOR_TOPBAR_CHIP, score_pill, border_radius=10)
        score_txt = font_subtitle.render(f"Skor: {self.score}", True, (220, 255, 228))
        screen.blit(score_txt, score_txt.get_rect(center=score_pill.center))

        life_pill = pygame.Rect(WIDTH - 286, 12, 118, 34)
        pygame.draw.rect(screen, COLOR_TOPBAR_CHIP, life_pill, border_radius=10)
        for i in range(3):
            draw_custom_heart(screen, life_pill.x + 28 + i * 30, life_pill.centery, size=17, active=i < self.lives)

        # Tombol Utilitas Kanan Atas: Mute, Pause, Menu
        for rect, is_active in [(self.hud_mute_rect, False), (self.hud_pause_rect, self.state == STATE_PAUSED)]:
            hover = rect.collidepoint(mouse_pos)
            bg = (78, 148, 220) if (hover or is_active) else COLOR_TOPBAR_CHIP
            pygame.draw.rect(screen, bg, rect, border_radius=8)
        draw_speaker_icon(screen, self.hud_mute_rect.centerx, self.hud_mute_rect.centery, muted=self.muted)
        draw_pause_icon(screen, self.hud_pause_rect.centerx, self.hud_pause_rect.centery, paused=self.state == STATE_PAUSED)

        menu_hover = self.hud_menu_rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, (214, 78, 68) if menu_hover else (188, 64, 56), self.hud_menu_rect, border_radius=8)
        m_txt = font_small.render("Menu", True, COLOR_TEXT_LIGHT)
        screen.blit(m_txt, m_txt.get_rect(center=self.hud_menu_rect.center))

        # Baris 2 Kiri: Target Kata + Clue
        target_surf = font_title.render(f"Target: {word_data['target_word']}", True, COLOR_TEXT_LIGHT)
        screen.blit(target_surf, (18, 42))

        clue_surf = font_small_reg.render(f"Petunjuk: {word_data.get('clue', '')}", True, (206, 228, 252))
        screen.blit(clue_surf, (18, 68))

        # Baris 3 Kiri: Slot Visual Susunan Suku Kata / Kata
        slot_x = 18
        slot_y = 90
        for idx, step in enumerate(word_data["steps"]):
            filled = idx < len(self.assembled_text)
            is_current = idx == self.current_step_idx
            text = self.assembled_text[idx] if filled else "?"
            t_surf = font_small.render(text, True, COLOR_TEXT_LIGHT if filled else COLOR_TEXT_DARK)
            slot_w = max(54, t_surf.get_width() + 20)
            slot_rect = pygame.Rect(slot_x, slot_y, slot_w, 22)

            if filled:
                pygame.draw.rect(screen, COLOR_SUCCESS, slot_rect, border_radius=6)
            elif is_current:
                pygame.draw.rect(screen, COLOR_ACCENT, slot_rect, border_radius=6)
            else:
                pygame.draw.rect(screen, (214, 228, 244), slot_rect, border_radius=6)
            screen.blit(t_surf, t_surf.get_rect(center=slot_rect.center))
            slot_x += slot_w + 8

        # Baris 2-3 Kanan: Tombol Hint
        hint_hover = self.hud_hint_rect.collidepoint(mouse_pos)
        if self.hints_remaining > 0:
            hint_bg = (248, 174, 34) if hint_hover else (238, 152, 22)
        else:
            hint_bg = (112, 134, 156)
        pygame.draw.rect(screen, (158, 96, 12) if self.hints_remaining > 0 else (84, 102, 120),
                         (self.hud_hint_rect.x, self.hud_hint_rect.y + 3, self.hud_hint_rect.w, self.hud_hint_rect.h),
                         border_radius=8)
        pygame.draw.rect(screen, hint_bg, self.hud_hint_rect, border_radius=8)
        hint_txt = font_small.render(f"[H] Bantuan ({self.hints_remaining})", True, COLOR_TEXT_LIGHT)
        screen.blit(hint_txt, hint_txt.get_rect(center=self.hud_hint_rect.center))

    def draw_game_arena(self):
        mouse_pos = pygame.mouse.get_pos()

        # Offset screen shake ringan saat tabrak/salah
        ox = random.randint(-4, 4) if self.shake_timer > 0 else 0
        oy = random.randint(-3, 3) if self.shake_timer > 0 else 0

        # 1. Arena Checkerboard Lembut
        for gy in range(MIN_GRID_Y, GRID_H):
            for gx in range(GRID_W):
                col = COLOR_ARENA_A if (gx + gy) % 2 == 0 else COLOR_ARENA_B
                pygame.draw.rect(
                    screen,
                    col,
                    (gx * GRID_SIZE + ox, gy * GRID_SIZE + oy, GRID_SIZE, GRID_SIZE),
                )

        # Border Arena
        pygame.draw.rect(
            screen,
            COLOR_ARENA_BORDER,
            (ox, TOP_BAR_HEIGHT + oy, WIDTH, HEIGHT - TOP_BAR_HEIGHT),
            width=4,
        )

        # 2. Header HUD
        self.draw_header_hud(mouse_pos)

        word_data = self.current_word_data()

        # 3. Kartu Jawaban
        if self.current_step_idx < len(word_data["steps"]):
            cur_step = word_data["steps"][self.current_step_idx]
            if self.hint_active_timer > 0 and self.state == STATE_PLAYING:
                self.hint_active_timer -= 1

            for item in self.active_items:
                text_str = item["text"]
                base_rect = item["rect"]
                bob = int(math.sin(self.animation_tick * 0.12 + item["bob_phase"]) * 2.2)
                card_rect = pygame.Rect(base_rect.x + ox, base_rect.y + oy + bob, base_rect.w, base_rect.h)

                is_correct_target = text_str == cur_step["correct"]
                is_glowing = is_correct_target and (self.hint_active_timer > 0)

                font_used = self.get_card_font(text_str)
                txt_surf = font_used.render(text_str, True, COLOR_CARD_TEXT)

                if is_glowing:
                    glow_color = COLOR_CARD_HINT if (self.animation_tick // 6) % 2 == 0 else COLOR_CARD_HINT_ALT
                    aura = card_rect.inflate(10, 10)
                    pygame.draw.rect(screen, (255, 236, 140), aura, border_radius=12)
                    pygame.draw.rect(screen, (165, 105, 10), (card_rect.x, card_rect.y + 3, card_rect.w, card_rect.h), border_radius=9)
                    pygame.draw.rect(screen, glow_color, card_rect, border_radius=9)
                    pygame.draw.rect(screen, (255, 255, 255), card_rect, width=3, border_radius=9)
                    draw_sparkle(screen, card_rect.right - 4, card_rect.top + 2, radius=7)
                    draw_sparkle(screen, card_rect.left + 4, card_rect.bottom - 2, radius=6)
                else:
                    pygame.draw.rect(screen, COLOR_CARD_SHADOW, (card_rect.x, card_rect.y + 3, card_rect.w, card_rect.h), border_radius=9)
                    pygame.draw.rect(screen, COLOR_CARD_BG, card_rect, border_radius=9)
                    pygame.draw.rect(screen, (255, 245, 240), card_rect, width=2, border_radius=9)

                screen.blit(txt_surf, txt_surf.get_rect(center=card_rect.center))

        # 4. Gambar Ular Ekspresif (dari ekor ke kepala agar kepala di atas)
        total_segs = len(self.snake)
        for i in range(total_segs - 1, -1, -1):
            gx, gy = self.snake[i]
            cx = gx * GRID_SIZE + GRID_SIZE // 2 + ox
            cy = gy * GRID_SIZE + GRID_SIZE // 2 + oy

            if i == 0:
                head_rect = pygame.Rect(gx * GRID_SIZE + 2 + ox, gy * GRID_SIZE + 2 + oy, GRID_SIZE - 4, GRID_SIZE - 4)
                head_col = COLOR_SNAKE_HEAD_HURT if self.hurt_timer > 0 else COLOR_SNAKE_HEAD
                pygame.draw.rect(screen, head_col, head_rect, border_radius=12)
                pygame.draw.rect(screen, COLOR_SNAKE_OUTLINE, head_rect, width=2, border_radius=12)

                dx, dy = self.direction
                if dx == 1:
                    eyes = [(cx + 6, cy - 7), (cx + 6, cy + 7)]
                elif dx == -1:
                    eyes = [(cx - 6, cy - 7), (cx - 6, cy + 7)]
                elif dy == 1:
                    eyes = [(cx - 7, cy + 6), (cx + 7, cy + 6)]
                else:
                    eyes = [(cx - 7, cy - 6), (cx + 7, cy - 6)]

                for ex, ey in eyes:
                    pygame.draw.circle(screen, COLOR_EYE_WHITE, (ex, ey), 5)
                    if self.hurt_timer > 0:
                        pygame.draw.line(screen, COLOR_EYE_PUPIL, (ex - 2, ey - 2), (ex + 2, ey + 2), 2)
                        pygame.draw.line(screen, COLOR_EYE_PUPIL, (ex + 2, ey - 2), (ex - 2, ey + 2), 2)
                    else:
                        pygame.draw.circle(screen, COLOR_EYE_PUPIL, (ex + dx * 2, ey + dy * 2), 2)

                # Lidah bercabang
                if self.hurt_timer == 0 and (self.animation_tick // 14) % 2 == 1:
                    t_start = (cx + dx * 17, cy + dy * 17)
                    t_mid = (cx + dx * 23, cy + dy * 23)
                    pygame.draw.line(screen, COLOR_TONGUE, t_start, t_mid, 2)
                    if dx != 0:
                        pygame.draw.line(screen, COLOR_TONGUE, t_mid, (t_mid[0] + dx * 4, t_mid[1] - 3), 2)
                        pygame.draw.line(screen, COLOR_TONGUE, t_mid, (t_mid[0] + dx * 4, t_mid[1] + 3), 2)
                    else:
                        pygame.draw.line(screen, COLOR_TONGUE, t_mid, (t_mid[0] - 3, t_mid[1] + dy * 4), 2)
                        pygame.draw.line(screen, COLOR_TONGUE, t_mid, (t_mid[0] + 3, t_mid[1] + dy * 4), 2)

                # Mahkota kecil saat menang
                if self.state == STATE_VICTORY:
                    crown = [
                        (cx - 10, head_rect.top + 2),
                        (cx - 8, head_rect.top - 9),
                        (cx - 3, head_rect.top - 3),
                        (cx, head_rect.top - 11),
                        (cx + 3, head_rect.top - 3),
                        (cx + 8, head_rect.top - 9),
                        (cx + 10, head_rect.top + 2),
                    ]
                    pygame.draw.polygon(screen, COLOR_ACCENT, crown)
                    pygame.draw.polygon(screen, (190, 140, 10), crown, 2)
            else:
                t = i / max(1, total_segs - 1)
                shrink = int(t * 7)
                size = max(18, GRID_SIZE - 6 - shrink)
                seg_rect = pygame.Rect(cx - size // 2, cy - size // 2, size, size)
                body_col = lerp_color(COLOR_SNAKE_BODY_START, COLOR_SNAKE_BODY_END, t)
                pygame.draw.rect(screen, body_col, seg_rect, border_radius=max(6, size // 3))
                pygame.draw.rect(screen, COLOR_SNAKE_OUTLINE, seg_rect, width=1, border_radius=max(6, size // 3))
                # Bintik halus pada segmen genap
                if i % 2 == 0 and size >= 22:
                    pygame.draw.circle(screen, (200, 248, 214), (cx, cy), 3)

        # Flash merah singkat saat salah/tabrak
        if self.flash_timer > 0:
            flash = pygame.Surface((WIDTH, HEIGHT - TOP_BAR_HEIGHT), pygame.SRCALPHA)
            alpha = int((self.flash_timer / 12) * 85)
            flash.fill((235, 70, 60, alpha))
            screen.blit(flash, (0, TOP_BAR_HEIGHT))

        # Partikel & Floating Text
        self.particles.update_and_draw(screen)
        self.floating_texts.update_and_draw(screen)

        # Toast Feedback Bawah Arena (tidak menabrak HUD)
        if self.feedback_timer > 0 and self.state == STATE_PLAYING:
            self.feedback_timer -= 1
            fb_surf = font_subtitle.render(self.feedback_msg, True, COLOR_TEXT_LIGHT)
            toast_w = fb_surf.get_width() + 36
            toast_rect = pygame.Rect((WIDTH - toast_w) // 2, HEIGHT - 46, toast_w, 34)
            toast_bg = pygame.Surface((toast_rect.w, toast_rect.h), pygame.SRCALPHA)
            pygame.draw.rect(toast_bg, (30, 44, 62, 220), (0, 0, toast_rect.w, toast_rect.h), border_radius=17)
            pygame.draw.rect(toast_bg, self.feedback_color, (0, 0, toast_rect.w, toast_rect.h), width=2, border_radius=17)
            screen.blit(toast_bg, toast_rect.topleft)
            screen.blit(fb_surf, fb_surf.get_rect(center=toast_rect.center))

        # Overlay Dialog
        if self.state == STATE_PAUSED:
            self.draw_pause_overlay(mouse_pos)
        elif self.state == STATE_GAME_OVER:
            self.draw_result_overlay(
                "YAH, NYAWA HABIS!",
                self.feedback_msg,
                COLOR_DANGER,
                show_stars=False,
                mouse_pos=mouse_pos,
            )
        elif self.state == STATE_VICTORY:
            self.draw_result_overlay(
                "HEBAT! KATA BERHASIL DISUSUN!",
                f"{word_data['target_word']}  •  Total Skor: {self.score}",
                COLOR_SUCCESS,
                show_stars=True,
                mouse_pos=mouse_pos,
            )

    def draw_pause_overlay(self, mouse_pos):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 25, 38, 165))
        screen.blit(overlay, (0, 0))

        box_w, box_h = 460, 260
        box_x = (WIDTH - box_w) // 2
        box_y = (HEIGHT - box_h) // 2

        pygame.draw.rect(screen, (255, 255, 255), (box_x, box_y, box_w, box_h), border_radius=18)
        pygame.draw.rect(screen, COLOR_TOPBAR, (box_x, box_y, box_w, 54), border_top_left_radius=18, border_top_right_radius=18)

        t = font_title.render("PERMAINAN DIJEDA", True, COLOR_TEXT_LIGHT)
        screen.blit(t, t.get_rect(center=(WIDTH // 2, box_y + 27)))

        btn_resume = pygame.Rect(box_x + 80, box_y + 78, 300, 42)
        btn_restart = pygame.Rect(box_x + 80, box_y + 132, 300, 42)
        btn_menu = pygame.Rect(box_x + 80, box_y + 186, 300, 42)
        self.overlay_buttons = {"resume": btn_resume, "restart": btn_restart, "menu": btn_menu}

        draw_button(screen, btn_resume, "Lanjutkan [P]", COLOR_SUCCESS, (32, 152, 82), (22, 114, 60), mouse_pos)
        draw_button(screen, btn_restart, "Ulangi Soal", (52, 152, 219), (38, 126, 188), (28, 94, 142), mouse_pos)
        draw_button(screen, btn_menu, "Pilih Soal Lain [ESC]", (126, 142, 162), (104, 120, 140), (80, 94, 112), mouse_pos)

    def draw_result_overlay(self, title, subtitle, box_color, show_stars, mouse_pos):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 25, 38, 170))
        screen.blit(overlay, (0, 0))

        box_w = 620
        box_h = 310 if show_stars else 255
        box_x = (WIDTH - box_w) // 2
        box_y = (HEIGHT - box_h) // 2

        pygame.draw.rect(screen, (255, 255, 255), (box_x, box_y, box_w, box_h), border_radius=18)
        pygame.draw.rect(screen, box_color, (box_x, box_y, box_w, 54), border_top_left_radius=18, border_top_right_radius=18)

        t_surf = font_title.render(title, True, COLOR_TEXT_LIGHT)
        screen.blit(t_surf, t_surf.get_rect(center=(WIDTH // 2, box_y + 27)))

        s_surf = font_subtitle.render(subtitle, True, COLOR_TEXT_DARK)
        screen.blit(s_surf, s_surf.get_rect(center=(WIDTH // 2, box_y + 84)))

        if show_stars:
            star_y = box_y + 136
            for i in range(3):
                draw_star(screen, WIDTH // 2 + (i - 1) * 62, star_y, r_outer=23, r_inner=10, active=i < self.lives)

        btn_y = box_y + 196 if show_stars else box_y + 136
        self.overlay_buttons = {}

        if show_stars and self.has_next_word():
            btn_next = pygame.Rect(box_x + 36, btn_y, 174, 44)
            btn_restart = pygame.Rect(box_x + 223, btn_y, 174, 44)
            btn_menu = pygame.Rect(box_x + 410, btn_y, 174, 44)
            self.overlay_buttons = {"next": btn_next, "restart": btn_restart, "menu": btn_menu}
            draw_button(screen, btn_next, "Soal Berikutnya", COLOR_SUCCESS, (32, 152, 82), (22, 114, 60), mouse_pos, font=font_subtitle)
            draw_button(screen, btn_restart, "Main Lagi", (52, 152, 219), (38, 126, 188), (28, 94, 142), mouse_pos, font=font_subtitle)
            draw_button(screen, btn_menu, "Pilih Soal", (130, 145, 165), (108, 122, 142), (82, 96, 114), mouse_pos, font=font_subtitle)
            hint_str = "Shortcut: [ENTER] Soal Berikutnya  |  [SPASI] Main Lagi  |  [ESC] Pilih Soal"
        else:
            btn_restart = pygame.Rect(box_x + 95, btn_y, 200, 44)
            btn_menu = pygame.Rect(box_x + 325, btn_y, 200, 44)
            self.overlay_buttons = {"restart": btn_restart, "menu": btn_menu}
            draw_button(screen, btn_restart, "Main Lagi", (52, 152, 219), (38, 126, 188), (28, 94, 142), mouse_pos, font=font_subtitle)
            draw_button(screen, btn_menu, "Pilih Soal", (130, 145, 165), (108, 122, 142), (82, 96, 114), mouse_pos, font=font_subtitle)
            hint_str = "Shortcut: [SPASI] Main Lagi  |  [ESC] Kembali ke Pilihan Soal"

        tip = font_small_reg.render(hint_str, True, COLOR_TEXT_MUTED)
        screen.blit(tip, tip.get_rect(center=(WIDTH // 2, btn_y + 66)))

    def render(self):
        if self.state == STATE_LEVEL_SELECT:
            self.draw_menu_level_select()
        elif self.state == STATE_WORD_SELECT:
            self.draw_menu_word_select()
        elif self.state in (STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER, STATE_VICTORY):
            self.draw_game_arena()
        pygame.display.flip()


def main():
    game = EducationalSnakeGame()
    while True:
        game.handle_events()
        game.update()
        game.render()
        clock.tick(30)


if __name__ == "__main__":
    main()
