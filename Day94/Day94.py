import time

import pyautogui

# The strip of the screen ahead of the dinosaur, as left, top, width and height in pixels.
# Calibrate once and paste the printed values here to skip calibration next time.
WATCHED_REGION = (600, 400, 500, 60)

pyautogui.FAILSAFE = True  # Moving the mouse to a corner of the screen stops the bot.
pyautogui.PAUSE = 0

print("Day 94 - 100 Days of Code.")
print("Welcome to Google Dinosaur Game Bot.")


def count_down(message):
    """Prints a message and counts down five seconds."""
    print(message)
    for second in range(5, 0, -1):
        print(f"{second}...")
        time.sleep(1)


def calibrate():
    """Finds the strip to watch from two mouse positions chosen by the user."""
    print("Open the game on your main screen and jump once, so that the whole track is visible.")
    count_down("Point the mouse just in front of the dinosaur's nose, level with the top of its head.")
    left, top = pyautogui.position()
    count_down("Now point at the right end of the track, just above the ground line.")
    right, bottom = pyautogui.position()
    if right <= left or bottom <= top:
        print("Calibration failed: The second corner must be below and to the right of the first.")
        return None
    region = (int(left), int(top), int(right - left), int(bottom - top))
    print(f"Calibrated. To reuse this, set WATCHED_REGION = {region}")
    return region


def is_obstacle_ahead(image, seconds_played):
    """Checks whether something stands out from the background just ahead of the dinosaur."""
    # Look further ahead as the game speeds up, from 22% to 45% of the strip.
    look_ahead = min(0.22 + 0.002 * seconds_played, 0.45)
    width = max(1, round(image.width * look_ahead))
    shades = image.crop((0, 0, width, image.height)).convert("L").histogram()
    # The most common shade is the background, so this works in both the day and night modes.
    background = shades.index(max(shades))
    obstacle_pixels = 0
    for shade in range(256):
        if abs(shade - background) > 60:  # Clouds are fainter than this.
            obstacle_pixels += shades[shade]
    return obstacle_pixels / (width * image.height) >= 0.02


def play_game(region):
    """Jumps over obstacles until the game ends or five minutes have passed."""
    pyautogui.press("space")
    start_time = time.monotonic()
    last_jump_image = None
    while time.monotonic() - start_time < 300:
        pyautogui.failSafeCheck()
        image = pyautogui.screenshot(region=region)
        if is_obstacle_ahead(image, time.monotonic() - start_time):
            # The picture always changes during a jump, so an identical one means that the game has ended.
            if image == last_jump_image:
                print("The game seems to be over, so the bot has stopped.")
                return
            pyautogui.press("space")
            last_jump_image = image
            time.sleep(0.3)  # The dinosaur is in the air.
    print("The time limit was reached, so the bot has stopped.")


watched_region = WATCHED_REGION
if input("Do you wish to calibrate the bot (yes/no)?\n").strip().lower() == "yes":
    watched_region = calibrate()

if watched_region:
    count_down("Click on the game now. Move the mouse to a corner of the screen to stop the bot.")
    try:
        play_game(watched_region)
    except pyautogui.FailSafeException:
        print("The mouse reached a corner of the screen, so the bot has stopped.")
