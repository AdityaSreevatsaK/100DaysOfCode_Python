from turtle import Turtle


class Scoreboard(Turtle):
    def __init__(self):
        super().__init__()
        self.color("white")
        self.penup()
        self.hideturtle()
        self.score = 0
        self.lives = 3
        self.update_scoreboard()

    def update_scoreboard(self):
        """Method to update the score and lives on screen."""
        self.clear()
        self.goto(-370, 255)
        self.write(f"Score: {self.score}", align="left", font=("Courier", 20, "bold"))
        self.goto(370, 255)
        self.write(f"Lives: {self.lives}", align="right", font=("Courier", 20, "bold"))

    def add_points(self, points):
        """Method to add the points of a beetle to the score."""
        self.score += points
        self.update_scoreboard()

    def lose_life(self):
        """Method to take away a life."""
        self.lives -= 1
        self.update_scoreboard()

    def show_message(self, message):
        """Method to show the result of the game."""
        self.goto(0, -60)
        self.write(message, align="center", font=("Courier", 30, "bold"))
        self.goto(0, -100)
        self.write("Click anywhere to exit.", align="center", font=("Courier", 15, "normal"))
