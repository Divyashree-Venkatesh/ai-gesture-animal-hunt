# cd "C:\Users\divya\OneDrive\Desktop\snake game"
# venv\Scripts\activate
# python snake_game.py



# pip uninstall pygame -y
# pip install --no-cache-dir pygame
# python -c "import pygame; print(pygame.__version__)" 
# should show 2.6.1

# taskkill /F /IM python.exe
# to stop 



# py -3.10 -m venv venv
# venv\Scripts\activate
# pip install -r requirements.txt






import pygame
import cv2
import mediapipe as mp
import threading
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 900, 600
background = pygame.image.load("assets/forest.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

BG = (15, 15, 25)
WHITE = (240, 240, 240)
CYAN = (0, 255, 255)
RED = (255, 80, 80)

# ---------------- HAND TRACKING ----------------
hand_x, hand_y = WIDTH // 2, HEIGHT // 2
running = True
lock = threading.Lock()

# ---------------- CAMERA THREAD ----------------
def camera():
    global hand_x, hand_y, running

    cap = cv2.VideoCapture(0)

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    while running:
        ret, frame = cap.read()
        if not ret:
            continue

        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        if results.multi_hand_landmarks:
            lm = results.multi_hand_landmarks[0].landmark[9]

            with lock:
                hand_x = int(lm.x * WIDTH)
                hand_y = int(lm.y * HEIGHT)

            cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 10, (0, 255, 0), -1)

        cv2.imshow("Camera - Press ESC", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            running = False
            break

    cap.release()
    cv2.destroyAllWindows()

threading.Thread(target=camera, daemon=True).start()

# ---------------- LOAD ASSETS ----------------
assets = {
    "cat": pygame.transform.scale(pygame.image.load("assets/animal-cat.png"), (80, 80)),
    "dog": pygame.transform.scale(pygame.image.load("assets/animal-dog.png"), (80, 80)),
    "fox": pygame.transform.scale(pygame.image.load("assets/animal-fox.png"), (80, 80)),
    "panda": pygame.transform.scale(pygame.image.load("assets/animal-panda.png"), (80, 80)),
    "tiger": pygame.transform.scale(pygame.image.load("assets/animal-tiger.png"), (80, 80)),
}

types = list(assets.keys())

# ---------------- SPAWN ----------------
def spawn(animal_type=None, existing=None):

    if existing is None:
        existing = globals().get("targets", [])

    while True:

        x = random.randint(80, WIDTH - 120)
        y = random.randint(120, HEIGHT - 120)

        valid = True

        for obj in existing:

            dx = x - obj["x"]
            dy = y - obj["y"]

            if math.sqrt(dx*dx + dy*dy) < 120:
                valid = False
                break

        if valid:
            return {
                "x": x,
                "y": y,
                "type": animal_type if animal_type else random.choice(types)
            }

# ---------------- ROUND ----------------

NUM_ANIMALS = 10

def create_round():
    global target_type

    target_type = random.choice(types)

    objs = []

    for _ in range(4):
        objs.append(spawn(target_type, objs))

    while len(objs) < NUM_ANIMALS:
        objs.append(spawn(None, objs))

    return objs


# ---------------- GAME STATE ----------------
cursor = [WIDTH // 2, HEIGHT // 2]
score = 0
game_over = False

target_type = random.choice(types)
targets = create_round()

font = pygame.font.SysFont("arial", 30)


# ---------------- DIST ----------------
def dist(x1, y1, x2, y2):
    return math.sqrt((x1-x2)**2 + (y1-y2)**2)

# ---------------- MAIN LOOP ----------------
while True:
    screen.blit(background, (0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            cv2.destroyAllWindows()
            pygame.quit()

            import os
            os._exit(0)

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_q:
                running = False
                cv2.destroyAllWindows()
                pygame.quit()

                import os
                os._exit(0)

            if game_over and event.key == pygame.K_r:
                score = 0
                game_over = False
                targets = create_round()

    # ---------------- HAND -> CURSOR ----------------
    with lock:
        hx, hy = hand_x, hand_y

    cursor[0] += (hx - cursor[0]) * 0.25
    cursor[1] += (hy - cursor[1]) * 0.25

    x, y = int(cursor[0]), int(cursor[1])

    # ---------------- GAME ----------------
    if not game_over:

        panel = pygame.Surface((330, 120))
        panel.set_alpha(180)
        panel.fill((0, 0, 0))

        screen.blit(panel, (10, 10))

        screen.blit(
            font.render(f"FIND : {target_type.upper()}", True, (255, 255, 0)),
            (20, 20)
        )

        screen.blit(
            font.render(f"SCORE : {score}", True, WHITE),
            (20, 55)
        )
        
        screen.blit(
            font.render("Q = Quit", True, WHITE),
            (20, 90)
        )

        # draw targets
        for t in targets:
            screen.blit(assets[t["type"]], (t["x"], t["y"]))

        # collision
        for t in targets[:]:

            if dist(x, y, t["x"] + 40, t["y"] + 40) < 35:

                if t["type"] != target_type:
                    game_over = True

                else:

                    score += 1
                    targets.remove(t)

                    target_count = sum(
                    1 for obj in targets
                    if obj["type"] == target_type
                )

                    if target_count < 4:
                        targets.append(spawn(target_type))

                    while len(targets) < NUM_ANIMALS:
                        targets.append(spawn())

                    if score % 5 == 0:
                        targets = create_round()

                break

    else:
        screen.blit(font.render("GAME OVER", True, RED), (380, 250))
        screen.blit(font.render("Press R to Restart", True, WHITE), (320, 300))

    # ---------------- CURSOR ----------------
    pygame.draw.circle(screen, CYAN, (x, y), 18, 3)
    pygame.draw.circle(screen, CYAN, (x, y), 8)

    pygame.display.update()
    clock.tick(60)
    