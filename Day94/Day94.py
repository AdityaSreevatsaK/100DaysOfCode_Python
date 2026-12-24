import time

import pyautogui

# The strip of the screen ahead of the dinosaur, as left, top, width and height in pixels.
# Calibrate once and paste the printed values here to skip calibration next time.
WATCHED_REGION = (600, 400, 500, 60)

COUNTDOWN_SECONDS = 5
CALIBRATION_SECONDS = 5
RUN_TIME_LIMIT = 300  # Seconds after which the bot stops by itself.
JUMP_PAUSE = 0.3  # Seconds to wait after a jump, while the dinosaur is in the air.

# How far ahead to look, as a fraction of the watched strip. It grows as the game speeds up.
START_LOOK_AHEAD = 0.22
MAXIMUM_LOOK_AHEAD = 0.45
SECONDS_TO_FULL_SPEED = 115

MINIMUM_CONTRAST = 60  # Difference in brightness from the background, large enough to ignore clouds.
MINIMUM_OBSTACLE_FRACTION = 0.02  # Fraction of the area that must stand out to count as an obstacle.

pyautogui.FAILSAFE = True  # Moving the mouse to a corner of the screen stops the bot.
pyautogui.PAUSE = 0

print("Day 94 - 100 Days of Code.")
print("Welcome to Google Dinosaur Game Bot.")


def get_look_ahead(elapsed_seconds):
    """
    Works out how far ahead to look, since the game gets faster over time.

    Args:
        elapsed_seconds (float): The seconds since the game started.

    Returns:
        float: The fraction of the watched strip to check.
    """
    progress = min(elapsed_seconds / SECONDS_TO_FULL_SPEED, 1)
    return START_LOOK_AHEAD + progress * (MAXIMUM_LOOK_AHEAD - START_LOOK_AHEAD)


def is_obstacle_ahead(image, look_ahead):
    """
    Checks whether something stands out from the background just ahead of the dinosaur.

    The most common shade is taken as the background, so it works in both the day and night modes.

    Args:
        image (Image): A picture of the watched strip, with the dinosaur just off its left edge.
        look_ahead (float): The fraction of the strip to check, starting from the left.

    Returns:
        bool: True if there is an obstacle, otherwise False.
    """
    width = max(1, round(image.width * look_ahead))
    histogram = image.crop((0, 0, width, image.height)).convert("L").histogram()
    background = histogram.index(max(histogram))
    obstacle_pixels = sum(count for shade, count in enumerate(histogram) if abs(shade - background) > MINIMUM_CONTRAST)
    return obstacle_pixels / (width * image.height) >= MINIMUM_OBSTACLE_FRACTION


def get_region(first_corner, second_corner):
    """
    Turns two corners into a region of the screen.

    Args:
        first_corner (tuple): The x and y coordinates of the top-left corner.
        second_corner (tuple): The x and y coordinates of the bottom-right corner.

    Returns:
        tuple: The left, top, width and height of the region.

    Raises:
        ValueError: If the second corner is not below and to the right of the first.
    """
    left, top = first_corner
    right, bottom = second_corner
    if right <= left or bottom <= top:
        raise ValueError("The second corner must be below and to the right of the first.")
    return int(left), int(top), int(right - left), int(bottom - top)


def count_down(message, seconds):
    """
    Prints a message and counts down the seconds.

    Args:
        message (str): The message to print first.
        seconds (int): The number of seconds to count.
    """
    print(message)
    for second in range(seconds, 0, -1):
        print(f"{second}...")
        time.sleep(1)


def calibrate():
    """
    Finds the watched strip from two mouse positions chosen by the user.

    Returns:
        tuple: The left, top, width and height of the watched strip.
    """
    print("Open the game on your main screen and jump once, so that the whole track is visible.")
    count_down("Point the mouse just in front of the dinosaur's nose, level with the top of its head.",
               CALIBRATION_SECONDS)
    first_corner = pyautogui.position()
    count_down("Now point at the right end of the track, just above the ground line.", CALIBRATION_SECONDS)
    region = get_region(first_corner, pyautogui.position())
    print(f"Calibrated. To reuse this, set WATCHED_REGION = {region}")
    return region


def play_game(region):
    """
    Starts the game and jumps over obstacles until the game ends or the user stops the bot.

    Args:
        region (tuple): The left, top, width and height of the watched strip.
    """
    pyautogui.press("space")
    start_time = time.monotonic()
    last_jump_image = None
    while (elapsed_seconds := time.monotonic() - start_time) < RUN_TIME_LIMIT:
        pyautogui.failSafeCheck()
        image = pyautogui.screenshot(region=region)
        if not is_obstacle_ahead(image, get_look_ahead(elapsed_seconds)):
            continue
        # The picture always changes during a jump, so an identical one means that the game has ended.
        if image == last_jump_image:
            print("The game seems to be over, so the bot has stopped.")
            return
        pyautogui.press("space")
        last_jump_image = image
        time.sleep(JUMP_PAUSE)
    print("The time limit was reached, so the bot has stopped.")


def main():
    """
    Calibrates the bot if needed, counts down and plays the game.
    """
    does_user_wish_to_calibrate = input("Do you wish to calibrate the bot (yes/no)?\n").strip().lower() == "yes"
    try:
        region = calibrate() if does_user_wish_to_calibrate else WATCHED_REGION
        count_down("Click on the game now. Move the mouse to a corner of the screen to stop the bot.",
                   COUNTDOWN_SECONDS)
        play_game(region)
    except ValueError as error:
        print(f"Calibration failed: {error}")
    except pyautogui.FailSafeException:
        print("The mouse reached a corner of the screen, so the bot has stopped.")


if __name__ == "__main__":
    main()
