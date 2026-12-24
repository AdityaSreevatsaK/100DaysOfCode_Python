import math
from turtle import Screen, Turtle

# Colour and points of each row of shells, from top to bottom.
BRICK_ROWS = [("lavender", 12), ("plum", 10), ("lightcoral", 8), ("sandybrown", 6), ("khaki", 4),
              ("mediumaquamarine", 2)]


class Bricks:
    def __init__(self):
        self.brick_list = []
        Screen().register_shape("shell", ((-36, 0), (-28, 8), (28, 8), (36, 0), (28, -8), (-28, -8)))
        self.create_bricks()

    def create_bricks(self):
        """Method to create the rows of shells, which rise and fall like a wave."""
        row_y = 195
        for colour, points in BRICK_ROWS:
            for column in range(10):
                brick = Turtle("shell")
                brick.color(colour)
                brick.penup()
                brick.setheading(90)
                wave_height = 16 * math.sin(math.radians(column * 36))
                brick.goto(-342 + column * 76, row_y + wave_height)
                brick.points = points
                self.brick_list.append(brick)
            row_y -= 24

    def remove_brick(self, brick):
        """Method to remove a shell that was hit."""
        brick.hideturtle()
        self.brick_list.remove(brick)
