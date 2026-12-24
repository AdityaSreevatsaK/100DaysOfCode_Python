from turtle import Turtle

PADDLE_WIDTH = 110
PADDLE_HEIGHT = 16
PADDLE_SPEED = 10
PADDLE_SHAPE = "raft"
PADDLE_POINTS = ((-55, 8), (55, 8), (43, -8), (-43, -8))
STARTING_POSITION = (0, -250)


class Paddle(Turtle):
    def __init__(self, wall_x):
        super().__init__(visible=False)
        self.screen.register_shape(PADDLE_SHAPE, PADDLE_POINTS)
        self.shape(PADDLE_SHAPE)
        self.color("peru")
        self.penup()
        self.setheading(90)
        self.goto(STARTING_POSITION)
        self.showturtle()
        self.maximum_x = wall_x - PADDLE_WIDTH / 2
        self.is_moving_left = False
        self.is_moving_right = False

    def start_left(self):
        """
        Method to start moving the paddle left.
        """
        self.is_moving_left = True

    def stop_left(self):
        """
        Method to stop moving the paddle left.
        """
        self.is_moving_left = False

    def start_right(self):
        """
        Method to start moving the paddle right.
        """
        self.is_moving_right = True

    def stop_right(self):
        """
        Method to stop moving the paddle right.
        """
        self.is_moving_right = False

    def move(self):
        """
        Method to move the paddle by one frame without leaving the walls.
        """
        new_x = self.xcor() + PADDLE_SPEED * (self.is_moving_right - self.is_moving_left)
        self.setx(max(-self.maximum_x, min(self.maximum_x, new_x)))

    def get_top(self):
        """
        Method to get the y-coordinate of the top of the paddle.
        """
        return self.ycor() + PADDLE_HEIGHT / 2
