import pygame

# Initialies pygame and creates the window
pygame.init()
screen = pygame.display.set_mode((700, 740))


class Square():
    '''
    creates the square class for the tiles on the board including their
    coordinates and other size or appearnace modifiers
    '''
    def __init__(self, coord, column, row, size, color):
        self.coord = coord
        self.xloc = column*size + 60
        self.yloc = (7-row)*size + 100
        self.rect = pygame.Rect(self.xloc, self.yloc, size, size)
        self.color = color
        self.selected = (False, '')
        self.knight = False


class Knight():
    '''
    Creates the knight class to keep track of the square
    the knight is on and moves it
    '''
    def __init__(self, start):
        self.square = start
        start.knight = True

    def moveknight(self, board, path, move_index):
        '''
        Moves the knight along the given path
        and returns the index of the next move
        '''
        if move_index >= len(path):
            return move_index

        move = path[move_index]

        for square in board:
            if square.coord == move:
                if self.square:
                    self.square.knight = False
                square.knight = self
                self.square = square

                move_index += 1
                break

        return move_index


def create_board():
    '''
    creates a chess board
    '''
    board_list = set()
    for i in range(1, 9):
        for m in ["a", "b", "c", "d", "e", "f", "g", "h"]:
            board_list.add(m + str(i))
    return board_list


board1 = create_board()


def possible_nodes(board, node):
    '''
    returns all possible nodes that a knight can jump to and checks if they
    are on a chess board
    returns list of all possible squares
    '''
    letter_dict = {chr(97 + i): i + 1 for i in range(8)}
    rev_letter = {v: k for k, v in letter_dict.items()}

    letter = letter_dict[node[0]]
    number = int(node[1])

    moves = [
        (letter + 2, number + 1),
        (letter + 2, number - 1),
        (letter - 2, number + 1),
        (letter - 2, number - 1),
        (letter + 1, number + 2),
        (letter + 1, number - 2),
        (letter - 1, number + 2),
        (letter - 1, number - 2),
    ]

    valid_moves = []
    for l, n in moves:
        if 0 < l < 9 and 0 < n < 9:
            valid_moves.append(rev_letter[l] + str(n))

    return valid_moves


def square_weight(board, square):
    '''
    Creates weights for the squares
    '''
    letter_dict = {chr(97 + i): i + 1 for i in range(8)}
    file = letter_dict[square[0]]
    rank = int(square[1])

    center_x, center_y = 4.5, 4.5
    distance = ((file - center_x)**2 + (rank - center_y)**2) ** 0.5

    if distance < 1:
        weight = 4
    elif distance < 2:
        weight = 3
    elif distance < 3:
        weight = 2
    else:
        weight = 1

    return weight


def knight_path(board, start, end):
    '''
    returns path from the start node to the end node
    length to s is 0
    '''
    path = {}
    dist = {}

    path[start] = [start]
    dist[start] = 0

    boolean = True

    while boolean:
        temp_list = []
        for i in set(dist.keys()):
            for b in possible_nodes(board, i):
                if b not in set(dist.keys()):
                    temp_list.append((b, i, dist[i] + square_weight(board, b)))

        temp_min = float("inf")
        temp_node = ""
        prev_node = ""

        for q in temp_list:
            if q[2] < temp_min:
                temp_min = q[2]
                temp_node = q[0]
                prev_node = q[1]

        dist[temp_node] = temp_min
        path[temp_node] = path[prev_node] + [temp_node]

        if temp_node == end:
            boolean = False

    return path[temp_node]


# Imports and creates the knight image
knightimage = pygame.image.load("knight.png").convert_alpha()
knightimage = pygame.transform.scale(knightimage, (80, 80))

columns = ["a", "b", "c", "d", "e", "f", "g", "h"]
board = []

# creates squares for the board with coordinates
for row in range(0, 8):
    for column in range(0, 8):
        coords = columns[column]+str(row+1)
        if (row + column) % 2 == 0:
            color = 'white'
        else:
            color = 'black'
        square = Square(coords, column, row, 80, color)
        board.append(square)

for square in board:
    pygame.draw.rect(screen, square.color, square.rect)

running = True
clock = pygame.time.Clock()
last_move_time = pygame.time.get_ticks()
move_delay = 500
path_index = 0
path = []

start = False
end = False

# Pygame function loop
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            pressed = event.pos
            for square in board:
                if square.rect.collidepoint(pressed):
                    if not start:
                        start = True
                        startsquare = square
                        square.selected = (True, 'green')
                        end = False
                    elif not end:
                        endsquare = square
                        square.selected = (True, 'red')
                        end = True
                        knight = Knight(startsquare)
    # moving knight
    if end and start and path == []:
        path = knight_path(board1, startsquare.coord, endsquare.coord)
    curtime = pygame.time.get_ticks()
    if curtime - last_move_time >= move_delay and end:
        path_index = knight.moveknight(board, path, path_index)
        last_move_time = curtime

    # making board
    screen.fill('grey')
    for square in board:
        pygame.draw.rect(screen, square.color, square.rect)
        if square.selected[0]:
            pygame.draw.rect(screen, square.selected[1], square.rect, 5)
        if end:
            if square == knight.square:
                screen.blit(knightimage, (square.xloc, square.yloc))

    # Writing numbers and letters
    arial = pygame.font.SysFont("Arial", 30)
    for i in range(8):
        txt = arial.render(str(i+1), True, 'black')
        screen.blit(txt, ((80*(i+1))+40, 60))

    for i in range(8):
        txt = arial.render(columns[i], True, 'black')
        screen.blit(txt, (20, (80*(i+1)+40)))
    # Writing choose text
    if not start:
        txt = arial.render('Choose a starting square', True, 'black')
        screen.blit(txt, (200, 20))
    elif not end:
        txt = arial.render('Choose a ending square', True, 'black')
        screen.blit(txt, (200, 20))

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
