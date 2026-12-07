ROWS, COLS = 7, 10
WIND = [0, 0, 0, 1, 1, 1, 2, 2, 1, 0]
START = (3,0)
GOAL = (3,7)

ACTIONS = [(-1, 0),(1, 0),(0, -1),(0, 1)]

class WindyGridworld:
    def reset(self):
        self.state = START
        return self.state

    def step(self, action):
        r, c = self.state

        #calculate the position following action and wind 
        dr, dc = ACTIONS[action]
        new_r = dr + r - WIND[c]
        new_c = dc + c 
        
        new_r = max(0, min(ROWS-1, new_r))
        new_c = max(0, min(COLS-1, new_c))

        self.state = (new_r,new_c)
        reward = -1

        done = False
        done = self.state == GOAL

        return self.state, reward, done

