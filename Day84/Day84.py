from itertools import cycle

from tic_tac_toe_art import tic_tac_toe_logo

PLAYERS = ("X", "O")
BOARD_SIZE = 9
WINNING_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows.
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns.
    (0, 4, 8), (2, 4, 6),  # Diagonals.
)

print("Day 84 - 100 Days of Code.")
print("Welcome to Tic Tac Toe.")


def create_board():
    """
    Creates an empty board, where every free square holds its own number.

    Returns:
        list[str]: The nine squares of the board.
    """
    return [str(square_number) for square_number in range(1, BOARD_SIZE + 1)]


def display_board(board):
    """
    Prints the board as a three by three grid.

    Args:
        board (list[str]): The nine squares of the board.
    """
    rows = [f" {board[start]} | {board[start + 1]} | {board[start + 2]} " for start in range(0, BOARD_SIZE, 3)]
    print("\n" + "\n---+---+---\n".join(rows) + "\n")


def find_winner(board):
    """
    Finds the player who has completed a row, a column or a diagonal.

    Args:
        board (list[str]): The nine squares of the board.

    Returns:
        str | None: The winning player, or None if nobody has won.
    """
    for first, second, third in WINNING_LINES:
        if board[first] == board[second] == board[third]:
            return board[first]
    return None


def is_board_full(board):
    """
    Checks whether every square has been taken.

    Args:
        board (list[str]): The nine squares of the board.

    Returns:
        bool: True if there are no free squares left.
    """
    return all(square in PLAYERS for square in board)


def get_square_index(board, user_entry):
    """
    Validates the square entered by a player.

    Args:
        board (list[str]): The nine squares of the board.
        user_entry (str): The text entered by the player.

    Returns:
        int: The index of the chosen square.

    Raises:
        ValueError: If the entry is not the number of a free square.
    """
    square_number = user_entry.strip()
    if square_number not in create_board():
        raise ValueError(f"Please enter a number from 1 to {BOARD_SIZE}.")
    if square_number not in board:
        raise ValueError("That square is already taken.")
    return board.index(square_number)


def play_turn(board, player):
    """
    Asks a player for a square until a valid one is entered, and marks it on the board.

    Args:
        board (list[str]): The nine squares of the board.
        player (str): The player whose turn it is.
    """
    while True:
        try:
            square_index = get_square_index(board, input(f"Player {player}, choose a square (1-{BOARD_SIZE}):\n"))
        except ValueError as error:
            print(error)
        else:
            board[square_index] = player
            return


def play_game():
    """
    Plays one game between two players.

    Returns:
        str | None: The winning player, or None if the game is a draw.
    """
    board = create_board()
    display_board(board)
    for player in cycle(PLAYERS):
        play_turn(board, player)
        display_board(board)
        winner = find_winner(board)
        if winner or is_board_full(board):
            return winner


if __name__ == "__main__":
    print(tic_tac_toe_logo)
    scores = dict.fromkeys(PLAYERS, 0)
    does_user_wish_to_continue = True

    while does_user_wish_to_continue:
        winning_player = play_game()
        if winning_player:
            scores[winning_player] += 1
            print(f"Player {winning_player} wins!")
        else:
            print("It's a draw!")
        print(" | ".join(f"Player {player}: {score}" for player, score in scores.items()))
        does_user_wish_to_continue = input("Do you wish to play again (yes/no)?\n").strip().lower() in ("yes", "y")
    print("Goodbye!")
