from adafruit_display_shapes.rect import Rect
from adafruit_clue import clue

SCREEN = 240
STEP = 3

class Paddle:
    def __init__(self, x, y, width, height, color):
        self.paddle = Rect(
            x=x,
            y=y,
            width=width,
            height=height,
            fill=color
        )

    def getShape(self):
        return self.paddle

    def move(self):
        # A button -> move left, B button -> move right
        if clue.button_a and self.paddle.x > 0:
            self.paddle.x = max(0, self.paddle.x - STEP)
        if clue.button_b and self.paddle.x < SCREEN - self.paddle.width:
            self.paddle.x = min(SCREEN - self.paddle.width, self.paddle.x + STEP)