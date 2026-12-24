import time
from tkinter import TclError
from turtle import Screen, Terminator, Turtle

from Ball import Ball
from Bricks import Bricks
from Paddle import Paddle
from Scoreboard import Scoreboard

print("Day 87 - 100 Days of Code.")
print("Welcome to Pebble Harbour.")
print("Skip the pebble off your raft to collect every shell. Space launches it and the arrow keys move the raft.")

screen = Screen()
screen.setup(width=800, height=600)
screen.title("Pebble Harbour")
screen.bgcolor("midnightblue")
screen.tracer(0)
game_over = False


def draw_walls():
    """Method to draw the left, top and right walls."""
    turtle_helper = Turtle(visible=False)
    turtle_helper.pencolor("steelblue")
    turtle_helper.pensize(4)
    turtle_helper.penup()
    turtle_helper.goto(-382, -290)
    turtle_helper.pendown()
    turtle_helper.goto(-382, 240)
    turtle_helper.goto(382, 240)
    turtle_helper.goto(382, -290)


def detect_wall_collision():
    """Method to bounce the ball off the left, right and top walls."""
    if ball.xcor() > 374 and ball.x_move > 0 or ball.xcor() < -374 and ball.x_move < 0:
        ball.bounce_x()
    if ball.ycor() > 232 and ball.y_move > 0:
        ball.bounce_y()


def detect_paddle_collision():
    """Method to bounce the ball off the paddle, at an angle set by where it lands."""
    x_distance = ball.xcor() - paddle.xcor()
    y_distance = ball.ycor() - paddle.ycor()
    if ball.y_move < 0 and abs(x_distance) < 63 and 0 < y_distance < 16:
        ball.set_direction(90 - x_distance / 63 * 60)


def detect_brick_collision():
    """Method to break the nearest brick touched by the ball and bounce off the side that was hit."""
    for brick in sorted(bricks.brick_list, key=ball.distance):
        x_distance = ball.xcor() - brick.xcor()
        y_distance = ball.ycor() - brick.ycor()
        if abs(x_distance) < 44 and abs(y_distance) < 16:
            is_side_hit = 44 - abs(x_distance) < 16 - abs(y_distance)
            # The ball only breaks a brick it is moving towards, so that one bounce breaks one brick.
            if is_side_hit and ball.x_move * x_distance < 0:
                ball.bounce_x()
            elif not is_side_hit and ball.y_move * y_distance < 0:
                ball.bounce_y()
            else:
                continue

            bricks.remove_brick(brick)
            scoreboard.add_points(brick.points)
            if len(bricks.brick_list) % 8 == 0 and ball.move_speed < 11:
                ball.move_speed += 0.5
            return


draw_walls()
paddle = Paddle()
ball = Ball()
bricks = Bricks()
scoreboard = Scoreboard()

screen.listen()
screen.onkeypress(paddle.start_left, key="Left")
screen.onkeyrelease(paddle.stop_left, key="Left")
screen.onkeypress(paddle.start_right, key="Right")
screen.onkeyrelease(paddle.stop_right, key="Right")
screen.onkey(ball.launch, key="space")

try:
    while not game_over:
        paddle.move()
        if ball.is_launched:
            # The ball moves in small steps, so that it cannot pass through a brick.
            for step in range(3):
                ball.move()
                detect_wall_collision()
                detect_paddle_collision()
                detect_brick_collision()
        else:
            ball.rest_on_paddle(paddle)

        # Detect paddle misses.
        if ball.ycor() < -290:
            scoreboard.lose_life()
            ball.rest_on_paddle(paddle)

        if scoreboard.lives == 0:
            game_over = True
            scoreboard.show_message("GAME OVER!")
        elif len(bricks.brick_list) == 0:
            game_over = True
            scoreboard.show_message("YOU WIN!")

        screen.update()
        time.sleep(0.025)

    screen.exitonclick()
except (Terminator, TclError):
    print("The game window was closed. Goodbye!")
