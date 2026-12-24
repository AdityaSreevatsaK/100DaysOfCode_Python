import math
from tkinter import TclError
from turtle import Screen, Terminator, Turtle

from Ball import BALL_RADIUS, Ball
from Bricks import BRICK_HEIGHT, BRICK_WIDTH, Bricks
from Paddle import PADDLE_HEIGHT, PADDLE_WIDTH, Paddle
from Scoreboard import Scoreboard

FRAME_DELAY = 20  # Milliseconds between two frames.
WALL_X = 382
WALL_TOP = 240
WALL_BOTTOM = -290
LARGEST_STEP = 4  # The ball moves in steps smaller than a brick, so it cannot pass through one.
BRICKS_PER_SPEED_INCREASE = 8
WIDEST_BOUNCE_ANGLE = 60

print("Day 87 - 100 Days of Code.")
print("Welcome to Pebble Harbour.")

screen = Screen()
screen.setup(width=800, height=600)
screen.title("Pebble Harbour")
screen.bgcolor("midnightblue")
screen.tracer(0)


def draw_walls():
    """
    Method to draw the left, top and right walls.
    """
    turtle_helper = Turtle(visible=False)
    turtle_helper.pencolor("steelblue")
    turtle_helper.pensize(4)
    turtle_helper.penup()
    turtle_helper.goto(-WALL_X, WALL_BOTTOM)
    turtle_helper.pendown()
    turtle_helper.goto(-WALL_X, WALL_TOP)
    turtle_helper.goto(WALL_X, WALL_TOP)
    turtle_helper.goto(WALL_X, WALL_BOTTOM)


def get_overlap(block, width, height):
    """
    Method to get how far the ball overlaps a block along the x-axis and the y-axis.
    """
    overlap_x = width / 2 + BALL_RADIUS - abs(ball.xcor() - block.xcor())
    overlap_y = height / 2 + BALL_RADIUS - abs(ball.ycor() - block.ycor())
    return overlap_x, overlap_y


def detect_wall_collision():
    """
    Method to bounce the ball off the left, right and top walls.
    """
    if abs(ball.xcor()) > WALL_X - BALL_RADIUS:
        ball.bounce_x(direction=-1 if ball.xcor() > 0 else 1)
    if ball.ycor() > WALL_TOP - BALL_RADIUS:
        ball.bounce_y(direction=-1)


def detect_paddle_collision():
    """
    Method to bounce the ball off the paddle, at an angle set by where it lands.
    """
    overlap_x, overlap_y = get_overlap(paddle, PADDLE_WIDTH, PADDLE_HEIGHT)
    is_ball_above = ball.ycor() > paddle.ycor()
    if ball.y_move < 0 and is_ball_above and overlap_x > 0 and overlap_y > 0:
        offset = (ball.xcor() - paddle.xcor()) / (PADDLE_WIDTH / 2 + BALL_RADIUS)
        ball.set_direction(90 - offset * WIDEST_BOUNCE_ANGLE)


def detect_brick_collision():
    """
    Method to break the nearest brick touched by the ball and bounce off the side that was hit.
    """
    for brick in sorted(bricks.brick_list, key=ball.distance):
        overlap_x, overlap_y = get_overlap(brick, BRICK_WIDTH, BRICK_HEIGHT)
        if overlap_x <= 0 or overlap_y <= 0:
            continue

        # Ignore a brick the ball is already moving away from, so that one bounce breaks one brick.
        direction_x = 1 if ball.xcor() > brick.xcor() else -1
        direction_y = 1 if ball.ycor() > brick.ycor() else -1
        if overlap_x < overlap_y and ball.x_move * direction_x < 0:
            ball.bounce_x(direction_x)
        elif overlap_x >= overlap_y and ball.y_move * direction_y < 0:
            ball.bounce_y(direction_y)
        else:
            continue

        bricks.remove_brick(brick)
        scoreboard.add_points(brick.points)
        if len(bricks.brick_list) % BRICKS_PER_SPEED_INCREASE == 0:
            ball.increase_speed()
        return


def move_ball():
    """
    Method to move the ball by one frame in small steps, checking for collisions after each step.
    """
    number_of_steps = math.ceil(ball.move_speed / LARGEST_STEP)
    for _ in range(number_of_steps):
        ball.move(ball.move_speed / number_of_steps)
        detect_wall_collision()
        detect_paddle_collision()
        detect_brick_collision()

    # Detect paddle misses.
    if ball.ycor() < WALL_BOTTOM:
        scoreboard.lose_life()
        ball.rest_on_paddle(paddle)


def is_game_over():
    """
    Method to check whether the player has won or lost.
    """
    return scoreboard.lives == 0 or not bricks.brick_list


def update_game():
    """
    Method to update the paddle and the ball by one frame.
    """
    paddle.move()
    if ball.is_launched:
        move_ball()
    else:
        ball.rest_on_paddle(paddle)

    if is_game_over():
        message = "GAME OVER!" if scoreboard.lives == 0 else "YOU WIN!"
        scoreboard.show_message(message, hint="Click anywhere to exit.")
        screen.onclick(lambda x, y: screen.bye())


def play_frame():
    """
    Method to play one frame and schedule the next one until the game is over.
    """
    try:
        update_game()
        screen.update()
        if not is_game_over():
            screen.ontimer(play_frame, FRAME_DELAY)
    except (Terminator, TclError):
        print("The game window was closed. Goodbye!")


draw_walls()
paddle = Paddle(WALL_X)
ball = Ball()
bricks = Bricks()
scoreboard = Scoreboard()

screen.listen()
screen.onkeypress(paddle.start_left, key="Left")
screen.onkeyrelease(paddle.stop_left, key="Left")
screen.onkeypress(paddle.start_right, key="Right")
screen.onkeyrelease(paddle.stop_right, key="Right")
screen.onkey(ball.launch, key="space")

if __name__ == "__main__":
    print("Skip the pebble off your raft to collect every shell. Space launches it and the arrow keys move the raft.")
    play_frame()
    screen.mainloop()
