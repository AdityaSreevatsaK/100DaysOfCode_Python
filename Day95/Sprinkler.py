from turtle import Turtle

SPRINKLER_WIDTH = 40
SPRINKLER_HEIGHT = 20
SPRINKLER_SPEED = 7
SPRINKLER_SHAPE = "sprinkler"
SPRINKLER_POINTS = ((-20, -10), (-12, -2), (-5, -2), (-10, 10), (10, 10), (5, -2), (12, -2), (20, -10))
STARTING_POSITION = (0, -250)
COOLDOWN_FRAMES = 20  # Frames to wait between two shots.


class Sprinkler(Turtle):
    def __init__(self, wall_x):
        super().__init__(visible=False)
        self.screen.register_shape(SPRINKLER_SHAPE, SPRINKLER_POINTS)
        self.shape(SPRINKLER_SHAPE)
        self.color("lightskyblue")
        self.penup()
        self.setheading(90)
        self.goto(STARTING_POSITION)
        self.showturtle()
        self.width = SPRINKLER_WIDTH
        self.height = SPRINKLER_HEIGHT
        self.maximum_x = wall_x - SPRINKLER_WIDTH / 2
        self.is_moving_left = False
        self.is_moving_right = False
        self.is_firing = False
        self.cooldown = 0

    def start_left(self):
        """
        Method to start moving the sprinkler left.
        """
        self.is_moving_left = True

    def stop_left(self):
        """
        Method to stop moving the sprinkler left.
        """
        self.is_moving_left = False

    def start_right(self):
        """
        Method to start moving the sprinkler right.
        """
        self.is_moving_right = True

    def stop_right(self):
        """
        Method to stop moving the sprinkler right.
        """
        self.is_moving_right = False

    def start_firing(self):
        """
        Method to start firing.
        """
        self.is_firing = True

    def stop_firing(self):
        """
        Method to stop firing.
        """
        self.is_firing = False

    def move(self):
        """
        Method to move the sprinkler by one frame without leaving the screen.
        """
        new_x = self.xcor() + SPRINKLER_SPEED * (self.is_moving_right - self.is_moving_left)
        self.setx(max(-self.maximum_x, min(self.maximum_x, new_x)))

    def fire(self, shots):
        """
        Method to fire a shot if the player is firing and the cooldown is over.
        """
        if self.cooldown > 0:
            self.cooldown -= 1
        elif self.is_firing:
            shots.add_shot(self.xcor(), self.ycor() + SPRINKLER_HEIGHT)
            self.cooldown = COOLDOWN_FRAMES

    def reset_position(self):
        """
        Method to move the sprinkler back to its starting position.
        """
        self.goto(STARTING_POSITION)
