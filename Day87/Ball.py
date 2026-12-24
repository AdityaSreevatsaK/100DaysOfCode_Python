import math
from turtle import Turtle


class Ball(Turtle):
    def __init__(self):
        super().__init__()
        self.shape("circle")
        self.color("ghostwhite")
        self.shapesize(0.8)
        self.penup()
        self.x_move = 0
        self.y_move = 0
        self.move_speed = 6
        self.is_launched = False

    def launch(self):
        """Method to launch the ball from the paddle."""
        if not self.is_launched:
            self.is_launched = True
            self.set_direction(60)

    def set_direction(self, angle):
        """Method to point the ball at an angle, where 0 is right and 90 is straight up."""
        self.x_move = math.cos(math.radians(angle))
        self.y_move = math.sin(math.radians(angle))

    def move(self):
        """Method to move the ball by a third of its speed, as it moves three times in each frame."""
        new_x = self.xcor() + self.x_move * self.move_speed / 3
        new_y = self.ycor() + self.y_move * self.move_speed / 3
        self.goto(new_x, new_y)

    def bounce_x(self):
        """Method to bounce along the x-axis."""
        self.x_move *= -1

    def bounce_y(self):
        """Method to bounce along the y-axis."""
        self.y_move *= -1

    def rest_on_paddle(self, paddle):
        """Method to keep the ball on top of the paddle until it is launched."""
        self.is_launched = False
        self.goto(paddle.xcor(), paddle.ycor() + 16)
