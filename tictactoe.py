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
analyzing = False
boards_analyzed = 0
board_num = 10
training_data = []
moves_to_simulate = 0
for i in range(board_num):
    training_data.append([])
    for j in range(3):
        training_data[i].append([])
        for k in range(3):
            training_data[i][j].append(0)
training_answers = []
for i in range(board_num):
    training_answers.append([])
    for j in range(3):
        training_answers[i].append([])
        for k in range(3):
            training_answers[i][j].append(0)
training_data_players = []            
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

def minimax(board1, player, counter=0, is_root=True):
    print(board)
    print(board1)
    print(player)
    print(counter)
    winner = check_win(board1)
    if winner == -player: #if the last players move led to them winning
        print("^A scenario where minimax (-1) wins")
        return -1, None, counter #that's good for the last player
    elif winner == player: #if the next player won
        print("^A scenario where player (1) wins")
        return 1, None, counter #that's bad for the last player
    if len(get_valid_moves(board1)) == 0: #if it's a tie
        print("A tie")
        return 0, None, counter #meh

    best_move = None
    current_best = -float('inf')#condensing the min/max thing into one line
    possibilities = []
    valid_moves = get_valid_moves(board1)
    for move in valid_moves:
        new_board = simulate_move(board1, move, player)
        eval, _, u = minimax(new_board, -player, counter+1, False)
        print("move:"+str(move)+", eval:"+str(eval))
        #eval = -eval
        if is_root == True:
            counter = 0
        if eval == current_best:
            possibilities.append([move,u])
        if eval > current_best:
            current_best = eval
            possibilities = [[move,u]]
    current_fastest = [0, float('inf')]
    print(possibilities)
    for possibility in possibilities:
        print(possibility[1])
        if possibility[1] < current_fastest[1]:
            current_fastest = possibility        
    best_move = current_fastest[0]
    return current_best, best_move, counter

def create_data():
    training = True
    for i in range(board_num):
        training_boards_completed = i
        moves_simulated = 0
        moves_to_simulate = random.randint(1,9)
        print(moves_to_simulate)
        minimax(training_data[i], random.choice((1,-1)))
        moves_to_simulate = 0
        print("Made board "+str(i+1))
    training = False
    print(training_data)

    analyzing = True
    for sample in training_data:
        o_number = 0
        x_number = 0
        for row in sample:
            x_number += row.count(1)
            o_number += row.count(-1)
        if o_number > x_number:
            sample_player = 1
        elif o_number < x_number:
            sample_player = -1
        else:
            sample_player = random.choice((-1,1))
        training_data_players.append(sample_player)        
        minimax(sample, sample_player, sample_player, True)
        boards_analyzed += 1
    for i in range(board_num):    
        print(training_data_players[i])
        print(training_data[i])
        print(training_answers[i])    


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
            _, best_move, u = minimax(board, -1)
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

player_vs_minimax()

data = {
    "w1": w1,
    "b1": b1,
    "w2": w2,
    "b2": b2
}

with open("model.json", "w") as f:
    json.dump(data, f)