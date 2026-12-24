import math
from turtle import Turtle

BALL_RADIUS = 8
DEFAULT_SHAPE_SIZE = 20
START_SPEED = 6
SPEED_INCREASE = 0.5
MAXIMUM_SPEED = 11
LAUNCH_ANGLE = 60


class Ball(Turtle):
    def __init__(self):
        super().__init__()
        self.shape("circle")
        self.color("ghostwhite")
        self.shapesize(2 * BALL_RADIUS / DEFAULT_SHAPE_SIZE)
        self.penup()
        self.x_move = 0
        self.y_move = 0
        self.move_speed = START_SPEED
        self.is_launched = False

    def launch(self):
        """
        Method to launch the ball from the paddle.
        """
        if not self.is_launched:
            self.is_launched = True
            self.set_direction(LAUNCH_ANGLE)

    def set_direction(self, angle):
        """
        Method to point the ball at an angle, where 0 is right and 90 is straight up.
        """
        self.x_move = math.cos(math.radians(angle))
        self.y_move = math.sin(math.radians(angle))

    def move(self, distance):
        """
        Method to move the ball by a distance in its current direction.
        """
        self.goto(self.xcor() + self.x_move * distance, self.ycor() + self.y_move * distance)

    def bounce_x(self, direction):
        """
        Method to send the ball right (1) or left (-1).
        """
        self.x_move = direction * abs(self.x_move)

    def bounce_y(self, direction):
        """
        Method to send the ball up (1) or down (-1).
        """
        self.y_move = direction * abs(self.y_move)

    def increase_speed(self):
        """
        Method to increase the speed of the ball, up to a maximum.
        """
        self.move_speed = min(self.move_speed + SPEED_INCREASE, MAXIMUM_SPEED)

    def rest_on_paddle(self, paddle):
        """
        Method to keep the ball on top of the paddle until it is launched.
        """
        self.is_launched = False
        self.goto(paddle.xcor(), paddle.get_top() + BALL_RADIUS)
