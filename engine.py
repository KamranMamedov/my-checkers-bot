def get_initial_board():
    board = [[0 for _ in range(8)] for _ in range(8)]
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 != 0:
                if r < 3: board[r][c] = 2  # Черные
                elif r > 4: board[r][c] = 1 # Белые
    return board

def parse_move(move_str):
    columns = {'a': 0, 'b': 1, 'c': 2, 'd': 3, 'e': 4, 'f': 5, 'g': 6, 'h': 7}
    try:
        # Убираем лишние пробелы и тире, берем только буквы и цифры
        clean = move_str.strip().lower().replace("-", "")
        col = columns[clean[0]]
        row = 8 - int(clean[1:])
        return row, col
    except:
        return None

def count_pieces(board):
    white = sum(row.count(1) + row.count(3) for row in board)
    black = sum(row.count(2) + row.count(4) for row in board)
    return white, black

def get_valid_moves(board, player):
    capture_moves = []
    for r in range(8):
        for c in range(8):
            if (player == 1 and board[r][c] in [1, 3]) or (player == 2 and board[r][c] in [2, 4]):
                caps = get_captures(board, r, c)
                capture_moves.extend(caps)
    
    if capture_moves:
        return capture_moves
    
    normal_moves = []
    for r in range(8):
        for c in range(8):
            if (player == 1 and board[r][c] in [1, 3]) or (player == 2 and board[r][c] in [2, 4]):
                normal_moves.extend(get_normal_moves(board, r, c))
    return normal_moves

def get_normal_moves(board, r, c):
    moves = []
    piece = board[r][c]
    # Белые (1) идут вверх (-1), Черные (2) идут вниз (+1)
    dirs = [(-1, -1), (-1, 1)] if piece == 1 else [(1, -1), (1, 1)]
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 8 and 0 <= nc < 8 and board[nr][nc] == 0:
            moves.append(((r, c), (nr, nc)))
    return moves

def get_captures(board, r, c):
    captures = []
    piece = board[r][c]
    enemy = [2, 4] if piece in [1, 3] else [1, 3]
    # Бить можно во все 4 стороны!
    for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        mr, mc = r + dr, c + dc
        er, ec = r + 2*dr, c + 2*dc
        if 0 <= er < 8 and 0 <= ec < 8:
            if board[mr][mc] in enemy and board[er][ec] == 0:
                captures.append(((r, c), (er, ec)))
    return captures
