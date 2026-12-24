import random
from turtle import Screen, Turtle

# Each letter is one beetle of the swarm, and the letter sets its colour and points.
SWARM_LAYOUT = ["  G    G  ",
                " RRR  RRR ",
                "PPPPPPPPPP",
                " RRR  RRR ",
                "  P    P  "]
BEETLE_TYPES = {"G": ("gold", 25), "R": ("tomato", 15), "P": ("orchid", 5)}


class Beetles:
    def __init__(self):
        self.beetle_list = []
        self.direction = 1
        self.speed = 1
        Screen().register_shape("beetle", (
            (-4, 12), (4, 12), (7, 7), (14, 9), (11, 2), (16, -1), (10, -5), (12, -11), (4, -9), (0, -12),
            (-4, -9), (-12, -11), (-10, -5), (-16, -1), (-11, 2), (-14, 9), (-7, 7)))
        self.create_beetles()

    def create_beetles(self):
        """Method to create the swarm from its layout."""
        row_y = 205
        for row in SWARM_LAYOUT:
            for column in range(len(row)):
                if row[column] != " ":
                    colour, points = BEETLE_TYPES[row[column]]
                    beetle = Turtle("beetle")
                    beetle.color(colour)
                    beetle.penup()
                    beetle.setheading(90)
                    beetle.goto(-234 + column * 52, row_y)
                    beetle.column = column
                    beetle.points = points
                    self.beetle_list.append(beetle)
            row_y -= 38

    def move(self):
        """Method to move the swarm sideways, or down and back the other way when it reaches the edge."""
        is_at_edge = False
        for beetle in self.beetle_list:
            if beetle.xcor() * self.direction >= 369:
                is_at_edge = True
        if is_at_edge:
            self.direction *= -1
            self.speed += 0.1

        for beetle in self.beetle_list:
            if is_at_edge:
                beetle.sety(beetle.ycor() - 16)
            else:
                beetle.setx(beetle.xcor() + self.direction * self.speed)

    def fire(self, shots):
        """Method to randomly fire a shot from the lowest beetle of a column."""
        if len(shots.shot_list) < 3 and random.random() < 0.03:
            lowest_beetles = {}
            for beetle in self.beetle_list:  # The lower rows come later, so they replace the upper ones.
                lowest_beetles[beetle.column] = beetle
            shooter = random.choice(list(lowest_beetles.values()))
            shots.add_shot(shooter.xcor(), shooter.ycor() - 24)

    def remove_beetle(self, beetle):
        """Method to remove a beetle that was hit and speed up the rest of the swarm."""
        beetle.hideturtle()
        self.beetle_list.remove(beetle)
        self.speed += 0.1
