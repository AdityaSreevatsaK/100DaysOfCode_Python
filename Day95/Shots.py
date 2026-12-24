from turtle import Turtle


class Shots:
    def __init__(self, colour, speed):
        self.colour = colour
        self.speed = speed  # Positive speeds move up and negative speeds move down.
        self.shot_list = []

    def add_shot(self, x_coordinate, y_coordinate):
        """Method to add a shot at the given position."""
        shot = Turtle("square")
        shot.color(self.colour)
        shot.shapesize(stretch_wid=0.7, stretch_len=0.2)
        shot.penup()
        shot.goto(x_coordinate, y_coordinate)
        self.shot_list.append(shot)

    def move(self):
        """Method to move the shots and remove those that leave the screen."""
        for shot in self.shot_list.copy():
            shot.sety(shot.ycor() + self.speed)
            if abs(shot.ycor()) > 290:
                self.remove_shot(shot)

    def remove_shot(self, shot):
        """Method to remove a shot that hit something or left the screen."""
        shot.hideturtle()
        self.shot_list.remove(shot)
