import random
from turtle import Turtle

BEETLE_WIDTH = 32
BEETLE_HEIGHT = 24
BEETLE_SHAPE = "beetle"
BEETLE_POINTS = ((-4, 12), (4, 12), (7, 7), (14, 9), (11, 2), (16, -1), (10, -5), (12, -11), (4, -9), (0, -12),
                 (-4, -9), (-12, -11), (-10, -5), (-16, -1), (-11, 2), (-14, 9), (-7, 7))
# Each letter is one beetle of the swarm, and the letter sets its colour and points.
SWARM_LAYOUT = ["  G    G  ",
                " RRR  RRR ",
                "PPPPPPPPPP",
                " RRR  RRR ",
                "  P    P  "]
BEETLE_TYPES = {"G": ("gold", 25), "R": ("tomato", 15), "P": ("orchid", 5)}
COLUMN_GAP = 52
ROW_GAP = 38
TOP_ROW_Y = 205
DROP_DISTANCE = 16
START_SPEED = 1
SPEED_PER_DROP = 0.1
SPEED_PER_BEETLE_LOST = 0.1
SHOT_CHANCE = 0.03  # Chance of a beetle firing in each frame.
MAXIMUM_BEETLE_SHOTS = 3


class Beetles:
    def __init__(self, wall_x):
        self.beetle_list = []
        self.maximum_x = wall_x - BEETLE_WIDTH / 2
        self.direction = 1
        self.speed = START_SPEED
        self.create_beetles()

    def create_beetles(self):
        """
        Method to create the swarm from its layout.
        """
        for row, line in enumerate(SWARM_LAYOUT):
            first_x = -COLUMN_GAP * (len(line) - 1) / 2
            for column, letter in enumerate(line):
                if letter not in BEETLE_TYPES:
                    continue
                colour, points = BEETLE_TYPES[letter]
                beetle = Turtle(visible=False)
                beetle.screen.register_shape(BEETLE_SHAPE, BEETLE_POINTS)
                beetle.shape(BEETLE_SHAPE)
                beetle.color(colour)
                beetle.penup()
                beetle.setheading(90)
                beetle.goto(first_x + column * COLUMN_GAP, TOP_ROW_Y - row * ROW_GAP)
                beetle.showturtle()
                beetle.width = BEETLE_WIDTH
                beetle.height = BEETLE_HEIGHT
                beetle.column = column
                beetle.points = points
                self.beetle_list.append(beetle)

    def move(self):
        """
        Method to move the swarm sideways, or down and back the other way when it reaches the edge.
        """
        is_at_edge = any(beetle.xcor() * self.direction >= self.maximum_x for beetle in self.beetle_list)
        if is_at_edge:
            self.direction *= -1
            self.speed += SPEED_PER_DROP
        for beetle in self.beetle_list:
            if is_at_edge:
                beetle.sety(beetle.ycor() - DROP_DISTANCE)
            else:
                beetle.setx(beetle.xcor() + self.direction * self.speed)

    def fire(self, shots):
        """
        Method to randomly fire a shot from the lowest beetle of a column.
        """
        if not self.beetle_list or len(shots.shot_list) >= MAXIMUM_BEETLE_SHOTS or random.random() > SHOT_CHANCE:
            return
        # The list runs from the top row to the bottom row, so the lowest beetle of each column is kept.
        lowest_beetles = {beetle.column: beetle for beetle in self.beetle_list}
        shooter = random.choice(list(lowest_beetles.values()))
        shots.add_shot(shooter.xcor(), shooter.ycor() - BEETLE_HEIGHT)

    def remove_beetle(self, beetle):
        """
        Method to remove a beetle that was hit and speed up the rest of the swarm.
        """
        beetle.hideturtle()
        self.beetle_list.remove(beetle)
        self.speed += SPEED_PER_BEETLE_LOST

    def get_lowest_y(self):
        """
        Method to get the y-coordinate of the bottom of the lowest beetle.
        """
        return min(beetle.ycor() for beetle in self.beetle_list) - BEETLE_HEIGHT / 2
