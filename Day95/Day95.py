import time
from tkinter import TclError
from turtle import Screen, Terminator, Turtle

from Beetles import Beetles
from Scoreboard import Scoreboard
from Shots import Shots
from Sprinkler import Sprinkler

print("Day 95 - 100 Days of Code.")
print("Welcome to Night Garden Guard.")
print("Beetles are after your garden! The arrow keys move the sprinkler, and holding space sprays water.")

# Each letter L is one clump of leaves in a hedge.
HEDGE_LAYOUT = ["  L  L  ",
                " LLLLLL ",
                "LLLLLLLL"]

screen = Screen()
screen.setup(width=800, height=600)
screen.title("Night Garden Guard")
screen.bgcolor("darkslategrey")
screen.tracer(0)
clump_list = []
game_over = False


def create_hedge(left_x):
    """Method to create a hedge out of small clumps of leaves."""
    row_y = -160
    for row in HEDGE_LAYOUT:
        for column in range(len(row)):
            if row[column] == "L":
                clump = Turtle("circle")
                clump.color("seagreen")
                clump.shapesize(0.6)
                clump.penup()
                clump.goto(left_x + column * 12, row_y)
                clump_list.append(clump)
        row_y -= 12


def get_touched(item, targets, x_reach, y_reach):
    """Method to get the first target touched by an item, or None if there is none."""
    for target in targets:
        if abs(item.xcor() - target.xcor()) < x_reach and abs(item.ycor() - target.ycor()) < y_reach:
            return target
    return None


create_hedge(-282)
create_hedge(-42)
create_hedge(198)
sprinkler = Sprinkler()
sprinkler_shots = Shots("aqua", 11)
beetles = Beetles()
beetle_shots = Shots("yellowgreen", -6)
scoreboard = Scoreboard()

screen.listen()
screen.onkeypress(sprinkler.start_left, key="Left")
screen.onkeyrelease(sprinkler.stop_left, key="Left")
screen.onkeypress(sprinkler.start_right, key="Right")
screen.onkeyrelease(sprinkler.stop_right, key="Right")
screen.onkeypress(sprinkler.start_firing, key="space")
screen.onkeyrelease(sprinkler.stop_firing, key="space")

try:
    while not game_over:
        sprinkler.move()
        sprinkler.fire(sprinkler_shots)
        beetles.move()
        beetles.fire(beetle_shots)
        sprinkler_shots.move()
        beetle_shots.move()

        # Shots and beetles wear away the hedges.
        for clump in clump_list.copy():
            sprinkler_shot = get_touched(clump, sprinkler_shots.shot_list, 8, 13)
            beetle_shot = get_touched(clump, beetle_shots.shot_list, 8, 13)
            if sprinkler_shot:
                sprinkler_shots.remove_shot(sprinkler_shot)
            if beetle_shot:
                beetle_shots.remove_shot(beetle_shot)
            if sprinkler_shot or beetle_shot or get_touched(clump, beetles.beetle_list, 22, 18):
                clump.hideturtle()
                clump_list.remove(clump)

        # Detect beetles hit by the sprinkler.
        for shot in sprinkler_shots.shot_list.copy():
            beetle = get_touched(shot, beetles.beetle_list, 18, 19)
            if beetle:
                beetles.remove_beetle(beetle)
                sprinkler_shots.remove_shot(shot)
                scoreboard.add_points(beetle.points)

        # Detect the sprinkler being hit.
        if get_touched(sprinkler, beetle_shots.shot_list, 22, 17):
            scoreboard.lose_life()
            for shot in beetle_shots.shot_list.copy():
                beetle_shots.remove_shot(shot)
            sprinkler.goto(0, -250)

        # The game is lost when the lives run out or the beetles reach the sprinkler.
        if scoreboard.lives == 0:
            game_over = True
        for beetle in beetles.beetle_list:
            if beetle.ycor() <= -228:
                game_over = True

        if game_over:
            scoreboard.show_message("GAME OVER!")
        elif len(beetles.beetle_list) == 0:
            game_over = True
            scoreboard.show_message("YOU WIN!")

        screen.update()
        time.sleep(0.02)

    screen.exitonclick()
except (Terminator, TclError):
    print("The game window was closed. Goodbye!")
