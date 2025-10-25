import pygame
import sys
import random
import string
import tkinter as tk

# --- Settings ---
WIDTH, HEIGHT = 600, 360
BG = (30, 30, 30)
CARD = (40, 40, 40)
ACCENT = (70, 130, 180)
TEXT = (230, 230, 230)
WARN = (220, 100, 100)
FPS = 60

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Random Password Generator")
font = pygame.font.SysFont(None, 22)
bigf = pygame.font.SysFont(None, 30)
clock = pygame.time.Clock()

# --- UI widgets ---
class Button:
    def __init__(self, rect, text, color=ACCENT):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.color = color
    def draw(self, surf):
        pygame.draw.rect(surf, self.color, self.rect, border_radius=6)
        txt = font.render(self.text, True, (255,255,255))
        surf.blit(txt, txt.get_rect(center=self.rect.center))
    def clicked(self, ev):
        return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class Toggle:
    def __init__(self, pos, label, value=True):
        self.x, self.y = pos
        self.label = label
        self.value = value
        self.box = pygame.Rect(self.x, self.y, 18, 18)
    def draw(self, surf):
        pygame.draw.rect(surf, (200,200,200) if self.value else (80,80,80), self.box, border_radius=4)
        txt = font.render(self.label, True, TEXT)
        surf.blit(txt, (self.x + 30, self.y - 2))
    def handle(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.box.collidepoint(ev.pos):
            self.value = not self.value

# --- Password logic ---
def generate_password(length, use_upper, use_lower, use_digits, use_symbols):
    pools = []
    if use_lower: pools.append(string.ascii_lowercase)
    if use_upper: pools.append(string.ascii_uppercase)
    if use_digits: pools.append(string.digits)
    if use_symbols: pools.append("!@#$%^&*()-_=+[]{};:,.<>?/~`")
    if not pools:
        pools = [string.ascii_lowercase]  # fallback

    # ensure at least one from each chosen pool
    password_chars = [random.choice(p) for p in pools]
    all_chars = "".join(pools)
    if length < len(password_chars):
        # If length is smaller than number of selected categories, trim pools
        password_chars = password_chars[:length]
    else:
        password_chars += [random.choice(all_chars) for _ in range(length - len(password_chars))]
    random.shuffle(password_chars)
    return "".join(password_chars)

def copy_to_clipboard(text):
    try:
        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()  # now it stays on the clipboard after the window is closed
        root.destroy()
        return True
    except Exception:
        return False

# --- Initial state ---
length = 12
MIN_L, MAX_L = 4, 64
tog_upper = Toggle((30, 120), "Uppercase (A-Z)", True)
tog_lower = Toggle((30, 150), "Lowercase (a-z)", True)
tog_digits = Toggle((30, 180), "Digits (0-9)", True)
tog_symbols = Toggle((30, 210), "Symbols (!@#$...)", True)

btn_minus = Button((220, 70, 36, 30), "-", color=(100,100,100))
btn_plus = Button((320, 70, 36, 30), "+", color=(100,100,100))
btn_generate = Button((400, 260, 160, 40), "Generate", color=ACCENT)
btn_copy = Button((220, 260, 160, 40), "Copy", color=(80,160,100))
btn_quit = Button((520, 10, 70, 28), "Quit", color=(120,120,120))

password = generate_password(length, tog_upper.value, tog_lower.value, tog_digits.value, tog_symbols.value)
status_msg = "Ready"

# --- Drawing ---
def draw():
    screen.fill(BG)
    # card
    pygame.draw.rect(screen, CARD, (15, 15, WIDTH-30, HEIGHT-30), border_radius=8)
    # title
    screen.blit(bigf.render("Random Password Generator", True, TEXT), (30, 24))

    # length controls
    screen.blit(font.render("Length:", True, TEXT), (150, 72))
    pygame.draw.rect(screen, (50,50,50), (260, 70, 56, 30), border_radius=4)
    screen.blit(font.render(str(length), True, TEXT), (272, 73))
    btn_minus.draw(screen); btn_plus.draw(screen)

    # toggles
    for t in (tog_upper, tog_lower, tog_digits, tog_symbols):
        t.draw(screen)

    # password display box
    pygame.draw.rect(screen, (20,20,20), (30, 260-110, WIDTH-60, 80), border_radius=6)
    pwd_txt = font.render(password, True, (200,200,200))
    screen.blit(pwd_txt, (40, 260-100))
    hint = font.render("Click Generate to create a new password. Click Copy to copy to clipboard.", True, (170,170,170))
    screen.blit(hint, (40, 260-60))

    # buttons
    btn_generate.draw(screen)
    btn_copy.draw(screen)
    btn_quit.draw(screen)

    # status
    status_color = TEXT if status_msg == "Ready" else WARN
    screen.blit(font.render("Status: " + status_msg, True, status_color), (30, HEIGHT - 35))

    pygame.display.flip()

# --- Main loop ---
while True:
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
        # toggles
        for t in (tog_upper, tog_lower, tog_digits, tog_symbols):
            t.handle(ev)
        # length buttons
        if btn_minus.clicked(ev):
            length = max(MIN_L, length - 1)
        if btn_plus.clicked(ev):
            length = min(MAX_L, length + 1)
        # generate/copy/quit
        if btn_generate.clicked(ev):
            password = generate_password(length, tog_upper.value, tog_lower.value, tog_digits.value, tog_symbols.value)
            status_msg = "Generated"
        if btn_copy.clicked(ev):
            ok = copy_to_clipboard(password)
            status_msg = "Copied to clipboard" if ok else "Copy failed"
        if btn_quit.clicked(ev):
            pygame.quit(); sys.exit()

    draw()
    clock.tick(FPS)
