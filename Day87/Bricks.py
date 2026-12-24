import math
from turtle import Turtle

BRICK_WIDTH = 72
BRICK_HEIGHT = 16
BRICK_SHAPE = "shell"
BRICK_POINTS = ((-36, 0), (-28, 8), (28, 8), (36, 0), (28, -8), (-28, -8))
COLUMN_GAP = 76
ROW_GAP = 24
BRICKS_PER_ROW = 10
TOP_ROW_Y = 195
WAVE_HEIGHT = 16  # Each row of shells rises and falls like a wave.
# Colour and points of each row, from the top row to the bottom row.
BRICK_ROWS = [("lavender", 12), ("plum", 10), ("lightcoral", 8), ("sandybrown", 6), ("khaki", 4),
              ("mediumaquamarine", 2)]


class Bricks:
    def __init__(self):
        self.brick_list = []
        self.create_bricks()

    def create_bricks(self):
        """
        Method to create the wavy rows of coloured shells.
        """
        first_x = -COLUMN_GAP * (BRICKS_PER_ROW - 1) / 2
        for row, (colour, points) in enumerate(BRICK_ROWS):
            for column in range(BRICKS_PER_ROW):
                brick = Turtle(visible=False)
                brick.screen.register_shape(BRICK_SHAPE, BRICK_POINTS)
                brick.shape(BRICK_SHAPE)
                brick.color(colour)
                brick.penup()
                brick.setheading(90)
                wave = WAVE_HEIGHT * math.sin(column * 2 * math.pi / BRICKS_PER_ROW)
                brick.goto(first_x + column * COLUMN_GAP, TOP_ROW_Y - row * ROW_GAP + wave)
                brick.showturtle()
                brick.points = points
                self.brick_list.append(brick)

    def remove_brick(self, brick):
        """
        Method to remove a shell that was hit.
        """
        brick.hideturtle()
        self.brick_list.remove(brick)
