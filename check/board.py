import pygame
from .constants import BLACK, ROWS, SQUARE_SIZE, COLS, WHITE, BEIGE, BROWN, WIDTH, HEIGHT
from .piece import Piece

class Board:
    """
    Board object to represnt board at any given state. Holds all piece objects for given game state.
    """
    def __init__(self):
        self.board = []
        self.black_left = 12
        self.white_left = 12
        self.black_kings = 0
        self.white_kings = 0
        self._square_surface = None
        self.create_board()

    def __getstate__(self):
        state = self.__dict__.copy()
        state['_square_surface'] = None
        return state

    def _build_square_surface(self):
        surf = pygame.Surface((WIDTH, HEIGHT))
        surf.fill(BEIGE)
        for row in range(ROWS):
            for col in range(row % 2, ROWS, 2):
                pygame.draw.rect(surf, BROWN, (row * SQUARE_SIZE, col * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
        return surf

    def draw_squares(self, win):
        if self._square_surface is None:
            self._square_surface = self._build_square_surface()
        win.blit(self._square_surface, (0, 0))

    def evaluate(self):
        return self.white_left - self.black_left + (self.white_kings * 0.5 - self.black_kings * 0.5)

    def get_all_pieces(self, color):
        pieces = []
        for row in self.board:
            for piece in row:
                if piece != 0 and piece.color == color:
                    pieces.append(piece)
        return pieces

    def move(self, piece, row, col):
        self.board[piece.row][piece.col], self.board[row][col] = self.board[row][col], self.board[piece.row][piece.col]
        piece.move(row, col)

        if (row == ROWS - 1 or row == 0) and piece.king == False:
            piece.make_king()
            if piece.color == WHITE:
                self.white_kings += 1
            else:
                self.black_kings += 1

    def get_piece(self, row, col):
        return self.board[row][col]

    def create_board(self):
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if col % 2 == ((row + 1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, WHITE))
                    elif row > 4: 
                        self.board[row].append(Piece(row, col, BLACK))
                    else:
                        self.board[row].append(0)
                else:
                    self.board[row].append(0)

    def draw(self, win):
        self.draw_squares(win)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(win)

    def remove(self, pieces):
        for piece in pieces:
            self.board[piece.row][piece.col] = 0
            if piece != 0:
                if piece.color == BLACK:
                    self.black_left -= 1
                else:
                    self.white_left -= 1

    def has_valid_moves(self, color):
        for piece in self.get_all_pieces(color):
            if self.get_valid_moves(piece):
                return True
        return False

    def winner(self):
        if self.black_left <= 0:
            return WHITE
        elif self.white_left <= 0:
            return BLACK

        return None

    def winner_by_no_moves(self, turn):
        if not self.has_valid_moves(turn):
            if self.black_left > self.white_left:
                return BLACK
            elif self.white_left > self.black_left:
                return WHITE
            else:
                return 'Draw'
        return None

    def get_valid_moves(self, piece):
        moves = {}
        left = piece.col - 1
        right = piece.col + 1
        row = piece.row

        if piece.color == BLACK or piece.king:
            moves.update(self._look_left(row -1, max(row-3, -1), -1, piece.color, left))
            moves.update(self._look_right(row -1, max(row-3, -1), -1, piece.color, right))
        if piece.color == WHITE or piece.king:
            moves.update(self._look_left(row +1, min(row+3, ROWS), 1, piece.color, left))
            moves.update(self._look_right(row +1, min(row+3, ROWS), 1, piece.color, right))

        return moves

    def _look_left(self, start, stop, step, color, left, skipped=None):
        if skipped is None:
            skipped = []
        moves = {}
        last = []
        for r in range(start, stop, step):
            if left < 0:
                break

            current = self.board[r][left]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, left)] = last + skipped
                else:
                    moves[(r, left)] = last

                if last:
                    if step == -1:
                        row = max(r-3, 0)
                    else:
                        row = min(r+3, ROWS)
                    moves.update(self._look_left(r+step, row, step, color, left-1, skipped=last))
                    moves.update(self._look_right(r+step, row, step, color, left+1, skipped=last))
                break
            elif current.color == color:
                break
            else:
                last = [current]

            left -= 1

        return moves

    def _look_right(self, start, stop, step, color, right, skipped=None):
        if skipped is None:
            skipped = []
        moves = {}
        last = []
        for r in range(start, stop, step):
            if right >= COLS:
                break

            current = self.board[r][right]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, right)] = last + skipped
                else:
                    moves[(r, right)] = last

                if last:
                    if step == -1:
                        row = max(r-3, 0)
                    else:
                        row = min(r+3, ROWS)
                    moves.update(self._look_left(r+step, row, step, color, right-1, skipped=last))
                    moves.update(self._look_right(r+step, row, step, color, right+1, skipped=last))
                break
            elif current.color == color:
                break
            else:
                last = [current]

            right += 1
        return moves