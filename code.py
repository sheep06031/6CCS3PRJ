import displayio
import time
import board

from ball import Ball
from paddle import Paddle

RADIUS = 10

ball = Ball(120, 120, RADIUS, color=0xFFF000)

paddle = Paddle(
    100, 220, 40, 10, 0xFFFFFF
)

group = displayio.Group()

group.append(ball.getShape())
group.append(paddle.getShape())

board.DISPLAY.root_group = group

while True:
    paddle.move()
    ball.draw(paddle.getShape())

    time.sleep(1/60)