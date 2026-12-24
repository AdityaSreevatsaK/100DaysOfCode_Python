from turtle import Turtle

CLUMP_SIZE = 12
DEFAULT_SHAPE_SIZE = 20
HEDGE_X_COORDINATES = (-240, 0, 240)
HEDGE_TOP_Y = -160
# Each letter L is one clump of leaves in a hedge.
HEDGE_LAYOUT = ["  L  L  ",
                " LLLLLL ",
                "LLLLLLLL"]


class Hedges:
    def __init__(self):
        self.clump_list = []
        for x_coordinate in HEDGE_X_COORDINATES:
            self.create_hedge(x_coordinate)

    def create_hedge(self, x_coordinate):
        """
        Method to create a hedge out of small clumps of leaves, centred on an x-coordinate.
        """
        for row, line in enumerate(HEDGE_LAYOUT):
            first_x = x_coordinate - CLUMP_SIZE * (len(line) - 1) / 2
            for column, letter in enumerate(line):
                if letter != "L":
                    continue
                clump = Turtle("circle")
                clump.color("seagreen")
                clump.shapesize(CLUMP_SIZE / DEFAULT_SHAPE_SIZE)
                clump.penup()
                clump.goto(first_x + column * CLUMP_SIZE, HEDGE_TOP_Y - row * CLUMP_SIZE)
                clump.width = CLUMP_SIZE
                clump.height = CLUMP_SIZE
                self.clump_list.append(clump)

    def remove_clump(self, clump):
        """
        Method to wear away a clump that was hit.
        """
        clump.hideturtle()
        self.clump_list.remove(clump)
