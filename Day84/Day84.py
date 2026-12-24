from tic_tac_toe_art import tic_tac_toe_logo

print("Day 84 - 100 Days of Code.")
print("Welcome to Tic Tac Toe.")
print(tic_tac_toe_logo)

winning_lines = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows.
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns.
    (0, 4, 8), (2, 4, 6)  # Diagonals.
]
scores = {"X": 0, "O": 0}
does_user_wish_to_continue = True


def display_board(board):
    """Prints the board as a three by three grid."""
    print(f"\n {board[0]} | {board[1]} | {board[2]} ")
    print("---+---+---")
    print(f" {board[3]} | {board[4]} | {board[5]} ")
    print("---+---+---")
    print(f" {board[6]} | {board[7]} | {board[8]} \n")


def choose_square(board, player):
    """Asks the player for a square until they pick a free one, and returns its position on the board."""
    while True:
        square = input(f"Player {player}, choose a square (1-9):\n").strip()
        if square not in ["1", "2", "3", "4", "5", "6", "7", "8", "9"]:
            print("Please enter a number from 1 to 9.")
        elif square not in board:
            print("That square is already taken.")
        else:
            return board.index(square)


def has_won(board, player):
    """Checks whether the player has completed a row, a column or a diagonal."""
    for first, second, third in winning_lines:
        if board[first] == board[second] == board[third] == player:
            return True
    return False


def play_game():
    """Plays one game. Returns the winning player, or None if it is a draw."""
    # Every free square holds its own number, so that the players can see what to type.
    board = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
    player = "X"
    display_board(board)
    for turn in range(9):
        square = choose_square(board, player)
        board[square] = player
        display_board(board)
        if has_won(board, player):
            return player
        if player == "X":
            player = "O"
        else:
            player = "X"
    return None


while does_user_wish_to_continue:
    winner = play_game()
    if winner:
        scores[winner] += 1
        print(f"Player {winner} wins!")
    else:
        print("It's a draw!")
    print(f"Player X: {scores['X']} | Player O: {scores['O']}")
    does_user_wish_to_continue = input("Do you wish to play again (yes/no)?\n").strip().lower() in ("yes", "y")
print("Goodbye!")
