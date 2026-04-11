import pygame
import random
import json
import math
import numpy
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors





board = [[0,0,0],[0,0,0],[0,0,0]]
corner_moves = [(0,0),(0,2),(2,0),(2,2)]
turn = 0
boards_analyzed = 0
board_num = 10
minimax_boards = board_num * 2  
about_win_boards = board_num     
total_boards = minimax_boards + about_win_boards
training_data = []
learning_rate = 0.001

for i in range(total_boards):
    training_data.append([])
    for j in range(3):
        training_data[i].append([])
        for k in range(3):
            training_data[i][j].append(0)
training_answers = []
for i in range(total_boards):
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

#for thing in w1:
#    thing = random.random()*4-2
#for thing in w2:
#    thing = random.random()*4-2
#for thing in b1:
#    thing = random.random()*4-2
#for thing in b2:
#    thing = random.random()*4-2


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
        #print(board)
        return 1
    elif a == -3 or b == -3 or c == -3 or d == -3 or e == -3 or f == -3 or g == -3 or h == -3:
        #print(board)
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
                if score_with_time >= 0:
                    training_answers[analyzing][move[0]][move[1]] = score#score_with_time*2 
                if score_with_time < 0:
                    training_answers[analyzing][move[0]][move[1]] = score#score_with_time*4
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
                if score_with_time <= 0:
                    training_answers[analyzing][move[0]][move[1]] = score#score_with_time*2 
                if score_with_time > 0:
                    training_answers[analyzing][move[0]][move[1]] = score#score_with_time*4  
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
    for i in range(minimax_boards):#creates boards with minimax that are destined to be ties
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
    for c in range(about_win_boards):#creates another set of boards with possible wins
        i = c + minimax_boards #continuing where the last for loop left off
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
        if training_data_players[i] == -1: #adjusts scores to be to be in terms of o if it's o's turn
            #print("adjusting scores")
            #print("before adjusting:"+str(training_answers[i]))
            for j in range(3):
                for k in range(3):
                    training_answers[i][j][k] *= -1
                    training_data_players[i] = 1
            #print("after adjusting:"+str(training_answers[i]))        
        #print("Board "+str(i+1)+": "+str(training_data[i]))
        #print("player: "+str(training_data_players[i]))
        #print("scored board: "+str(training_answers[i]))
    print("data created")    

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
                # Scale targets from [-1, 1] to [0, 1]
                scaled_target = (data2[i][j][k] + 1) / 2
                formatted2[i].append(scaled_target)
    return formatted1, formatted2            

def format_data_linear(data1, data2):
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
                # Scale targets from [-1, 1] to [0, 1]
                scaled_target = data2[i][j][k] #(not scaled)
                formatted2[i].append(scaled_target)
    return formatted1, formatted2            

def reset_data():
    global training_data
    global training_answers
    global training_data_players
    global boards_analyzed
    global turn
    boards_analyzed = 0
    turn = 0
    training_data_players = []
    training_data = []
    training_answers = []
    for i in range(total_boards):
        training_data.append([])
        for j in range(3):
            training_data[i].append([])
            for k in range(3):
                training_data[i][j].append(0)
    for i in range(total_boards):
        training_answers.append([])
        for j in range(3):
            training_answers[i].append([])
            for k in range(3):
                training_answers[i][j].append(0)

def player_vs_minimax():
    pygame.init()
    screen =pygame.display.set_mode((400,400))
    pygame.display.set_caption("Tic-tac-toe")
    pygame.draw.line(screen, (255,255,255), (133,0), (133,400), 5)
    pygame.draw.line(screen, (255,255,255), (266,0), (266,400), 5)
    pygame.draw.line(screen, (255,255,255), (0,133), (400,133), 5)
    pygame.draw.line(screen, (255,255,255), (0,266), (400,266), 5)
    pygame.display.flip()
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

def NN_best_move(analysis):
    reformatted_board = [[0,0,0],[0,0,0],[0,0,0]]
    for i in range(len(analysis[0])):
        print(analysis[0][i])
        rescaled_analysis = analysis[0][i]#(analysis[0][i]*2)-1
        if i < 3:
            reformatted_board[0][i] = rescaled_analysis
        if i > 2 and i < 6:
            reformatted_board[1][i-3] = rescaled_analysis
        if i > 5:
            reformatted_board[2][i-6] = rescaled_analysis
    print(reformatted_board)
    legal_moves = get_valid_moves(board)
    current_best = -float(100)
    best_move = None
    for i in range(3):
        for j in range(3):
            if reformatted_board[i][j] > current_best and (i,j) in legal_moves:
                current_best = reformatted_board[i][j]
                best_move = (i,j)
    return best_move            

def player_vs_NN():
    pygame.init()
    screen =pygame.display.set_mode((400,400))
    pygame.display.set_caption("Tic-tac-toe")
    pygame.draw.line(screen, (255,255,255), (133,0), (133,400), 5)
    pygame.draw.line(screen, (255,255,255), (266,0), (266,400), 5)
    pygame.draw.line(screen, (255,255,255), (0,133), (400,133), 5)
    pygame.draw.line(screen, (255,255,255), (0,266), (400,266), 5)
    pygame.display.flip()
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
                        board[y//133][x//133] = -1
                        pygame.draw.line(screen, (255,0,0), (x//133*133+20,y//133*133+20), (x//133*133+113,y//133*133+113), 5)
                        pygame.draw.line(screen, (255,0,0), (x//133*133+20,y//133*133+113), (x//133*133+113,y//133*133+20), 5)
        if check_win(board) == 1:
            print("X wins!")
            break
        elif check_win(board) == -1:
            print("O wins!")
            break
        elif not get_valid_moves():
            print("It's a tie!")
            break
        if turn % 2 == 0:
            formatted_board = []
            for i in range(3):
                for j in range(3):
                    formatted_board.append(board[i][j])
            NN_analysis,a,b,c,d = NN_forward_pass_linear([formatted_board])
            best_move = NN_best_move(NN_analysis)
            #_, best_move, u = minimax(board, -1)
            board[best_move[0]][best_move[1]] = 1
            pygame.draw.circle(screen, (0,255,0), (best_move[1]*133+66,best_move[0]*133+66), 46, 5)
            turn += 1
        pygame.display.flip()
        if check_win(board) == 1:
            print("X wins!")
            break
        elif check_win(board) == -1:
            print("O wins!")
            break
        elif not get_valid_moves():
            print("It's a tie!")
            break

def sigmoid(x):
    return 1/(1+math.exp(-x))

def sigmoid_deriv(x):
    return sigmoid(x)*(1-sigmoid(x))

def NN_forward_pass(input):
    outputs = []
    h_pre_acts = []
    h_acts = []
    o_pre_acts = []
    o_acts = []
    for sim_board in input:
        h_layer_pre_activation = [0,0,0,0,0, 0,0,0,0,0, 0,0,0,0,0]
        h_layer_activation = [0,0,0,0,0, 0,0,0,0,0, 0,0,0,0,0]
        o_layer_pre_activation = [0,0,0,0,0, 0,0,0,0]
        o_layer_activation = [0,0,0,0,0, 0,0,0,0]
        for i in range(15):
            for j in range(9):
                h_layer_pre_activation[i] += float(sim_board[j])*w1[i][j]
            h_layer_pre_activation[i] += b1[i]
        for i in range(15):
            h_layer_activation[i] = sigmoid(h_layer_pre_activation[i])
        for i in range(9):
            for j in range(15):
                o_layer_pre_activation[i] += h_layer_activation[j]*w2[i][j]
            o_layer_pre_activation[i] += b2[i]
        for i in range(9):
            o_layer_activation[i] = sigmoid(o_layer_pre_activation[i])
        outputs.append(o_layer_activation)
        h_pre_acts.append(h_layer_pre_activation)
        h_acts.append(h_layer_activation)
        o_pre_acts.append(o_layer_pre_activation)
        o_acts.append(o_layer_activation)
    return outputs, h_pre_acts, h_acts, o_pre_acts, o_acts

def NN_forward_pass_linear(input):
    outputs = []
    h_pre_acts = []
    h_acts = []
    o_pre_acts = []
    o_acts = []
    for sim_board in input:
        h_layer_pre_activation = [0,0,0,0,0, 0,0,0,0,0, 0,0,0,0,0]
        h_layer_activation = [0,0,0,0,0, 0,0,0,0,0, 0,0,0,0,0]
        o_layer_pre_activation = [0,0,0,0,0, 0,0,0,0]
        o_layer_activation = [0,0,0,0,0, 0,0,0,0]
        for i in range(15):
            for j in range(9):
                h_layer_pre_activation[i] += float(sim_board[j])*w1[i][j]
            h_layer_pre_activation[i] += b1[i]
        for i in range(15):
            h_layer_activation[i] = sigmoid(h_layer_pre_activation[i])
        for i in range(9):
            for j in range(15):
                o_layer_pre_activation[i] += h_layer_activation[j]*w2[i][j]
            o_layer_pre_activation[i] += b2[i]
        for i in range(9):
            o_layer_activation[i] = o_layer_pre_activation[i]
        outputs.append(o_layer_activation)
        h_pre_acts.append(h_layer_pre_activation)
        h_acts.append(h_layer_activation)
        o_pre_acts.append(o_layer_pre_activation)
        o_acts.append(o_layer_activation)
    return outputs, h_pre_acts, h_acts, o_pre_acts, o_acts

def calculate_loss_deriv(predicted, actual):
    #takes in the predicted and actual outputs for every board and calculates the MSE loss derivative
    losses = []
    for i in range(len(predicted)):#board_num (20)
        losses.append([])
        for j in range(9):
            loss_deriv = 2 * (float(predicted[i][j]) - float(actual[i][j]))  # MSE derivative
            losses[i].append(loss_deriv)
    return losses

def NN_backpropogate(loss, input, hp, ha, op, oa):
    global w1
    global w2
    global b1
    global b2
    global learning_rate
    batch_dL_dw1 = numpy.zeros_like(w1)
    batch_dL_db1 = numpy.zeros_like(b1)
    batch_dL_dw2 = numpy.zeros_like(w2)
    batch_dL_db2 = numpy.zeros_like(b2)
    w2_n = numpy.array(w2)
    w2_T = w2_n.T #transposed matrix of weights, since we're going backwards
    batch_size = len(loss)
    for i in range(batch_size):
        dL_dop = []
        for j in range(9):
            dL_dop.append(loss[i][j]*sigmoid_deriv(op[i][j])) #9 vector
        ha_n=numpy.array(ha[i]) #15 vector
        hp_n=numpy.array(hp[i])
        dL_dop_n=numpy.array(dL_dop)
        dL_dw2 = numpy.outer(dL_dop_n, ha_n) #9x15 matrix
        dL_db2 = dL_dop_n
        dL_dha = w2_T @ dL_dop_n
        hp_sig_deriv = []
        for i in range(15):
            hp_sig_deriv.append(sigmoid_deriv(hp_n[i]))
        hp_sig_deriv_n = numpy.array(hp_sig_deriv)
        dL_dhp = dL_dha*hp_sig_deriv_n
        dL_dw1 = numpy.outer(dL_dhp,numpy.array(input[i]))
        dL_db1 = dL_dhp
        batch_dL_dw1 += dL_dw1
        batch_dL_db1 += dL_db1
        batch_dL_dw2 += dL_dw2
        batch_dL_db2 += dL_db2
    avg_dL_dw1 = batch_dL_dw1/batch_size
    avg_dL_db1 = batch_dL_db1/batch_size
    avg_dL_dw2 = batch_dL_dw2/batch_size
    avg_dL_db2 = batch_dL_db2/batch_size
    w1 = numpy.array(w1) - learning_rate*avg_dL_dw1
    b1 = numpy.array(b1) - learning_rate*avg_dL_db1
    w2 = numpy.array(w2) - learning_rate*avg_dL_dw2
    b2 = numpy.array(b2) - learning_rate*avg_dL_db2

def NN_backpropogate_linear(loss, input, hp, ha, op, oa):
    global w1
    global w2
    global b1
    global b2
    global learning_rate
    batch_dL_dw1 = numpy.zeros_like(w1)
    batch_dL_db1 = numpy.zeros_like(b1)
    batch_dL_dw2 = numpy.zeros_like(w2)
    batch_dL_db2 = numpy.zeros_like(b2)
    w2_n = numpy.array(w2)
    w2_T = w2_n.T #transposed matrix of weights, since we're going backwards
    batch_size = len(loss)
    for i in range(batch_size):
        dL_dop = []
        for j in range(9):
            dL_dop.append(loss[i][j])#*sigmoid_deriv(op[i][j])) #9 vector
        ha_n=numpy.array(ha[i]) #15 vector
        hp_n=numpy.array(hp[i])
        dL_dop_n=numpy.array(dL_dop)
        dL_dw2 = numpy.outer(dL_dop_n, ha_n) #9x15 matrix
        dL_db2 = dL_dop_n
        dL_dha = w2_T @ dL_dop_n
        hp_sig_deriv = []
        for i in range(15):
            hp_sig_deriv.append(sigmoid_deriv(hp_n[i]))
        hp_sig_deriv_n = numpy.array(hp_sig_deriv)
        dL_dhp = dL_dha*hp_sig_deriv_n
        dL_dw1 = numpy.outer(dL_dhp,numpy.array(input[i]))
        dL_db1 = dL_dhp
        batch_dL_dw1 += dL_dw1
        batch_dL_db1 += dL_db1
        batch_dL_dw2 += dL_dw2
        batch_dL_db2 += dL_db2
    avg_dL_dw1 = batch_dL_dw1/batch_size
    avg_dL_db1 = batch_dL_db1/batch_size
    avg_dL_dw2 = batch_dL_dw2/batch_size
    avg_dL_db2 = batch_dL_db2/batch_size
    w1 = numpy.array(w1) - learning_rate*avg_dL_dw1
    b1 = numpy.array(b1) - learning_rate*avg_dL_db1
    w2 = numpy.array(w2) - learning_rate*avg_dL_dw2
    b2 = numpy.array(b2) - learning_rate*avg_dL_db2

def train_the_NN():#set to linear right now
    global training_data
    global training_data_players
    global training_answers
    trainIn, trainOut = format_data_linear(training_data, training_answers)
    #Forward pass
    output, hp, ha, op, oa = NN_forward_pass_linear(trainIn)
    loss = calculate_loss_deriv(output, trainOut)#this loss is predicted-actual (dL/do) since that's what backprop uses
    NN_backpropogate_linear(loss, trainIn, hp, ha, op, oa)
    avg_loss = 0
    for l in loss:
        for i in range(9):
            avg_loss += (0.5*(-l[i]))**2
    avg_loss /= (9*len(loss))
    print("NN loss: "+str(avg_loss))
    #reset_data()

def rigorous_training(datasets, epochs):
    for i in range(datasets):
        create_data()
        for epoch in range(epochs):
            train_the_NN()
        reset_data()
        print("Training set "+str(i+1)+" complete")    

def show_weight_maps():
    pygame.init()
    screen =pygame.display.set_mode((800,800))
    pygame.display.set_caption("Tic-tac-toe weight maps")
    for i in range(15):

        for j in range(9):
            intensity = int((w1[i][j]+15)/35*255) # Scale weight to [0, 255]
            print("weight "+str(i)+","+str(j)+": "+str(w1[i][j])+", intensity: "+str(intensity))
            if j < 3:
                if w1[i][j] < 0:
                    pygame.draw.rect(screen, (0,intensity,intensity), ((j+(i%3)*3)*80,i*80,80,80))
                else:
                    pygame.draw.rect(screen, (intensity,intensity,0), ((j+(i%3)*3)*80,i*80,80,80))
            elif j < 6:
                if intensity < 128:
                    pygame.draw.rect(screen, (0,intensity,intensity), (((j+(i%3)*3)-3)*80,(i+1)*80,80,80))
                else:
                    pygame.draw.rect(screen, (intensity,intensity,0), (((j+(i%3)*3)-3)*80,(i+1)*80,80,80))     
            elif j < 9:
                if intensity < 128:
                    pygame.draw.rect(screen, (0,intensity,intensity), (((j+(i%3)*3)-6)*80,(i+2)*80,80,80))
                else:
                    pygame.draw.rect(screen, (intensity,intensity,0), (((j+(i%3)*3)-6)*80,(i+2)*80,80,80))




    pygame.display.flip()
    running = True
    while running == True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

#rigorous_training(50, 800)
player_vs_NN()
#show_weight_maps()

if isinstance(w1, numpy.ndarray):
    data = {
        "w1": w1.tolist(),
        "b1": b1.tolist(),
        "w2": w2.tolist(),
        "b2": b2.tolist()
    }
else:
    data = {
        "w1": w1,
        "b1": b1,
        "w2": w2,
        "b2": b2
    }

with open("model.json", "w") as f:
    json.dump(data, f)