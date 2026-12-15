"""Pong game rules (no display code), shared by the PC and the CLUE.

Screen is 240 x 240, y grows downwards.
Agent paddle at the top. Bottom is a wall in training, the human paddle in play.
"""
import random

# sizes in pixels
W = H = 240
R = 10                      # ball radius
SPEED_Y = 4
SPEED_X = 2                 # x step = vx * SPEED_X
PY, PW, PH = 10, 40, 10     # agent paddle: y, width, height
HUMAN_Y = H - 10 - PH
PSTEP = 3                   # paddle step

# horizontal speed levels, chosen by where the ball hits a paddle
VX_LEVELS = (-3, -2, -1, 1, 2, 3)
N_VX = len(VX_LEVELS)

# 0 = left, 1 = stay, 2 = right
ACTIONS = (-PSTEP, 0, PSTEP)
N_ACTIONS = len(ACTIONS)

NB = 8                                  # bins per position
N_STATES = NB * NB * N_VX * 2 * NB      # bx, by, vx, vy, px


def _to_bin(value, max_value):
    return min(NB - 1, int(value * NB / max_value))


def _vx_index(vx):
    # -3..-1, 1..3  ->  0..5
    return vx + 3 if vx < 0 else vx + 2


def _bounce_vx(ball_x, paddle_x):
    # split the paddle (plus the ball radius on each side) into N_VX zones
    contact = ball_x - (paddle_x - R)
    zone = int(contact * N_VX / (PW + 2 * R))
    zone = max(0, min(N_VX - 1, zone))
    return VX_LEVELS[zone]


class PongEnv:

    def reset(self):
        self.bx = random.uniform(R, W - R)
        self.by = H / 2
        self.vx = random.choice(VX_LEVELS)
        self.vy = random.choice((-1, 1))
        self.px = (W - PW) // 2
        self.winner = None          # only used in play mode
        return self.state()

    def state(self):
        # one int instead of a tuple: no new object every step
        bx = _to_bin(self.bx, W)
        by = _to_bin(self.by, H)
        px = _to_bin(self.px, W - PW)
        vx = _vx_index(self.vx)
        vy = 0 if self.vy < 0 else 1
        return (((bx * NB + by) * N_VX + vx) * 2 + vy) * NB + px

    def step(self, action, human_x=None):
        """human_x is None in training (bottom wall). Returns (state, reward, done)."""
        self.px = max(0, min(W - PW, self.px + ACTIONS[action]))

        self.bx += self.vx * SPEED_X
        self.by += self.vy * SPEED_Y
        reward = 0
        done = False

        # side walls
        if self.bx <= R:
            self.bx = R
            self.vx = abs(self.vx)
        elif self.bx >= W - R:
            self.bx = W - R
            self.vx = -abs(self.vx)

        # agent paddle
        if (self.vy < 0
                and self.by - R <= PY + PH and self.by + R >= PY
                and self.bx + R >= self.px and self.bx - R <= self.px + PW):
            self.by = PY + PH + R
            self.vy = 1
            self.vx = _bounce_vx(self.bx, self.px)
            reward = 1

        # agent missed
        if self.by <= R:
            reward = -1
            done = True
            self.winner = 'human'

        # bottom
        if human_x is None:
            if self.by >= H - R:
                self.by = H - R
                self.vy = -1
                self.vx = random.choice(VX_LEVELS)  # random return angle
        elif (self.vy > 0
                and self.by + R >= HUMAN_Y and self.by - R <= HUMAN_Y + PH
                and self.bx + R >= human_x and self.bx - R <= human_x + PW):
            self.by = HUMAN_Y - R
            self.vy = -1
            self.vx = _bounce_vx(self.bx, human_x)
        elif self.by >= H - R:
            done = True
            self.winner = 'agent'

        return self.state(), reward, done