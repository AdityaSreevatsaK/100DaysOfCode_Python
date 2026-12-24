from turtle import Turtle

STARTING_LIVES = 3
SCORE_POSITION = (-370, 255)
LIVES_POSITION = (370, 255)
SCORE_FONT = ("Courier", 20, "bold")
MESSAGE_FONT = ("Courier", 30, "bold")
HINT_FONT = ("Courier", 15, "normal")


class Scoreboard(Turtle):
    def __init__(self):
        super().__init__(visible=False)
        self.color("white")
        self.penup()
        self.score = 0
        self.lives = STARTING_LIVES
        self.update_scoreboard()

    def update_scoreboard(self):
        """
        Method to update the score and lives on screen.
        """
        self.clear()
        self.goto(SCORE_POSITION)
        self.write(f"Score: {self.score}", align="left", font=SCORE_FONT)
        self.goto(LIVES_POSITION)
        self.write(f"Lives: {self.lives}", align="right", font=SCORE_FONT)

    def add_points(self, points):
        """
        Method to add the points of a beetle to the score.
        """
        self.score += points
        self.update_scoreboard()

    def lose_life(self):
        """
        Method to take away a life.
        """
        self.lives -= 1
        self.update_scoreboard()

    def show_message(self, message, hint):
        """
        Method to show a message with a smaller hint below it.
        """
        self.goto(0, -60)
        self.write(message, align="center", font=MESSAGE_FONT)
        self.goto(0, -100)
        self.write(hint, align="center", font=HINT_FONT)
