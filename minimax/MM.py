"""
Holds functions for minimax algorithm for computer opponent to move.
"""

from copy import deepcopy
from check.constants import BLACK, WHITE


def _apply(board, piece, move, skip):
    """Apply a move in-place. Returns undo info."""
    old_row, old_col, was_king = piece.row, piece.col, piece.king
    board.move(piece, move[0], move[1])
    if skip:
        board.remove(skip)
    return old_row, old_col, was_king


def _unapply(board, piece, undo_info, skip):
    """Reverse a previously applied move."""
    old_row, old_col, was_king = undo_info
    board.board[piece.row][piece.col], board.board[old_row][old_col] = (
        board.board[old_row][old_col], board.board[piece.row][piece.col]
    )
    piece.row, piece.col = old_row, old_col
    piece.calc_pos()
    if not was_king and piece.king:
        piece.king = False
        if piece.color == WHITE:
            board.white_kings -= 1
        else:
            board.black_kings -= 1
    for p in skip:
        board.board[p.row][p.col] = p
        if p.color == BLACK:
            board.black_left += 1
        else:
            board.white_left += 1


def _iter_moves(board, color):
    """Yield (piece, dest, skip) for every valid move of the given color."""
    for piece in board.get_all_pieces(color):
        for move, skip in board.get_valid_moves(piece).items():
            yield piece, move, skip


def _search(board, depth, alpha, beta, max_player):
    """Recursive minimax search. Returns only the score — no board copy made."""
    if depth == 0 or board.winner() is not None:
        return board.evaluate()

    color = WHITE if max_player else BLACK

    if max_player:
        best = float('-inf')
        for piece, move, skip in _iter_moves(board, color):
            undo = _apply(board, piece, move, skip)
            best = max(best, _search(board, depth - 1, alpha, beta, False))
            _unapply(board, piece, undo, skip)
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:
        best = float('inf')
        for piece, move, skip in _iter_moves(board, color):
            undo = _apply(board, piece, move, skip)
            best = min(best, _search(board, depth - 1, alpha, beta, True))
            _unapply(board, piece, undo, skip)
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best


def minimax(position, depth, alpha, beta, max_player, game):
    """
    Find the best move using minimax with alpha-beta pruning.

    Uses make/unmake internally so only one deepcopy is needed (to produce
    the returned board), rather than one per node explored.

    Returns (best_value, best_board).
    """
    if depth == 0 or position.winner() is not None:
        return position.evaluate(), position

    color = WHITE if max_player else BLACK
    best_val = float('-inf') if max_player else float('inf')
    best_move = None  # (piece_row, piece_col, dest, skip_coords)

    for piece, move, skip in _iter_moves(position, color):
        undo = _apply(position, piece, move, skip)
        val = _search(position, depth - 1, alpha, beta, not max_player)
        _unapply(position, piece, undo, skip)

        if (max_player and val > best_val) or (not max_player and val < best_val):
            best_val = val
            best_move = (piece.row, piece.col, move, [(p.row, p.col) for p in skip])

        if max_player:
            alpha = max(alpha, best_val)
        else:
            beta = min(beta, best_val)

        if beta <= alpha:
            break

    if best_move is not None:
        pr, pc, dest, skip_coords = best_move
        result = deepcopy(position)
        p = result.get_piece(pr, pc)
        skip_pieces = [result.get_piece(r, c) for r, c in skip_coords]
        result.move(p, dest[0], dest[1])
        if skip_pieces:
            result.remove(skip_pieces)
        return best_val, result

    return best_val, position
