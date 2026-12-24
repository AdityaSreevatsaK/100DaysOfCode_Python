from turtle import Turtle


class Sprinkler(Turtle):
    def __init__(self):
        super().__init__()
        self.screen.register_shape("sprinkler", ((-20, -10), (-12, -2), (-5, -2), (-10, 10),
                                                 (10, 10), (5, -2), (12, -2), (20, -10)))
        self.shape("sprinkler")
        self.color("lightskyblue")
        self.penup()
        self.setheading(90)
        self.goto(0, -250)
        self.is_moving_left = False
        self.is_moving_right = False
        self.is_firing = False
        self.frames_to_wait = 0

    def start_left(self):
        """Method to start moving the sprinkler left."""
        self.is_moving_left = True

    def stop_left(self):
        """Method to stop moving the sprinkler left."""
        self.is_moving_left = False

    def start_right(self):
        """Method to start moving the sprinkler right."""
        self.is_moving_right = True

    def stop_right(self):
        """Method to stop moving the sprinkler right."""
        self.is_moving_right = False

    def start_firing(self):
        """Method to start firing."""
        self.is_firing = True

    def stop_firing(self):
        """Method to stop firing."""
        self.is_firing = False

    def move(self):
        """Method to move the sprinkler while a key is held, without leaving the screen."""
        if self.is_moving_left:
            self.setx(max(self.xcor() - 7, -365))
        if self.is_moving_right:
            self.setx(min(self.xcor() + 7, 365))

    def fire(self, shots):
        """Method to fire a shot while space is held, with a short wait between two shots."""
        if self.frames_to_wait > 0:
            self.frames_to_wait -= 1
        elif self.is_firing:
            shots.add_shot(self.xcor(), self.ycor() + 20)
            self.frames_to_wait = 20
