"""CLUE entry point.

Press A and B together within 3 s of start-up to train first, then play.
Otherwise the game starts with an untrained agent.
Human paddle: A = left, B = right. Nothing is saved, so reset clears the Q-table.
"""
import gc
import time
import board
import digitalio
import displayio
from adafruit_display_shapes.circle import Circle
from adafruit_display_shapes.rect import Rect

from pong_env import PongEnv, N_STATES, N_ACTIONS, NB, W, R, PY, PW, PH, PSTEP, HUMAN_Y
from pong_agent import QTable, QLearningAgent, train

FPS = 60


def make_button(pin):
    button = digitalio.DigitalInOut(pin)
    button.switch_to_input(pull=digitalio.Pull.UP)
    return button                   # False while pressed


def free_memory():
    gc.collect()
    return gc.mem_free()

def both_pressed_within(button_a, button_b, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if not button_a.value and not button_b.value:
            return True
        time.sleep(0.05)
    return False


def play(agent, button_left, button_right):
    env = PongEnv()
    s = env.reset()
    human_x = (W - PW) // 2

    ball = Circle(x0=int(env.bx), y0=int(env.by), r=R, fill=0xFFF000, outline=0xFFF000)
    agent_paddle = Rect(x=env.px, y=PY, width=PW, height=PH, fill=0x00FFFF)
    human_paddle = Rect(x=human_x, y=HUMAN_Y, width=PW, height=PH, fill=0xFFFFFF)
    group = displayio.Group()
    for shape in (ball, agent_paddle, human_paddle):
        group.append(shape)
    board.DISPLAY.root_group = group

    score = {'agent': 0, 'human': 0}
    while True:
        if not button_left.value and button_right.value:
            human_x = max(0, human_x - PSTEP)
        elif not button_right.value and button_left.value:
            human_x = min(W - PW, human_x + PSTEP)

        a = agent.act(s, explore=False)
        s, reward, done = env.step(a, human_x)

        ball.x0 = int(env.bx)
        ball.y0 = int(env.by)
        agent_paddle.x = int(env.px)
        human_paddle.x = human_x

        if done:
            score[env.winner] += 1
            print("agent", score['agent'], "- human", score['human'])
            time.sleep(0.5)
            s = env.reset()

        time.sleep(1 / FPS)


def main():
    button_left = make_button(board.BUTTON_A)
    button_right = make_button(board.BUTTON_B)
    print("Press A and B together within 3 seconds to train first...")
    train_first = both_pressed_within(button_left, button_right, 3)

    print("free before table:", free_memory())
    agent = QLearningAgent(QTable(N_STATES, N_ACTIONS))
    print("NB =", NB, " Q-table bytes:", agent.table.size_bytes(),
          " free after table:", free_memory())

    if train_first:
        print("TRAINING on the board")
        train(agent, free_memory=free_memory)
        print("training done -> play")
    else:
        print("PLAY (untrained agent). Press A+B after reset to train first.")

    play(agent, button_left, button_right)


main()