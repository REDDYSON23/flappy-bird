import pygame
import random
import sys
import os

pygame.init()

WIDTH = 480
HEIGHT = 800

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Friends")

clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (45, 190, 75)
DARK_GREEN = (30, 150, 55)
YELLOW = (255, 220, 0)
BUTTON_GREEN = (40, 190, 70)

ASSET_FOLDER = "assets"


def find_asset(name):
    extensions = [".png", ".jpg", ".jpeg"]

    for extension in extensions:
        path = os.path.join(
            ASSET_FOLDER,
            name + extension
        )

        if os.path.exists(path):
            return path

    return None


def load_background():

    path = find_asset("background")

    if path is None:
        print("ERROR: background image not found!")
        print("Put background.png or background.jpg inside assets folder.")
        pygame.quit()
        sys.exit()

    image = pygame.image.load(path).convert()

    image = pygame.transform.scale(
        image,
        (WIDTH, HEIGHT)
    )

    return image


def load_friend(path):

    image = pygame.image.load(path).convert()

    width, height = image.get_size()

    # Use the upper part of the photo
    crop_height = int(height * 0.55)

    crop_width = min(
        width,
        crop_height
    )

    # Center horizontally
    x = (width - crop_width) // 2

    # Start from the top so the head is captured
    y = 0

    image = image.subsurface(
        pygame.Rect(
            x,
            y,
            crop_width,
            crop_height
        )
    ).copy()

    image = pygame.transform.smoothscale(
        image,
        (70, 70)
    )

    return image


background = load_background()

friend_images = []

for i in range(1, 9):

    path = find_asset(
        f"person{i}"
    )

    if path is None:

        print(
            f"ERROR: person{i}.jpg not found!"
        )

        pygame.quit()
        sys.exit()

    friend_images.append(
        load_friend(path)
    )


selected_friend = 0

bird_x = 90
bird_y = HEIGHT // 2
bird_velocity = 0

bird_size = 58

gravity = 0.45
flap_strength = -9

pipe_width = 80
pipe_gap = 190
pipe_speed = 4

pipes = []

score = 0
high_score = 0

game_state = "selection"

font = pygame.font.Font(None, 60)
big_font = pygame.font.Font(None, 75)
small_font = pygame.font.Font(None, 34)
tiny_font = pygame.font.Font(None, 28)

selection_positions = [
    (80, 190),
    (250, 190),
    (80, 290),
    (250, 290),
    (80, 390),
    (250, 390),
    (80, 490),
    (250, 490)
]

play_button = pygame.Rect(
    140,
    610,
    200,
    70
)


def create_pipe():

    top_height = random.randint(
        120,
        400
    )

    top_pipe = pygame.Rect(
        WIDTH,
        0,
        pipe_width,
        top_height
    )

    bottom_pipe = pygame.Rect(
        WIDTH,
        top_height + pipe_gap,
        pipe_width,
        HEIGHT - (
            top_height + pipe_gap
        )
    )

    return {
        "top": top_pipe,
        "bottom": bottom_pipe,
        "passed": False
    }


def start_game():

    global bird_y
    global bird_velocity
    global pipes
    global score
    global game_state

    bird_y = HEIGHT // 2

    bird_velocity = 0

    pipes = [
        create_pipe()
    ]

    score = 0

    game_state = "playing"


def flap():

    global bird_velocity

    bird_velocity = flap_strength


def draw_text(
    text,
    font_type,
    position,
    color=WHITE,
    center=True
):

    text_surface = font_type.render(
        text,
        True,
        color
    )

    if center:

        x = position[0] - (
            text_surface.get_width() // 2
        )

        y = position[1] - (
            text_surface.get_height() // 2
        )

    else:

        x = position[0]
        y = position[1]

    screen.blit(
        text_surface,
        (x, y)
    )


def draw_selection_screen():

    screen.blit(
        background,
        (0, 0)
    )

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill(
        (0, 0, 0, 100)
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    draw_text(
        "FLAPPY FRIENDS",
        big_font,
        (WIDTH // 2, 55)
    )

    draw_text(
        "CHOOSE YOUR FRIEND",
        small_font,
        (WIDTH // 2, 115)
    )

    for i in range(8):

        x, y = selection_positions[i]

        center_x = x + 35
        center_y = y + 35

        if i == selected_friend:

            pygame.draw.circle(
                screen,
                YELLOW,
                (center_x, center_y),
                43
            )

        pygame.draw.circle(
            screen,
            WHITE,
            (center_x, center_y),
            37
        )

        # Make the image circular
        mask = pygame.Surface(
            (70, 70),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            mask,
            WHITE,
            (35, 35),
            35
        )

        friend = friend_images[i].copy()

        friend.set_colorkey(
            (0, 0, 0)
        )

        screen.blit(
            friend,
            (x, y)
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (center_x, center_y),
            36,
            3
        )

        draw_text(
            str(i + 1),
            tiny_font,
            (center_x, y + 78)
        )

    pygame.draw.rect(
        screen,
        BUTTON_GREEN,
        play_button,
        border_radius=20
    )

    draw_text(
        "PLAY",
        font,
        play_button.center
    )


def draw_pipes():

    for pipe in pipes:

        pygame.draw.rect(
            screen,
            GREEN,
            pipe["top"]
        )

        pygame.draw.rect(
            screen,
            GREEN,
            pipe["bottom"]
        )

        top_cap = pygame.Rect(
            pipe["top"].x - 5,
            pipe["top"].bottom - 25,
            pipe_width + 10,
            25
        )

        bottom_cap = pygame.Rect(
            pipe["bottom"].x - 5,
            pipe["bottom"].top,
            pipe_width + 10,
            25
        )

        pygame.draw.rect(
            screen,
            DARK_GREEN,
            top_cap
        )

        pygame.draw.rect(
            screen,
            DARK_GREEN,
            bottom_cap
        )


def draw_player():

    player_image = friend_images[
        selected_friend
    ]

    player_image = pygame.transform.smoothscale(
        player_image,
        (bird_size, bird_size)
    )

    screen.blit(
        player_image,
        (
            bird_x,
            int(bird_y)
        )
    )


def draw_game():

    screen.blit(
        background,
        (0, 0)
    )

    draw_pipes()

    draw_player()

    draw_text(
        str(score),
        big_font,
        (WIDTH // 2, 55)
    )


def draw_game_over():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill(
        (0, 0, 0, 140)
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    draw_text(
        "GAME OVER",
        big_font,
        (WIDTH // 2, 240)
    )

    draw_text(
        "Score: " + str(score),
        small_font,
        (WIDTH // 2, 330)
    )

    draw_text(
        "Best: " + str(high_score),
        small_font,
        (WIDTH // 2, 375)
    )

    restart_button = pygame.Rect(
        110,
        450,
        260,
        75
    )

    pygame.draw.rect(
        screen,
        BUTTON_GREEN,
        restart_button,
        border_radius=20
    )

    draw_text(
        "TAP TO RESTART",
        small_font,
        restart_button.center
    )


def select_friend(position):

    global selected_friend

    for i in range(8):

        x, y = selection_positions[i]

        selection_rect = pygame.Rect(
            x - 10,
            y - 10,
            90,
            90
        )

        if selection_rect.collidepoint(
            position
        ):

            selected_friend = i

            return True

    return False


running = True

while running:

    clock.tick(60)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                running = False

            if event.key == pygame.K_SPACE:

                if game_state == "selection":

                    start_game()
                    flap()

                elif game_state == "playing":

                    flap()

                elif game_state == "gameover":

                    start_game()
                    flap()

            if event.key == pygame.K_r:

                if game_state == "gameover":

                    start_game()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                position = event.pos

                if game_state == "selection":

                    if not select_friend(position):

                        if play_button.collidepoint(
                            position
                        ):

                            start_game()

                elif game_state == "playing":

                    flap()

                elif game_state == "gameover":

                    start_game()
                    flap()

        if event.type == pygame.FINGERDOWN:

            position = (
                int(event.x * WIDTH),
                int(event.y * HEIGHT)
            )

            if game_state == "selection":

                if not select_friend(position):

                    if play_button.collidepoint(
                        position
                    ):

                        start_game()

            elif game_state == "playing":

                flap()

            elif game_state == "gameover":

                start_game()
                flap()

    if game_state == "playing":

        bird_velocity += gravity

        bird_y += bird_velocity

        bird_rect = pygame.Rect(
            bird_x,
            int(bird_y),
            bird_size,
            bird_size
        )

        for pipe in pipes:

            pipe["top"].x -= pipe_speed
            pipe["bottom"].x -= pipe_speed

        if pipes[-1]["top"].x < WIDTH - 250:

            pipes.append(
                create_pipe()
            )

        if pipes[0]["top"].right < 0:

            pipes.pop(0)

        for pipe in pipes:

            if (
                not pipe["passed"]
                and pipe["top"].right < bird_x
            ):

                pipe["passed"] = True

                score += 1

                if score > high_score:

                    high_score = score

            if bird_rect.colliderect(
                pipe["top"]
            ):

                game_state = "gameover"

            if bird_rect.colliderect(
                pipe["bottom"]
            ):

                game_state = "gameover"

        if bird_y < 0:

            bird_y = 0

            game_state = "gameover"

        if bird_y + bird_size >= HEIGHT:

            bird_y = HEIGHT - bird_size

            game_state = "gameover"

    if game_state == "selection":

        draw_selection_screen()

    elif game_state == "playing":

        draw_game()

    elif game_state == "gameover":

        draw_game()

        draw_game_over()

    pygame.display.flip()


pygame.quit()
sys.exit()