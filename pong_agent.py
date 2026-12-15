"""Tabular Q-learning agent for Pong (PC and CLUE).

    Q(s, a) += alpha * (target - Q(s, a))
    target = r                              if done
             r + gamma * max_a' Q(s', a')   otherwise

PC:  python3 pong_agent.py 20000
"""
import array
import random
import time

from pong_env import PongEnv, N_STATES, N_ACTIONS, NB

ALPHA = 0.1        # 0.5 was unstable
GAMMA = 0.99
MAX_HITS = 15      # episode ends after this many hits
EPISODES = 20000
LOG_EVERY = 100

# epsilon: linear decay from EPS_START to EPS_END over DECAY_FRACTION of the episodes
EPS_START = 1.0
EPS_END = 0.05
DECAY_FRACTION = 0.75

# greedy evaluation
EVAL_EVERY = 1000  # 0 = off
EVAL_GAMES = 50


def epsilon_at(episode, decay_episodes):
    if decay_episodes <= 0:
        return EPS_END
    frac = min(episode / decay_episodes, 1.0)
    return EPS_START + frac * (EPS_END - EPS_START)


# Q-table is split into chunks of 256 states (3 KB each).
# One big array did not fit for NB = 8 because growing it copies the data.
STATES_PER_CHUNK = 256
SHIFT = 8                       # s >> SHIFT = chunk index
MASK = STATES_PER_CHUNK - 1     # s & MASK  = state inside the chunk


class QTable:

    def __init__(self, n_states, n_actions):
        self.n_actions = n_actions
        chunk_len = STATES_PER_CHUNK * n_actions
        zero = array.array("f", [0.0] * chunk_len)
        n_chunks = (n_states + STATES_PER_CHUNK - 1) // STATES_PER_CHUNK
        self.chunks = []
        for _ in range(n_chunks):
            self.chunks.append(array.array("f", zero))

    def get(self, s, a):
        return self.chunks[s >> SHIFT][(s & MASK) * self.n_actions + a]

    def set(self, s, a, value):
        self.chunks[s >> SHIFT][(s & MASK) * self.n_actions + a] = value

    def max_value(self, s):
        c = self.chunks[s >> SHIFT]
        base = (s & MASK) * self.n_actions
        best = c[base]
        for a in range(1, self.n_actions):
            if c[base + a] > best:
                best = c[base + a]
        return best

    def best_action(self, s):
        # ties broken at random (otherwise unvisited states always pick 0 = left)
        c = self.chunks[s >> SHIFT]
        base = (s & MASK) * self.n_actions
        best_action = 0
        best_value = c[base]
        ties = 1
        for a in range(1, self.n_actions):
            q = c[base + a]
            if q > best_value:
                best_action, best_value, ties = a, q, 1
            elif q == best_value:
                ties += 1
                if random.randrange(ties) == 0:
                    best_action = a
        return best_action

    def size_bytes(self):
        # 4 bytes per float (CircuitPython arrays have no itemsize)
        return len(self.chunks) * STATES_PER_CHUNK * self.n_actions * 4


class QLearningAgent:

    def __init__(self, table, alpha=ALPHA, gamma=GAMMA, epsilon=EPS_START):
        self.table = table
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon      # set by train() every episode

    def act(self, s, explore=True):
        if explore and random.random() < self.epsilon:
            return random.randrange(self.table.n_actions)
        return self.table.best_action(s)

    def learn(self, s, a, r, s_next, done):
        if done:
            target = r
        else:
            target = r + self.gamma * self.table.max_value(s_next)
        q = self.table.get(s, a)
        self.table.set(s, a, q + self.alpha * (target - q))


def run_episode(env, agent, learn=True):
    """Returns (hits, steps). learn=False: greedy, no updates."""
    s = env.reset()
    hits = 0
    steps = 0
    done = False
    while not done and hits < MAX_HITS:
        a = agent.act(s, explore=learn)
        s_next, r, done = env.step(a)
        if learn:
            agent.learn(s, a, r, s_next, done)
        if r == 1:
            hits += 1
        s = s_next
        steps += 1
    return hits, steps


def evaluate(env, agent, games=EVAL_GAMES):
    total = 0
    for _ in range(games):
        hits, _ = run_episode(env, agent, learn=False)
        total += hits
    return total / games


def train(agent, episodes=EPISODES, log_every=LOG_EVERY, free_memory=None,
          eval_every=EVAL_EVERY, eval_games=EVAL_GAMES):
    """Prints one CSV line every log_every episodes.
    Only running totals are kept, so memory does not grow.
    Time per step does not include evaluation.
    """
    env = PongEnv()
    eval_env = PongEnv()
    decay_episodes = int(episodes * DECAY_FRACTION)
    print("episode,epsilon,avg_hits,greedy_hits,steps,seconds,ms_per_step"
          + (",free_bytes" if free_memory else ""))

    block_hits = 0
    block_steps = 0
    block_start = time.monotonic()
    for episode in range(1, episodes + 1):
        agent.epsilon = epsilon_at(episode, decay_episodes)
        hits, steps = run_episode(env, agent)
        block_hits += hits
        block_steps += steps

        if episode % log_every == 0:
            seconds = time.monotonic() - block_start
            ms_per_step = 1000 * seconds / block_steps if block_steps else 0

            greedy = ""
            if eval_every and episode % eval_every == 0:
                greedy = "%.3f" % evaluate(eval_env, agent, eval_games)

            line = "%d,%.3f,%.3f,%s,%d,%.2f,%.4f" % (
                episode, agent.epsilon, block_hits / log_every, greedy,
                block_steps, seconds, ms_per_step)
            if free_memory:
                line += ",%d" % free_memory()
            print(line)
            block_hits = 0
            block_steps = 0
            block_start = time.monotonic()


if __name__ == "__main__":
    import sys
    episodes = int(sys.argv[1]) if len(sys.argv) > 1 else EPISODES
    table = QTable(N_STATES, N_ACTIONS)
    agent = QLearningAgent(table)
    print("PC TRAINING  NB =", NB, " states =", N_STATES, " actions =", N_ACTIONS,
          " table_bytes =", table.size_bytes(), " episodes =", episodes)
    start = time.monotonic()
    train(agent, episodes)
    print("total seconds: %.2f" % (time.monotonic() - start))