import random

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

def qtable():
    Q = {}
    for r in range(ROWS):
        for c in range(COLS):
            Q[(r,c)] = [0, 0, 0, 0]

    return Q

def best_action(Q, s):
    return Q[s].index(max(Q[s]))


def choose_action(Q, s, epsilon):
    if random.random() < epsilon:
        return random.randrange(4)
    else:
        return best_action(Q, s)
    

Q = qtable()
print(len(Q))       
print(Q[(3, 0)])    

Q[(4, 7)] = [-3, -1, -5, -4]
print(best_action(Q, (4, 7)))   
print(best_action(Q, (3, 0)))  

count = [0, 0, 0, 0]
for i in range(1000):
    a = choose_action(Q, (4, 7), 0.1)
    count[a] += 1
print(count)