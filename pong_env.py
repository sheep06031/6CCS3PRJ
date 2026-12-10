import random

W = H = 240             # display
R = 10                  # ball's radius
SPEED = 4               # ball's velocity
PX, PW, PH = 10, 10, 40 # paddle X, width, height
PSTEP = 3               # distance for paddle each time

# action 0 = up, 1 = stay, 2 = down
ACTIONS = [-PSTEP, 0, PSTEP]
#Number of bins
NB = 6 

class PongEnv:
    def reset(self):
        self.bx = 120.0
        self.by = random.uniform(R, H - R)
        self.vx = random.choice([-1,1])
        self.vy = random.choice([-1,1])
        self.py = 100
        return self.obs()

    def obs(self):
        return (self.bx, self.by, self.vx, self.vy, self.py)

    def step(self, a):
        new_py = self.py + ACTIONS[a]
        new_py = max(0, min(H - PH, new_py))
        self.py = new_py

        self.bx += self.vx * SPEED
        self.by += self.vy * SPEED

        reward = 0
        done = False

        if self.by <= R:
            self.by = R
            self.vy *= -1
        if self.by >= H - R:
            self.by = H - R
            self.vy *= -1
        if self.bx >= W - R:
            self.bx = W - R
            self.vx *= -1

        if (self.vx < 0 and
            self.bx - R <= PX + PW and
            self.bx + R >= PX and
            self.by + R >= self.py and
            self.by - R <= self.py + PH):
            self.bx = PX + PW + R
            self.vx *= -1
            reward = 1

        if self.bx <= R:
            reward = -1
            done = True

        return self.obs(), reward, done

def get_state(obs):
    bx, by, vx, vy, py = obs
    bx_bin = min(NB - 1, int(bx * NB / W ))
    by_bin = min(NB - 1, int(by * NB / H ))
    vx_bin = vx
    vy_bin = vy
    py_bin = min(NB - 1, int(py * NB / ((H - PH))))
    return (bx_bin, by_bin, vx_bin, vy_bin, py_bin)



