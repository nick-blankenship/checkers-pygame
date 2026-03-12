import pygame
from check.constants import WHITE, BLUE, SQUARE_SIZE, BLACK
from check.board import Board



class Game:
    """
    Game class to represent current game being played. Holds board object which game is being played.
    """
    def __init__(self, win):
        self._init()
        self.win = win

        
    def update(self):
        self.board.draw(self.win)
        self.draw_valid_moves(self.valid_moves)
        pygame.display.update()

    def _init(self):
        self.selected = None
        self.board = Board()
        self.turn = BLACK
        self.valid_moves = {}
        self.mid_jump = False

    def winner(self):
        return self.board.winner()

    def reset(self):
        self._init()

    def select(self, row, col):
        # During a multi-jump the player must continue jumping with the same piece
        if self.mid_jump:
            return self._move(row, col)

        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)

        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True

        return False


    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and piece == 0 and (row, col) in self.valid_moves:
            skipped = self.valid_moves[(row, col)]
            self.board.move(self.selected, row, col)
            if skipped:
                self.board.remove(skipped)
                # Check whether further captures are available from the new position
                further = {m: s for m, s in self.board.get_valid_moves(self.selected).items() if s}
                if further:
                    self.valid_moves = further
                    self.mid_jump = True
                    return True
            self.mid_jump = False
            self.change_turn()
        else:
            return False

        return True


    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, BLUE, (col * SQUARE_SIZE + SQUARE_SIZE//2, row * SQUARE_SIZE + SQUARE_SIZE//2), 15)

    
    def change_turn(self):
        self.valid_moves = {}
        if self.turn == BLACK:
            self.turn = WHITE
        else:
            self.turn = BLACK

    def get_board(self):
        return self.board

    def ai_move(self, board):
        self.board = board
        self.change_turn()