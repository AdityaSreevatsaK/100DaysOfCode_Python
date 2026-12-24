from tkinter import TclError
from turtle import Screen, Terminator

from Beetles import Beetles
from Hedges import Hedges
from Scoreboard import Scoreboard
from Shots import Shots
from Sprinkler import Sprinkler

FRAME_DELAY = 20  # Milliseconds between two frames.
WALL_X = 385
SPRINKLER_SHOT_SPEED = 11
BEETLE_SHOT_SPEED = -6

print("Day 95 - 100 Days of Code.")
print("Welcome to Night Garden Guard.")

screen = Screen()
screen.setup(width=800, height=600)
screen.title("Night Garden Guard")
screen.bgcolor("darkslategrey")
screen.tracer(0)


def is_touching(first, second):
    """
    Method to check whether two objects overlap, using their widths and heights.
    """
    return (abs(first.xcor() - second.xcor()) < (first.width + second.width) / 2
            and abs(first.ycor() - second.ycor()) < (first.height + second.height) / 2)


def get_touched(item, targets):
    """
    Method to get the first target touched by an item, or None if there is none.
    """
    return next((target for target in targets if is_touching(item, target)), None)


def detect_hedge_collisions():
    """
    Method to wear away the hedges where shots or beetles touch them.
    """
    for shots in (sprinkler_shots, beetle_shots):
        for shot in shots.shot_list.copy():
            clump = get_touched(shot, hedges.clump_list)
            if clump:
                hedges.remove_clump(clump)
                shots.remove_shot(shot)

    for clump in hedges.clump_list.copy():
        if get_touched(clump, beetles.beetle_list):
            hedges.remove_clump(clump)


def detect_beetle_hits():
    """
    Method to remove the beetles hit by the sprinkler and add their points.
    """
    for shot in sprinkler_shots.shot_list.copy():
        beetle = get_touched(shot, beetles.beetle_list)
        if beetle:
            beetles.remove_beetle(beetle)
            sprinkler_shots.remove_shot(shot)
            scoreboard.add_points(beetle.points)


def detect_sprinkler_hit():
    """
    Method to take away a life when a beetle shot hits the sprinkler.
    """
    if get_touched(sprinkler, beetle_shots.shot_list):
        scoreboard.lose_life()
        beetle_shots.clear_shots()
        sprinkler.reset_position()


def has_player_won():
    """
    Method to check whether every beetle has been shot.
    """
    return not beetles.beetle_list


def has_player_lost():
    """
    Method to check whether the lives have run out or the beetles have reached the sprinkler.
    """
    if has_player_won():
        return scoreboard.lives == 0
    return scoreboard.lives == 0 or beetles.get_lowest_y() <= sprinkler.ycor() + sprinkler.height / 2


def update_game():
    """
    Method to update every object by one frame.
    """
    sprinkler.move()
    sprinkler.fire(sprinkler_shots)
    beetles.move()
    beetles.fire(beetle_shots)
    sprinkler_shots.move()
    beetle_shots.move()

    detect_hedge_collisions()
    detect_beetle_hits()
    detect_sprinkler_hit()


def show_result():
    """
    Method to show the result and close the window on the next click.
    """
    message = "GAME OVER!" if has_player_lost() else "YOU WIN!"
    scoreboard.show_message(message, hint="Click anywhere to exit.")
    screen.onclick(lambda x, y: screen.bye())


def play_frame():
    """
    Method to play one frame and schedule the next one until the game is over.
    """
    try:
        update_game()
        is_game_over = has_player_won() or has_player_lost()
        if is_game_over:
            show_result()
        screen.update()
        if not is_game_over:
            screen.ontimer(play_frame, FRAME_DELAY)
    except (Terminator, TclError):
        print("The game window was closed. Goodbye!")


sprinkler = Sprinkler(WALL_X)
sprinkler_shots = Shots(colour="aqua", speed=SPRINKLER_SHOT_SPEED)
beetles = Beetles(WALL_X)
beetle_shots = Shots(colour="yellowgreen", speed=BEETLE_SHOT_SPEED)
hedges = Hedges()
scoreboard = Scoreboard()

screen.listen()
screen.onkeypress(sprinkler.start_left, key="Left")
screen.onkeyrelease(sprinkler.stop_left, key="Left")
screen.onkeypress(sprinkler.start_right, key="Right")
screen.onkeyrelease(sprinkler.stop_right, key="Right")
screen.onkeypress(sprinkler.start_firing, key="space")
screen.onkeyrelease(sprinkler.stop_firing, key="space")

if __name__ == "__main__":
    print("Beetles are after your garden! The arrow keys move the sprinkler, and holding space sprays water.")
    play_frame()
    screen.mainloop()
