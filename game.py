import pygame
import random
import sys

SCREEN_WIDTH  = 800
SCREEN_HEIGHT = 600
FPS           = 60

GAME_DURATION   = 90     
WIN_SCORE       = 3         
OBJECT_LIFETIME = 2.0       
MIN_SPAWN_DELAY = 1.0       
MAX_SPAWN_DELAY = 3.0       

BLACK      = (  0,   0,   0)
WHITE      = (255, 255, 255)
DARK_BG    = ( 20,  20,  40)
GREEN      = ( 50, 220, 100)
RED        = (220,  50,  50)
YELLOW     = (255, 220,   0)
CYAN       = (  0, 200, 255)
ORANGE     = (255, 140,   0)
GRAY       = (150, 150, 150)
LIGHT_BLUE = (180, 220, 255)

FISH = "fish"
BOMB = "bomb"

def create_game_state():
    return {

        "score_p1": 0,
        "score_p2": 0,

        "time_remaining": GAME_DURATION,

        "current_object": None,
        "object_timer":   0.0,
        "object_caught":  False,

        "spawn_timer": random.uniform(MIN_SPAWN_DELAY, MAX_SPAWN_DELAY),

        "feedback_text":  "",
        "feedback_color": WHITE,
        "feedback_timer": 0.0,

        "game_over":   False,
        "result_text": "",
    }

def try_spawn_object(state, dt):
    
    if state["current_object"] is not None:
        return

    state["spawn_timer"] -= dt

    if state["spawn_timer"] <= 0:
        state["current_object"] = random.choice([FISH, BOMB])
        state["object_timer"]   = 0.0
        state["object_caught"]  = False

def expire_object(state):
    state["current_object"] = None
    state["spawn_timer"]    = random.uniform(MIN_SPAWN_DELAY, MAX_SPAWN_DELAY)

def apply_catch(state, player):
    
    obj = state["current_object"]
    delta = +1 if obj == FISH else -1
    label = "FISH! +1" if obj == FISH else "BOMB! -1"

    if player == 1:
        state["score_p1"] += delta
        state["feedback_text"]  = f"P1 caught {label}"
        state["feedback_color"] = GREEN if delta > 0 else ORANGE
    else:
        state["score_p2"] += delta
        state["feedback_text"]  = f"P2 caught {label}"
        state["feedback_color"] = CYAN if delta > 0 else ORANGE

    state["feedback_timer"] = 1.2
    state["object_caught"]  = True
    expire_object(state)

def check_win_condition(state):
    if state["score_p1"] >= WIN_SCORE:
        state["game_over"]   = True
        state["result_text"] = "🏆  PLAYER 1 WINS!"
    elif state["score_p2"] >= WIN_SCORE:
        state["game_over"]   = True
        state["result_text"] = "🏆  PLAYER 2 WINS!"

def handle_keypress(state, key):
   
    if state["current_object"] is None:
        return 
    if state["object_caught"]:
        return

    if key == pygame.K_a:
        apply_catch(state, player=1)
        check_win_condition(state)
    elif key == pygame.K_l:
        apply_catch(state, player=2)
        check_win_condition(state)

def update_timers(state, dt):
    
    if not state["game_over"]:
        state["time_remaining"] -= dt
        if state["time_remaining"] <= 0:
            state["time_remaining"] = 0
            state["game_over"]      = True
           
            s1, s2 = state["score_p1"], state["score_p2"]
            if s1 > s2:
                state["result_text"] = "⏱  TIME UP!  Player 1 Wins!"
            elif s2 > s1:
                state["result_text"] = "⏱  TIME UP!  Player 2 Wins!"
            else:
                state["result_text"] = "⏱  TIME UP!  It's a Tie!"

    if state["current_object"] is not None and not state["object_caught"]:
        state["object_timer"] += dt
        if state["object_timer"] >= OBJECT_LIFETIME:
            expire_object(state)

    if state["feedback_timer"] > 0:
        state["feedback_timer"] -= dt

def draw_object(surface, obj_type):
    cx, cy = SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2
    radius = 55

    if obj_type == FISH:

        pygame.draw.circle(surface, GREEN,(cx, cy), radius)
        tail_pts = [(cx + radius, cy - 20),
                    (cx + radius + 30, cy - 35),
                    (cx + radius + 30, cy + 35),
                    (cx + radius, cy + 20)]
        pygame.draw.polygon(surface, GREEN, tail_pts)

    else:
        pygame.draw.circle(surface, RED,    (cx, cy), radius)
        pygame.draw.line(surface, YELLOW, (cx, cy - radius),
                         (cx + 20, cy - radius - 28), 5)

def draw_timer_bar(surface, state, font_small):
    if state["current_object"] is None:
        return
    bar_w  = 200
    bar_h  = 12
    bx     = SCREEN_WIDTH // 2 - bar_w // 2
    by     = SCREEN_HEIGHT // 2 + 80

    ratio     = max(0, 1.0 - state["object_timer"] / OBJECT_LIFETIME)
    fill_w    = int(bar_w * ratio)
    bar_color = GREEN if ratio > 0.5 else (YELLOW if ratio > 0.25 else RED)

    pygame.draw.rect(surface, GRAY,      (bx, by, bar_w, bar_h), border_radius=6)
    if fill_w > 0:
        pygame.draw.rect(surface, bar_color, (bx, by, fill_w, bar_h), border_radius=6)
    pygame.draw.rect(surface, WHITE,     (bx, by, bar_w, bar_h), 2, border_radius=6)


def draw_hud(surface, state, font_large, font_medium, font_small):

    secs       = int(state["time_remaining"])
    mins_str   = f"{secs // 60}:{secs % 60:02d}"
    clock_surf = font_large.render(mins_str, True, YELLOW)
    surface.blit(clock_surf,
                 (SCREEN_WIDTH // 2 - clock_surf.get_width() // 2, 14))

    p1_label = font_medium.render("PLAYER 1", True, LIGHT_BLUE)
    p1_key   = font_small.render("[A]",       True, GRAY)
    p1_score = font_large.render(str(state["score_p1"]), True, WHITE)
    surface.blit(p1_label, (40, 20))
    surface.blit(p1_key,   (40, 52))
    surface.blit(p1_score, (40, 72))

    p2_label = font_medium.render("PLAYER 2", True, CYAN)
    p2_key   = font_small.render("[L]",       True, GRAY)
    p2_score = font_large.render(str(state["score_p2"]), True, WHITE)
    surface.blit(p2_label,
                 (SCREEN_WIDTH - 40 - p2_label.get_width(), 20))
    surface.blit(p2_key,
                 (SCREEN_WIDTH - 40 - p2_key.get_width(),   52))
    surface.blit(p2_score,
                 (SCREEN_WIDTH - 40 - p2_score.get_width(), 72))

    if state["feedback_timer"] > 0 and state["feedback_text"]:
        fb_surf = font_medium.render(state["feedback_text"], True,
                                     state["feedback_color"])
        surface.blit(fb_surf,
                     (SCREEN_WIDTH // 2 - fb_surf.get_width() // 2,
                      SCREEN_HEIGHT - 60))

    if state["current_object"] is None and not state["game_over"]:
        hint = font_small.render("Get ready…", True, GRAY)
        surface.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2,
                            SCREEN_HEIGHT // 2 - 14))

    goal = font_small.render(f"First to {WIN_SCORE} points wins", True, GRAY)
    surface.blit(goal, (SCREEN_WIDTH // 2 - goal.get_width() // 2,
                        SCREEN_HEIGHT - 28))

def draw_game_over(surface, state, font_large, font_medium):

    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surface.blit(overlay, (0, 0))

    result_surf = font_large.render(state["result_text"], True, YELLOW)
    surface.blit(result_surf,
                 (SCREEN_WIDTH // 2 - result_surf.get_width() // 2,
                  SCREEN_HEIGHT // 2 - 60))

    score_str  = f"P1: {state['score_p1']}   |   P2: {state['score_p2']}"
    score_surf = font_medium.render(score_str, True, WHITE)
    surface.blit(score_surf,
                 (SCREEN_WIDTH // 2 - score_surf.get_width() // 2,
                  SCREEN_HEIGHT // 2 + 10))

    restart = font_medium.render("Press R to restart  or  ESC to quit", True, GRAY)
    surface.blit(restart,
                 (SCREEN_WIDTH // 2 - restart.get_width() // 2,
                  SCREEN_HEIGHT // 2 + 70))

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Reaction Game – 2 Players")
    clock = pygame.time.Clock()

    font_large  = pygame.font.SysFont("Arial", 52, bold=True)
    font_medium = pygame.font.SysFont("Arial", 30, bold=True)
    font_small  = pygame.font.SysFont("Arial", 20)

    state = create_game_state()

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if state["game_over"]:
                    if event.key == pygame.K_r:
                        state = create_game_state()
                else:
                    handle_keypress(state, event.key)

        if not state["game_over"]:
            update_timers(state, dt)
            try_spawn_object(state, dt)

        screen.fill(DARK_BG)

        if state["current_object"] is not None:
            draw_object(screen, state["current_object"])
            draw_timer_bar(screen, state, font_small)

        draw_hud(screen, state, font_large, font_medium, font_small)

        if state["game_over"]:
            draw_game_over(screen, state, font_large, font_medium)

        pygame.display.flip()


if __name__ == "__main__":
    main()