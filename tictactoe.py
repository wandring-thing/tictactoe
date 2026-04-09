import pygame
import random
import json


pygame.init()
screen =pygame.display.set_mode((400,400))
pygame.display.set_caption("Tic-tac-toe")
board = [[0,0,0],[0,0,0],[0,0,0]]
corner_moves = [(0,0),(0,2),(2,0),(2,2)]
turn = 0
pygame.draw.line(screen, (255,255,255), (133,0), (133,400), 5)
pygame.draw.line(screen, (255,255,255), (266,0), (266,400), 5)
pygame.draw.line(screen, (255,255,255), (0,133), (400,133), 5)
pygame.draw.line(screen, (255,255,255), (0,266), (400,266), 5)
pygame.display.flip()

boards_analyzed = 0
board_num = 10
training_data = []

for i in range(board_num*2):
    training_data.append([])
    for j in range(3):
        training_data[i].append([])
        for k in range(3):
            training_data[i][j].append(0)
training_answers = []
for i in range(board_num*2):
    training_answers.append([])
    for j in range(3):
        training_answers[i].append([])
        for k in range(3):
            training_answers[i][j].append(0)
training_data_players = []            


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

def about_to_win(board):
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
    if a == 2 or b == 2 or c == 2 or d == 2 or e == 2 or f == 2 or g == 2 or h == 2:
        return 1
    elif a == -2 or b == -2 or c == -2 or d == -2 or e == -2 or f == -2 or g == -2 or h == -2:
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

def minimax(board1, player, counter=0, is_root=True, analyzing=-1):
    global corner_moves
    global training_answers
    #print(board)
    #print(board1)
    #print(player)
    #print(counter)
    winner = check_win(board1)
    if winner != 0:
        return winner, None, counter
    if len(get_valid_moves(board1)) == 0: #if it's a tie
        #print("A tie")
        return 0, None, counter #meh
    if is_root and len(get_valid_moves(board1))== 9:
        return None, random.choice(corner_moves), None #if the bot is starting, just pick a corner instead of doing crazy computations

    if player == 1: #trying to maximize
        best_move = None
        current_best = -float('inf')
        possibilities = []
        valid_moves = get_valid_moves(board1)
        for move in valid_moves:
            new_board = simulate_move(board1, move, player)
            score, _, time = minimax(new_board, -player, counter+1, False)
            score_with_time = score*(1/time)
            #print("move:"+str(move)+", score:"+str(score_with_time))
            #score = -score
            if is_root == True:
                counter = 0
            if analyzing != -1 and is_root:
                training_answers[analyzing][move[0]][move[1]] = score_with_time    
            if score_with_time == current_best:
                possibilities.append([move,score_with_time])
            if score_with_time > current_best:
                current_best = score_with_time
                possibilities = [[move,score_with_time]]
        if len(possibilities)>1:
            best_move = random.choice(possibilities)[0]
        else:
            best_move = possibilities[0][0]
        return current_best, best_move, counter
    else: #trying to minimize
        best_move = None
        current_best = float('inf')
        possibilities = []
        valid_moves = get_valid_moves(board1)
        for move in valid_moves:
            new_board = simulate_move(board1, move, player)
            score, _, time = minimax(new_board, -player, counter+1, False)
            score_with_time = score*(1/time)
            #print("move:"+str(move)+", score:"+str(score_with_time))
            #score = -score
            if is_root == True:
                counter = 0
            if analyzing != -1 and is_root:
                training_answers[analyzing][move[0]][move[1]] = score_with_time    
            if score_with_time == current_best:
                possibilities.append([move,score_with_time])
            if score_with_time < current_best:
                current_best = score_with_time
                possibilities = [[move,score_with_time]]
        if len(possibilities)>1:
            best_move = random.choice(possibilities)[0]
        else:
            best_move = possibilities[0][0]
        return current_best, best_move, counter

def create_data():#creates a set of boards split between about to win and approaching a tie
    global turn
    global training_data
    global training_data_players
    global training_answers
    for i in range(board_num):#creates boards with minimax that are destined to be ties
        moves_to_simulate = random.randint(1,7)
        turn = 0
        current_player = random.choice((-1,1))
        game_running = True
        current_board = training_data[i]
        while game_running:
            _, best_move, u = minimax(current_board, current_player, 0, True)
            training_data[i][best_move[0]][best_move[1]] = current_player
            turn+=1
            current_player *= -1
            if turn == moves_to_simulate:
                game_running = False
            if check_win(current_board) != 0:#minimax should make this impossible, but it's worth checking
                print("game terminated because someone won")
                game_running = False    
        training_data_players.append(current_player)
    for c in range(board_num):#creates another set of boards with possible wins
        i = c+board_num #continuing where the last for loop left off
        running = True
        current_player = random.choice((-1,1))
        turn = 0
        while running:
            legal_moves = get_valid_moves(training_data[i])
            if legal_moves:
                chosen_move = random.choice(legal_moves)
                training_data[i][chosen_move[0]][chosen_move[1]] = current_player
                current_player *= -1
                turn +=1
            else:
                training_data[i] = [[0,0,0],[0,0,0],[0,0,0]]
            player_whos_gonna_win = about_to_win(training_data[i])
            if player_whos_gonna_win != 0:
                running = False
                if player_whos_gonna_win != current_player:
                    new_legal_moves = get_valid_moves(training_data[i])
                    if new_legal_moves:
                        extra_move = random.choice(new_legal_moves)#just gotta hope this doesn't block the win by chance
                        training_data[i][extra_move[0]][extra_move[1]] = current_player
                training_data_players.append(player_whos_gonna_win)
    for i in range(len(training_data)):   
        minimax(training_data[i],training_data_players[i],0,True,i)
        if training_data_players[i] == -1: #adjusts scores to be in terms of o if it's o's turn
            #print("adjusting scores")
            #print("before adjusting:"+str(training_answers[i]))
            for j in range(3):
                for k in range(3):
                    training_answers[i][j][k] *= -1
            #print("after adjusting:"+str(training_answers[i]))        
        print("Board "+str(i+1)+": "+str(training_data[i]))
        print("player: "+str(training_data_players[i]))
        print("scored board: "+str(training_answers[i]))

def format_data(data1, data2):
    formatted1 = []
    formatted2 = []
    for i in range(len(data1)):
        formatted1.append([])
        for j in range(3):
            for k in range(3):
                formatted1[i].append(data1[i][j][k])
    for i in range(len(data2)):
        formatted2.append([])
        for j in range(3):
            for k in range(3):
                formatted2[i].append(data2[i][j][k])
    return formatted1, formatted2            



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

def train_the_NN():
    global training_data
    global training_data_players
    global training_answers
    create_data()
    trainIn, trainOut = format_data(training_data, training_answers)
    print(trainIn)
    print(trainOut)
    


#player_vs_minimax()
#create_data()
train_the_NN()

data = {
    "w1": w1,
    "b1": b1,
    "w2": w2,
    "b2": b2
}

with open("model.json", "w") as f:
    json.dump(data, f)