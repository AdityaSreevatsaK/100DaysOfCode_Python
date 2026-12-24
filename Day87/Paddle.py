from turtle import Turtle


class Paddle(Turtle):
    def __init__(self):
        super().__init__()
        self.screen.register_shape("raft", ((-55, 8), (55, 8), (43, -8), (-43, -8)))
        self.shape("raft")
        self.color("peru")
        self.penup()
        self.setheading(90)
        self.goto(0, -250)
        self.is_moving_left = False
        self.is_moving_right = False

    def start_left(self):
        """Method to start moving the paddle left."""
        self.is_moving_left = True

    def stop_left(self):
        """Method to stop moving the paddle left."""
        self.is_moving_left = False

    def start_right(self):
        """Method to start moving the paddle right."""
        self.is_moving_right = True

    def stop_right(self):
        """Method to stop moving the paddle right."""
        self.is_moving_right = False

    def move(self):
        """Method to move the paddle while a key is held, without crossing the walls."""
        if self.is_moving_left:
            self.setx(max(self.xcor() - 10, -327))
        if self.is_moving_right:
            self.setx(min(self.xcor() + 10, 327))
