import pygame
import random
import json


pygame.init()
screen =pygame.display.set_mode((400,400))
pygame.display.set_caption("Tic-tac-toe")
board = [[0,0,0],[0,0,0],[0,0,0]]
turn = 0
pygame.draw.line(screen, (255,255,255), (133,0), (133,400), 5)
pygame.draw.line(screen, (255,255,255), (266,0), (266,400), 5)
pygame.draw.line(screen, (255,255,255), (0,133), (400,133), 5)
pygame.draw.line(screen, (255,255,255), (0,266), (400,266), 5)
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


#w1 = []
#for i in range(15):
#    w1.append([])
#    for j in range(9):
#        w1[i].append(random.uniform(-0.5,0.5))
#
#w2 = []
#for i in range(9):
#    w2.append([])
#    for j in range(15):
#        w2[i].append(random.uniform(-0.5,0.5))
#
#b1 = []
#for i in range(15):
#    b1.append(random.uniform(-0.5,0.5))
#
#b2 = []
#for i in range(9):
#    b2.append(random.uniform(-0.5,0.5))

with open("model.json", "r") as f:
    data = json.load(f)

w1 = data["w1"]
b1 = data["b1"]
w2 = data["w2"]
b2 = data["b2"]

def check_win(board=board):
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
        h += board[i][2-i]    
    if a == 3 or b == 3 or c == 3 or d == 3 or e == 3 or f == 3 or g == 3 or h == 3:
        return 1
    elif a == -3 or b == -3 or c == -3 or d == -3 or e == -3 or f == -3 or g == -3 or h == -3:
        return -1
    else:
        return 0

def get_valid_moves(board=board):
    valid_moves = []
    for i in range(3):
        for j in range(3):
            if board[i][j] == 0:
                valid_moves.append((i,j))
    return valid_moves

def simulate_move(board, move, player):
    new_board = [row[:] for row in board]
    new_board[move[0]][move[1]] = player
    return new_board

def minimax(board1, player):
    global moves_simulated
    global moves_to_simulate
    global training
    global training_data
    global training_boards_completed
    print(moves_simulated)
    if training == True:
        moves_simulated+=1
    if moves_simulated == moves_to_simulate and training == True:
        return "done", None
    winner = check_win(board1)
    if winner != 0:
        return winner, None
    if not get_valid_moves(board1):
        return 0, None
    best_move = None
    if player == 1:
        max_eval = -float('inf')
        possibilities = []
        for move in get_valid_moves(board1):
            new_board = simulate_move(board1, move, player)
            eval, _ = minimax(new_board, -player)
            if eval == "done":
                return "done", None
            elif eval >= max_eval:
                max_eval = eval
                best_move = move
                if eval == max_eval:
                    possibilities.append(move)
                if training:
                    training_data[training_boards_completed] = new_board
                    #print(new_board)
            print(new_board)        
        if len(possibilities)>0:
            best_move = random.choice(possibilities)   
        return max_eval, best_move
    else:
        min_eval = float('inf')
        possibilities = []
        for move in get_valid_moves(board1):
            new_board = simulate_move(board1, move, player)
            eval, _ = minimax(new_board, -player)
            if eval == "done":
                return "done", None
            elif eval < min_eval:
                min_eval = eval
                best_move = move
                if eval == min_eval:
                    possibilities.append(move)
                if training:
                    training_data[training_boards_completed] = new_board
        if len(possibilities)>0:
            best_move = random.choice(possibilities)            
        return min_eval, best_move

training = True
for i in range(board_num):
    training_boards_completed = i
    moves_simulated = 0
    moves_to_simulate = random.randint(1,9)
    print(moves_to_simulate)
    minimax(training_data[i], random.choice((1,-1)))
    moves_to_simulate = 0
    print("Made board "+str(i+1))
print(training_data)    


def player_vs_minimax():
    running = True
    turn = random.choice([0, 1])
    while running == True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if turn % 2 == 1:
                    x,y = pygame.mouse.get_pos()    
                    if board[y//133][x//133] == 0:
                        turn += 1
                        #if turn % 2 == 0:                    
                        #    board[y//133][x//133] = -1
                        #    pygame.draw.circle(screen, (0,255,0), (x//133*133+66,y//133*133+66), 46, 5)
                        board[y//133][x//133] = 1
                        pygame.draw.line(screen, (255,0,0), (x//133*133+20,y//133*133+20), (x//133*133+113,y//133*133+113), 5)
                        pygame.draw.line(screen, (255,0,0), (x//133*133+20,y//133*133+113), (x//133*133+113,y//133*133+20), 5)
        if check_win() == 1:
            print("X wins!")
            break
        elif check_win() == -1:
            print("O wins!")
            break
        elif not get_valid_moves():
            print("It's a tie!")
            break
        if turn % 2 == 0:
            _, best_move = minimax(board, -1)
            board[best_move[0]][best_move[1]] = -1
            pygame.draw.circle(screen, (0,255,0), (best_move[1]*133+66,best_move[0]*133+66), 46, 5)
            turn += 1
        pygame.display.flip()
        if check_win() == 1:
            print("X wins!")
            break
        elif check_win() == -1:
            print("O wins!")
            break
        elif not get_valid_moves():
            print("It's a tie!")
            break

data = {
    "w1": w1,
    "b1": b1,
    "w2": w2,
    "b2": b2
}

with open("model.json", "w") as f:
    json.dump(data, f)