
import displayio
import time
import board

from ball import Ball
from paddle import Paddle

RADIUS = 10

# 공 생성
ball = Ball(120, 120, RADIUS, color=0xFFF000)

# 오른쪽 패들 생성
paddle = Paddle(
    220, 90, 10, 60, 0xFFFFFF
)

# 화면 구성
group = displayio.Group()

group.append(ball.getShape())
group.append(paddle.getShape())

board.DISPLAY.root_group = group

# 게임 실행
while True:
    paddle.move()
    ball.draw(paddle.getShape())

    time.sleep(1/60)
