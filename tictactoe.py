import pygame
import random
import json
import logging
import sys
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def validate_board(board):
    """Validate that the board is a 3x3 grid with values in {-1, 0, 1}."""
    if not isinstance(board, list) or len(board) != 3:
        raise ValueError(
            f"Board must be a 3x3 list, got {type(board).__name__} "
            f"with length {len(board) if isinstance(board, list) else 'N/A'}"
        )
    for i, row in enumerate(board):
        if not isinstance(row, list) or len(row) != 3:
            raise ValueError(
                f"Board row {i} must be a list of length 3, got "
                f"{type(row).__name__} with length {len(row) if isinstance(row, list) else 'N/A'}"
            )
        for j, cell in enumerate(row):
            if cell not in (-1, 0, 1):
                raise ValueError(
                    f"Board cell [{i}][{j}] must be -1, 0, or 1, got {cell}"
                )


def validate_player(player):
    """Validate that the player value is 1 or -1."""
    if player not in (1, -1):
        raise ValueError(f"Player must be 1 or -1, got {player}")


def load_model(filepath="model.json"):
    """Load the neural network model from a JSON file with error handling."""
    if not os.path.exists(filepath):
        logger.error("Model file '%s' not found.", filepath)
        raise FileNotFoundError(f"Model file '{filepath}' not found.")

    try:
        with open(filepath, "r") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        logger.error("Model file '%s' contains invalid JSON: %s", filepath, e)
        raise ValueError(f"Model file '{filepath}' contains invalid JSON: {e}") from e

    required_keys = {"w1", "b1", "w2", "b2"}
    missing_keys = required_keys - set(data.keys())
    if missing_keys:
        logger.error(
            "Model file '%s' is missing required keys: %s", filepath, missing_keys
        )
        raise KeyError(
            f"Model file '{filepath}' is missing required keys: {missing_keys}"
        )

    # Validate dimensions
    w1 = data["w1"]
    b1 = data["b1"]
    w2 = data["w2"]
    b2 = data["b2"]

    if not isinstance(w1, list) or len(w1) != 15:
        raise ValueError(
            f"w1 must be a list of length 15, got length "
            f"{len(w1) if isinstance(w1, list) else 'N/A'}"
        )
    for i, row in enumerate(w1):
        if not isinstance(row, list) or len(row) != 9:
            raise ValueError(
                f"w1[{i}] must be a list of length 9, got length "
                f"{len(row) if isinstance(row, list) else 'N/A'}"
            )

    if not isinstance(b1, list) or len(b1) != 15:
        raise ValueError(
            f"b1 must be a list of length 15, got length "
            f"{len(b1) if isinstance(b1, list) else 'N/A'}"
        )

    if not isinstance(w2, list) or len(w2) != 9:
        raise ValueError(
            f"w2 must be a list of length 9, got length "
            f"{len(w2) if isinstance(w2, list) else 'N/A'}"
        )
    for i, row in enumerate(w2):
        if not isinstance(row, list) or len(row) != 15:
            raise ValueError(
                f"w2[{i}] must be a list of length 15, got length "
                f"{len(row) if isinstance(row, list) else 'N/A'}"
            )

    if not isinstance(b2, list) or len(b2) != 9:
        raise ValueError(
            f"b2 must be a list of length 9, got length "
            f"{len(b2) if isinstance(b2, list) else 'N/A'}"
        )

    logger.info("Model loaded successfully from '%s'.", filepath)
    return data


pygame.init()
screen = pygame.display.set_mode((400, 400))
pygame.display.set_caption("Tic-tac-toe")
board = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
turn = 0
pygame.draw.line(screen, (255, 255, 255), (133, 0), (133, 400), 5)
pygame.draw.line(screen, (255, 255, 255), (266, 0), (266, 400), 5)
pygame.draw.line(screen, (255, 255, 255), (0, 133), (400, 133), 5)
pygame.draw.line(screen, (255, 255, 255), (0, 266), (400, 266), 5)
pygame.display.flip()

training = False
board_num = 10
training_data = []
moves_to_simulate = 0
for i in range(board_num):
    training_data.append([])
    for j in range(3):
        training_data[i].append([])
        for k in range(3):
            training_data[i][j].append(0)
moves_simulated = 0
training_boards_completed = 0


try:
    data = load_model("model.json")
    w1 = data["w1"]
    b1 = data["b1"]
    w2 = data["w2"]
    b2 = data["b2"]
except (FileNotFoundError, ValueError, KeyError) as e:
    logger.critical("Failed to load model: %s. Exiting.", e)
    pygame.quit()
    sys.exit(1)

def check_win(board=board):
    validate_board(board)
    a = 0
    b = 0
    c = 0
    d = 0
    e = 0
    f = 0
    g = 0
    h = 0
    for i in range(3):
        a += board[i][0]
        b += board[i][1]
        c += board[i][2]
        d += board[0][i]
        e += board[1][i]
        f += board[2][i]
        g += board[i][i]
        h += board[i][2 - i]
    if a == 3 or b == 3 or c == 3 or d == 3 or e == 3 or f == 3 or g == 3 or h == 3:
        return 1
    elif (
        a == -3
        or b == -3
        or c == -3
        or d == -3
        or e == -3
        or f == -3
        or g == -3
        or h == -3
    ):
        return -1
    else:
        return 0

def get_valid_moves(board=board):
    validate_board(board)
    valid_moves = []
    for i in range(3):
        for j in range(3):
            if board[i][j] == 0:
                valid_moves.append((i, j))
    return valid_moves

def simulate_move(board, move, player):
    validate_board(board)
    validate_player(player)
    if not isinstance(move, (list, tuple)) or len(move) != 2:
        raise ValueError(f"Move must be a (row, col) tuple, got {move}")
    row, col = move
    if not (0 <= row < 3 and 0 <= col < 3):
        raise ValueError(f"Move ({row}, {col}) is out of bounds for a 3x3 board")
    if board[row][col] != 0:
        raise ValueError(
            f"Cell ({row}, {col}) is already occupied (value={board[row][col]})"
        )
    new_board = [row_[:] for row_ in board]
    new_board[row][col] = player
    return new_board

def minimax(board1, player):
    """Minimax algorithm for tic-tac-toe.

    Args:
        board1: A 3x3 list representing the board state.
        player: 1 (maximizing) or -1 (minimizing).

    Returns:
        A tuple (score, best_move) where score is the evaluation and
        best_move is a (row, col) tuple or None if the game is over.

    Raises:
        ValueError: If board1 or player is invalid.
    """
    global moves_simulated
    global moves_to_simulate
    global training
    global training_data
    global training_boards_completed

    validate_board(board1)
    validate_player(player)

    logger.debug("Moves simulated so far: %d", moves_simulated)

    if training:
        moves_simulated += 1
    if moves_simulated == moves_to_simulate and training:
        return 0, None  # Return a neutral score instead of the string "done"

    winner = check_win(board1)
    if winner != 0:
        return winner, None

    valid_moves = get_valid_moves(board1)
    if not valid_moves:
        return 0, None

    best_move = None
    best_training_board = None

    if player == 1:
        max_eval = -float("inf")
        possibilities = []
        for move in valid_moves:
            new_board = simulate_move(board1, move, player)
            score, _ = minimax(new_board, -player)
            if score > max_eval:
                # Strictly better score found: clear old possibilities
                max_eval = score
                best_move = move
                possibilities = [move]
                if training:
                    best_training_board = new_board
            elif score == max_eval:
                # Equal score: add to possibilities for random tie-breaking
                possibilities.append(move)
            logger.debug(
                "Evaluated move %s for player %d: score=%s", move, player, score
            )
        if len(possibilities) > 0:
            best_move = random.choice(possibilities)
            if training and best_training_board is not None:
                training_data[training_boards_completed] = best_training_board
        return max_eval, best_move
    else:
        min_eval = float("inf")
        possibilities = []
        for move in valid_moves:
            new_board = simulate_move(board1, move, player)
            score, _ = minimax(new_board, -player)
            if score < min_eval:
                # Strictly better score found: clear old possibilities
                min_eval = score
                best_move = move
                possibilities = [move]
                if training:
                    best_training_board = new_board
            elif score == min_eval:
                # Equal score: add to possibilities for random tie-breaking
                possibilities.append(move)
        if len(possibilities) > 0:
            best_move = random.choice(possibilities)
            if training and best_training_board is not None:
                training_data[training_boards_completed] = best_training_board
        return min_eval, best_move

training = True
for i in range(board_num):
    training_boards_completed = i
    moves_simulated = 0
    moves_to_simulate = random.randint(1, 9)
    logger.info(
        "Training board %d/%d (simulating %d moves)...",
        i + 1,
        board_num,
        moves_to_simulate,
    )
    minimax(training_data[i], random.choice((1, -1)))
    moves_to_simulate = 0
    logger.info("Completed training board %d/%d.", i + 1, board_num)
logger.info("Training data generated: %s", training_data)
training = False


def player_vs_minimax():
    global board
    running = True
    turn = random.choice([0, 1])
    logger.info(
        "Game started. Player goes %s.", "first" if turn % 2 == 1 else "second"
    )
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if turn % 2 == 1:
                    x, y = pygame.mouse.get_pos()
                    row = min(y // 133, 2)  # Clamp to valid range [0, 2]
                    col = min(x // 133, 2)  # Clamp to valid range [0, 2]
                    if board[row][col] == 0:
                        turn += 1
                        board[row][col] = 1
                        pygame.draw.line(
                            screen,
                            (255, 0, 0),
                            (col * 133 + 20, row * 133 + 20),
                            (col * 133 + 113, row * 133 + 113),
                            5,
                        )
                        pygame.draw.line(
                            screen,
                            (255, 0, 0),
                            (col * 133 + 20, row * 133 + 113),
                            (col * 133 + 113, row * 133 + 20),
                            5,
                        )
                    else:
                        logger.warning(
                            "Cell (%d, %d) is already occupied. Choose another cell.",
                            row,
                            col,
                        )
        if check_win() == 1:
            logger.info("X wins!")
            break
        elif check_win() == -1:
            logger.info("O wins!")
            break
        elif not get_valid_moves():
            logger.info("It's a tie!")
            break
        if turn % 2 == 0:
            _, best_move = minimax(board, -1)
            if best_move is None:
                logger.error(
                    "Minimax returned no valid move. "
                    "This should not happen on a non-terminal board."
                )
                break
            board[best_move[0]][best_move[1]] = -1
            pygame.draw.circle(
                screen,
                (0, 255, 0),
                (best_move[1] * 133 + 66, best_move[0] * 133 + 66),
                46,
                5,
            )
            turn += 1
        pygame.display.flip()
        if check_win() == 1:
            logger.info("X wins!")
            break
        elif check_win() == -1:
            logger.info("O wins!")
            break
        elif not get_valid_moves():
            logger.info("It's a tie!")
            break

data = {"w1": w1, "b1": b1, "w2": w2, "b2": b2}

try:
    with open("model.json", "w") as f:
        json.dump(data, f)
    logger.info("Model saved successfully to 'model.json'.")
except OSError as e:
    logger.error("Failed to save model to 'model.json': %s", e)
