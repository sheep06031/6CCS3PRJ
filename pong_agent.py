import random
import time
from pong_env import PongEnv, get_state, ACTIONS, NB

def qtable():
    Q ={}
    for bx in range(NB):
        for by in range(NB):
            for vx in [-1, 1]:
                for vy in [-1, 1]:
                    for py in range(NB):
                        Q[(bx, by, vx, vy, py)] = [0.0, 0.0, 0.0]
    return Q

def best_action(Q, s):
    return Q[s].index(max(Q[s]))

def choose_action(Q, s, epsilon):
    if random.random() < epsilon:
        return random.randrange(3)
    else:
        return best_action(Q, s)

def update(Q, s, a, r, s_next, done, alpha, gamma):
    if done:
        target = r
    else:
        target = r + gamma * max(Q[s_next])
    Q[s][a] = Q[s][a] + alpha * (target - Q[s][a])

def train(episodes, alpha, gamma, epsilon):
    env = PongEnv()
    Q = qtable()
    hits_log= []

    start = time.monotonic()
    for episode in range(episodes):
        obs = env.reset()
        s = get_state(obs)
        hits = 0
        done = False
        
        while not done and hits < 20: 
            a = choose_action(Q, s, epsilon)
            obs_next, r, done = env.step(a)
            s_next = get_state(obs_next)
            if r == 1:
                hits += 1
            update(Q, s, a, r, s_next, done, alpha, gamma)
            s = s_next
        hits_log.append(hits)
    elapsed = time.monotonic() - start
    
    return Q, hits_log, elapsed

if __name__ == "__main__":
    Q, hits_log, elapsed = train(3000, 0.5, 0.99, 0.1)
    print("time:", elapsed)
    print("first 100 avg:", sum(hits_log[:100]) / 100)
    print("last 100 avg:", sum(hits_log[-100:]) / 100)