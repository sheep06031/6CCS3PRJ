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

def update(Q, s, a, r, s_next, done, alpha, gamma):
    if done:
        target = r 
    else:
        target = r + gamma * max(Q[s_next])
    Q[s][a] = Q[s][a] + alpha * (target - Q[s][a])
    
    
env = WindyGridworld()
Q = qtable()
alpha, gamma, epsilon = 0.5, 1.0, 0.1

for episode in range(500):
    s = env.reset()
    done = False
    steps = 0
    while not done:

        a = choose_action(Q,s,epsilon)

        s_next, r, done = env.step(a)

        update(Q, s, a, r, s_next, done,alpha, gamma)

        s = s_next
        steps += 1
    if episode % 50 == 0:
        print(episode, steps)

s = env.reset()
path = [s]
done = False

while not done and len(path) < 100:     
    a = best_action(Q, s)               
    s, r, done = env.step(a)            
    path.append(s)

print(len(path) - 1, path)

for r in range(ROWS):
    line = ""
    for c in range(COLS):
        if (r, c) == START:
            line += " S"
        elif (r, c) == GOAL:
            line += " G"
        elif (r, c) in path:
            line += " *"
        else:
            line += " ."
    print(line)
print(" " + " ".join(str(w) for w in WIND))