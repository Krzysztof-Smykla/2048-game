import tkinter as tk
import random
import os

# Window setup
WIDTH, HEIGHT = 400, 500
TILE_SIZE = 90
PADDING = 10

# Colors
colors = {
    0: "#ccc0b3",
    2: "#eee4da",
    4: "#ede0c8",
    8: "#f2b179",
    16: "#f59563",
    32: "#f67c5f",
    64: "#f65e3b",
    128: "#edcf72",
    256: "#edcc61",
    512: "#edc850",
    1024: "#edc53f",
    2048: "#edc22e",
    'light text': "#f9f6f2",
    'dark text': "#776e65",
    'bg': "#bbada0"
}

# Initialize game variables
board_values = [[0 for _ in range(4)] for _ in range(4)]
game_over = False
spawn_new = True
init_count = 0
direction = ''
score = 0

# High score file setup
if not os.path.exists("high_score"):
    with open("high_score", "w") as f:
        f.write("0")
with open("high_score", "r") as f:
    high_score = int(f.readline().strip() or 0)


def new_pieces(board):
    """Spawn a new 2 or 4 randomly"""
    empties = [(i, j) for i in range(4) for j in range(4) if board[i][j] == 0]
    if not empties:
        return board, True
    i, j = random.choice(empties)
    board[i][j] = 4 if random.randint(1, 10) == 10 else 2
    return board, False


def take_turn(direc, board):
    """Perform one move in a given direction"""
    global score
    merged = [[False for _ in range(4)] for _ in range(4)]

    if direc == 'UP':
        for i in range(1, 4):
            for j in range(4):
                if board[i][j]:
                    k = i
                    while k > 0 and board[k - 1][j] == 0:
                        board[k - 1][j], board[k][j] = board[k][j], 0
                        k -= 1
                    if k > 0 and board[k - 1][j] == board[k][j] and not merged[k - 1][j]:
                        board[k - 1][j] *= 2
                        score += board[k - 1][j]
                        board[k][j] = 0
                        merged[k - 1][j] = True

    elif direc == 'DOWN':
        for i in range(2, -1, -1):
            for j in range(4):
                if board[i][j]:
                    k = i
                    while k < 3 and board[k + 1][j] == 0:
                        board[k + 1][j], board[k][j] = board[k][j], 0
                        k += 1
                    if k < 3 and board[k + 1][j] == board[k][j] and not merged[k + 1][j]:
                        board[k + 1][j] *= 2
                        score += board[k + 1][j]
                        board[k][j] = 0
                        merged[k + 1][j] = True

    elif direc == 'LEFT':
        for i in range(4):
            for j in range(1, 4):
                if board[i][j]:
                    k = j
                    while k > 0 and board[i][k - 1] == 0:
                        board[i][k - 1], board[i][k] = board[i][k], 0
                        k -= 1
                    if k > 0 and board[i][k - 1] == board[i][k] and not merged[i][k - 1]:
                        board[i][k - 1] *= 2
                        score += board[i][k - 1]
                        board[i][k] = 0
                        merged[i][k - 1] = True

    elif direc == 'RIGHT':
        for i in range(4):
            for j in range(2, -1, -1):
                if board[i][j]:
                    k = j
                    while k < 3 and board[i][k + 1] == 0:
                        board[i][k + 1], board[i][k] = board[i][k], 0
                        k += 1
                    if k < 3 and board[i][k + 1] == board[i][k] and not merged[i][k + 1]:
                        board[i][k + 1] *= 2
                        score += board[i][k + 1]
                        board[i][k] = 0
                        merged[i][k + 1] = True

    return board


def check_game_over(board):
    """Check if no moves are left"""
    for i in range(4):
        for j in range(4):
            if board[i][j] == 0:
                return False
            if i < 3 and board[i][j] == board[i + 1][j]:
                return False
            if j < 3 and board[i][j] == board[i][j + 1]:
                return False
    return True


def restart_game():
    """Restart the game"""
    global board_values, score, game_over, spawn_new, init_count, direction
    board_values = [[0 for _ in range(4)] for _ in range(4)]
    score = 0
    spawn_new = True
    init_count = 0
    direction = ''
    game_over = False
    update_board()


def draw_board(canvas):
    """Draw the entire board"""
    canvas.delete("all")
    canvas.create_rectangle(0, 0, 400, 400, fill=colors['bg'], outline="")
    for i in range(4):
        for j in range(4):
            value = board_values[i][j]
            color = colors.get(value, "#ff00d4")
            x0 = j * TILE_SIZE + PADDING
            y0 = i * TILE_SIZE + PADDING
            x1 = x0 + TILE_SIZE - PADDING
            y1 = y0 + TILE_SIZE - PADDING
            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="#776e65", width=2)
            if value:
                text_color = colors['light text'] if value > 8 else colors['dark text']
                font_size = 36 - len(str(value)) * 4
                canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2,
                                   text=str(value), fill=text_color,
                                   font=("Calibri", font_size, "bold"))
    canvas.create_text(10, 420, anchor="w", text=f"Score: {score}", font=("Calibri", 16, "bold"))
    canvas.create_text(10, 450, anchor="w", text=f"High Score: {high_score}", font=("Calibri", 16, "bold"))
    if game_over:
        canvas.create_rectangle(50, 150, 350, 250, fill="black", outline="")
        canvas.create_text(200, 180, text="Game Over!", fill="white", font=("Calibri", 20, "bold"))
        canvas.create_text(200, 220, text="Press Enter to Restart", fill="white", font=("Calibri", 14))


def update_board():
    """Refresh game visuals"""
    global spawn_new, init_count, game_over, high_score, board_values

    if spawn_new or init_count < 2:
        board_values, _ = new_pieces(board_values)
        spawn_new = False
        init_count += 1

    if check_game_over(board_values):
        game_over = True

    if score > high_score:
        high_score = score
        with open("high_score", "w") as f:
            f.write(str(high_score))

    draw_board(canvas)


def key_handler(event):
    """Handle arrow key and Enter presses"""
    global direction, spawn_new, board_values, game_over

    if game_over:
        if event.keysym == "Return":
            restart_game()
        return

    if event.keysym in ("Up", "Down", "Left", "Right"):
        direction = event.keysym.upper()
        board_values = take_turn(direction, board_values)
        spawn_new = True
        update_board()


# Tkinter setup
root = tk.Tk()
root.title("2048 (Tkinter Edition)")
root.resizable(False, False)

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="gray")
canvas.pack()

root.bind("<KeyRelease>", key_handler)

update_board()
root.mainloop()
