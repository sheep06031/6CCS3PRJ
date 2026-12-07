from adafruit_display_shapes.rect import Rect
from adafruit_clue import clue


class Paddle:

    def __init__(self, x, y, width, height, color):
        self.paddle = Rect(
            x=10,
            y=y,
            width=10,
            height=40,
            fill=0xFFFFFF
        )

    def getShape(self):
        return self.paddle
        pass

    def move(self):
        if clue.button_a:
            if self.paddle.y < 240 - self.paddle.width:
                self.paddle.y -= 3
        if clue.button_b:
            if self.paddle.y > 0:
                self.paddle.y -= -3
        pass