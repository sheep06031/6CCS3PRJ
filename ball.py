
from adafruit_display_shapes.circle import Circle

class Ball:

    VELOCITY = 1.5

    def __init__(self, x, y, radius, color):
        self.radius = radius
        self.circle = Circle(
            x0=x, y0=y, r=radius,
            fill=color, outline=color
        )

        self.posx = x
        self.posy = y

        self.vx = 1
        self.vy = 1

    def getShape(self):
        return self.circle

    def draw(self, paddle):
        self.posx += self.vx * Ball.VELOCITY
        self.posy += self.vy * Ball.VELOCITY

        if (self.posx + self.radius >= paddle.x and
            self.posx - self.radius <= paddle.x + paddle.width and
            self.posy + self.radius >= paddle.y and
            self.posy - self.radius <= paddle.y + paddle.height):

            if self.vx > 0:
                self.posx = paddle.x - self.radius
            else:
                self.posx = paddle.x + paddle.width + self.radius

            self.vx *= -1

        if self.posx <= self.radius:
            self.posx = self.radius
            self.vx *= -1

        if self.posx >= 240 - self.radius:
            self.posx = 240 - self.radius
            self.vx *= -1

        if self.posy <= self.radius:
            self.posy = self.radius
            self.vy *= -1

        if self.posy >= 240 - self.radius:
            self.posy = 240 - self.radius
            self.vy *= -1

        self.circle.x0 = int(self.posx)
        self.circle.y0 = int(self.posy)


class Listener:

    def __init__(self):
        self.status = 'WAIT'

    def pressed(self, button):
        if button:
            self.status = 'PRESSED'
            return False

        if not button and self.status == 'PRESSED':
            self.status = 'WAIT'
            return True

        return False
