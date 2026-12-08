import pygame
import time
import random
import os

pygame.font.init()

WIDTH, HEIGHT = 1000, 800
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arrow Dodge")

# ব্যাকগ্রাউন্ড ছবি লোড ও স্ক্রিনের মাপে স্কেল করা
BG_PATH = "bg.jpg"
if os.path.exists(BG_PATH):
    BG = pygame.transform.scale(pygame.image.load(BG_PATH), (WIDTH, HEIGHT))
else:
    BG = None

PLAYER_RADIUS = 24
PLAYER_VEL = 5

ARROW_WIDTH, ARROW_HEIGHT = 18, 28
BASE_ARROW_VEL = 3
ARROW_SPEED_PER_SEC = 0.20

ARROW_COLOR = "#7CFC00"  # টিয়া রঙ

FONT = pygame.font.SysFont("comicsans", 26)
HIGHSCORE_FILE = "highscore.txt"


def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip() or 0)
        except ValueError:
            return 0
    return 0


def save_highscore(score):
    with open(HIGHSCORE_FILE, "w") as f:
        f.write(str(score))


def draw_arrow(surface, rect):
    """নিচের দিকে তাক করা টিয়া রঙের তীর আঁকে"""
    x, y, w, h = rect.x, rect.y, rect.width, rect.height
    cx = x + w // 2
    head_top = y + int(h * 0.45)

    pygame.draw.line(surface, ARROW_COLOR, (cx, y), (cx, head_top), 3)
    points = [
        (x, head_top),
        (x + w, head_top),
        (cx, y + h),
    ]
    pygame.draw.polygon(surface, ARROW_COLOR, points)


def circle_rect_collision(circle_pos, radius, rect):
    """গোল প্লেয়ার এবং তীরের বক্সের মধ্যে সংঘর্ষ চেক করে"""
    cx, cy = circle_pos
    closest_x = max(rect.left, min(cx, rect.right))
    closest_y = max(rect.top, min(cy, rect.bottom))
    dx = cx - closest_x
    dy = cy - closest_y
    return (dx * dx + dy * dy) <= (radius * radius)


def draw_background():
    if BG is not None:
        WIN.blit(BG, (0, 0))
    else:
        WIN.fill("black")


def draw(player_pos, arrows, score, high_score, last_score, level, dodged, arrow_vel):
    draw_background()

    WIN.blit(FONT.render(f"Level: {level}", 1, "cyan"), (10, 10))
    WIN.blit(FONT.render(f"Score: {score}s", 1, "white"), (10, 42))
    WIN.blit(FONT.render(f"Dodged: {dodged}", 1, "yellow"), (10, 74))
    WIN.blit(FONT.render(f"Speed: {arrow_vel:.1f}", 1, "orange"), (10, 106))

    high_txt = FONT.render(f"Highest: {high_score}s", 1, "green")
    last_str = f"{last_score}s" if last_score is not None else "N/A"
    last_txt = FONT.render(f"Last: {last_str}", 1, "pink")

    WIN.blit(high_txt, (WIDTH - high_txt.get_width() - 10, 10))
    WIN.blit(last_txt, (WIDTH - last_txt.get_width() - 10, 42))

    pygame.draw.circle(
        WIN, "red", (int(player_pos[0]), int(player_pos[1])), PLAYER_RADIUS
    )

    for arrow in arrows:
        draw_arrow(WIN, arrow)

    pygame.display.update()


def game_over_screen(score, high_score, level, dodged):
    while True:
        draw_background()
        lines = [
            "You Lost!",
            f"Level: {level} | Arrows Dodged: {dodged}",
            f"Last Score: {score}s | Highest Score: {high_score}s",
            "Press R to Restart or ESC to Quit",
        ]
        for i, text in enumerate(lines):
            rendered = FONT.render(text, 1, "red" if i == 0 else "white")
            WIN.blit(
                rendered,
                (WIDTH / 2 - rendered.get_width() / 2, HEIGHT / 2 - 70 + i * 38),
            )

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True
                if event.key == pygame.K_ESCAPE:
                    return False


def main():
    high_score = load_highscore()
    last_score = None

    while True:
        player_pos = [float(WIDTH // 2), float(HEIGHT - PLAYER_RADIUS - 10)]
        clock = pygame.time.Clock()
        start_time = time.time()

        arrow_add_increment = 2000
        arrow_count = 0
        arrows = []
        dodged = 0
        hit = False

        while not hit:
            arrow_count += clock.tick(60)
            elapsed = time.time() - start_time
            score = round(elapsed)
            level = 1 + int(elapsed) // 10
            arrow_vel = BASE_ARROW_VEL + elapsed * ARROW_SPEED_PER_SEC

            if arrow_count > arrow_add_increment:
                for _ in range(3):
                    arrow_x = random.randint(0, WIDTH - ARROW_WIDTH)
                    arrows.append(
                        pygame.Rect(arrow_x, -ARROW_HEIGHT, ARROW_WIDTH, ARROW_HEIGHT)
                    )
                arrow_add_increment = max(200, arrow_add_increment - 50)
                arrow_count = 0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

            keys = pygame.key.get_pressed()
            if (
                keys[pygame.K_LEFT] or keys[pygame.K_a]
            ) and player_pos[0] - PLAYER_VEL >= PLAYER_RADIUS:
                player_pos[0] -= PLAYER_VEL
            if (
                keys[pygame.K_RIGHT] or keys[pygame.K_d]
            ) and player_pos[0] + PLAYER_VEL <= WIDTH - PLAYER_RADIUS:
                player_pos[0] += PLAYER_VEL
            if (
                keys[pygame.K_UP] or keys[pygame.K_w]
            ) and player_pos[1] - PLAYER_VEL >= PLAYER_RADIUS:
                player_pos[1] -= PLAYER_VEL
            if (
                keys[pygame.K_DOWN] or keys[pygame.K_s]
            ) and player_pos[1] + PLAYER_VEL <= HEIGHT - PLAYER_RADIUS:
                player_pos[1] += PLAYER_VEL

            for arrow in arrows[:]:
                arrow.y += arrow_vel
                if arrow.y > HEIGHT:
                    arrows.remove(arrow)
                    dodged += 1
                elif circle_rect_collision(player_pos, PLAYER_RADIUS, arrow):
                    arrows.remove(arrow)
                    hit = True
                    break

            draw(
                player_pos,
                arrows,
                score,
                high_score,
                last_score,
                level,
                dodged,
                arrow_vel,
            )

        last_score = score
        if score > high_score:
            high_score = score
            save_highscore(high_score)

        if not game_over_screen(score, high_score, level, dodged):
            pygame.quit()
            return


if __name__ == "__main__":
    main()
