from turtle import Turtle

SHOT_WIDTH = 4
SHOT_HEIGHT = 14
DEFAULT_SHAPE_SIZE = 20
SCREEN_EDGE_Y = 290


class Shots:
    def __init__(self, colour, speed):
        self.colour = colour
        self.speed = speed  # Positive speeds move up and negative speeds move down.
        self.shot_list = []
        self.used_shots = []

    def add_shot(self, x_coordinate, y_coordinate):
        """
        Method to add a shot, reusing an old one if possible so that the game does not slow down.
        """
        shot = self.used_shots.pop() if self.used_shots else self.create_shot()
        shot.goto(x_coordinate, y_coordinate)
        shot.showturtle()
        self.shot_list.append(shot)

    def create_shot(self):
        """
        Method to create a hidden shot.
        """
        shot = Turtle(shape="square", visible=False)
        shot.color(self.colour)
        shot.shapesize(stretch_wid=SHOT_HEIGHT / DEFAULT_SHAPE_SIZE, stretch_len=SHOT_WIDTH / DEFAULT_SHAPE_SIZE)
        shot.penup()
        shot.width = SHOT_WIDTH
        shot.height = SHOT_HEIGHT
        return shot

    def move(self):
        """
        Method to move every shot by one frame and remove those that leave the screen.
        """
        for shot in self.shot_list.copy():
            shot.sety(shot.ycor() + self.speed)
            if abs(shot.ycor()) > SCREEN_EDGE_Y:
                self.remove_shot(shot)

    def remove_shot(self, shot):
        """
        Method to remove a shot that hit something or left the screen.
        """
        shot.hideturtle()
        self.shot_list.remove(shot)
        self.used_shots.append(shot)

    def clear_shots(self):
        """
        Method to remove every shot.
        """
        for shot in self.shot_list.copy():
            self.remove_shot(shot)
