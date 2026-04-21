# full_auto_sokoban_gui.py
import sys, collections, numpy as np, heapq, tkinter as tk, time
from optparse import OptionParser

# ---------------- PriorityQueue ----------------
class PriorityQueue:
    def __init__(self):
        self.Heap = []
        self.Count = 0
    def push(self, item, priority):
        heapq.heappush(self.Heap, (priority, self.Count, item))
        self.Count += 1
    def pop(self):
        return heapq.heappop(self.Heap)[2]
    def isEmpty(self):
        return len(self.Heap) == 0

# ---------------- Game State ----------------
def transferToGameState(layout):
    layout = [x.replace('\n','') for x in layout]
    layout = [','.join(layout[i]) for i in range(len(layout))]
    layout = [x.split(',') for x in layout]
    maxColsNum = max(len(x) for x in layout)
    for irow in range(len(layout)):
        for icol in range(len(layout[irow])):
            c = layout[irow][icol]
            if c == ' ': layout[irow][icol] = 0
            elif c == '#': layout[irow][icol] = 1
            elif c == '&': layout[irow][icol] = 2
            elif c == 'B': layout[irow][icol] = 3
            elif c == '.': layout[irow][icol] = 4
            elif c == 'X': layout[irow][icol] = 5
        if len(layout[irow]) < maxColsNum:
            layout[irow].extend([1]*(maxColsNum-len(layout[irow])))
    return np.array(layout)

def PosOfPlayer(state): return tuple(np.argwhere(state==2)[0])
def PosOfBoxes(state): return tuple(tuple(x) for x in np.argwhere((state==3)|(state==5)))
def PosOfWalls(state): return tuple(tuple(x) for x in np.argwhere(state==1))
def PosOfGoals(state): return tuple(tuple(x) for x in np.argwhere((state==4)|(state==5)))
def isEndState(posBox): return sorted(posBox)==sorted(posGoals)

def isLegalAction(action,posPlayer,posBox):
    x,y=posPlayer
    if action[-1].isupper(): nx,ny=x+2*action[0],y+2*action[1]
    else: nx,ny=x+action[0],y+action[1]
    return (nx,ny) not in posBox+posWalls

def legalActions(posPlayer,posBox):
    allActions=[[-1,0,'u','U'],[1,0,'d','D'],[0,-1,'l','L'],[0,1,'r','R']]
    x,y=posPlayer
    legal=[]
    for act in allActions:
        nx,ny=x+act[0],y+act[1]
        if (nx,ny) in posBox: act.pop(2)
        else: act.pop(3)
        if isLegalAction(act,posPlayer,posBox): legal.append(act)
    return tuple(tuple(x) for x in legal)

def updateState(posPlayer,posBox,action):
    x,y=posPlayer
    newPos=[x+action[0],y+action[1]]
    posBox=[list(b) for b in posBox]
    if action[-1].isupper():
        posBox.remove(newPos)
        posBox.append([x+2*action[0],y+2*action[1]])
    return tuple(newPos),tuple(tuple(b) for b in posBox)

def isFailed(posBox):
    rotate=[[0,1,2,3,4,5,6,7,8],[2,5,8,1,4,7,0,3,6],[0,1,2,3,4,5,6,7,8][::-1],[2,5,8,1,4,7,0,3,6][::-1]]
    flip=[[2,1,0,5,4,3,8,7,6],[0,3,6,1,4,7,2,5,8],[2,1,0,5,4,3,8,7,6][::-1],[0,3,6,1,4,7,2,5,8][::-1]]
    patterns=rotate+flip
    for box in posBox:
        if box not in posGoals:
            board=[(box[0]-1,box[1]-1),(box[0]-1,box[1]),(box[0]-1,box[1]+1),(box[0],box[1]-1),(box[0],box[1]),(box[0],box[1]+1),(box[0]+1,box[1]-1),(box[0]+1,box[1]),(box[0]+1,box[1]+1)]
            for pat in patterns:
                nb=[board[i] for i in pat]
                if nb[1] in posWalls and nb[5] in posWalls: return True
                elif nb[1] in posBox and nb[2] in posWalls and nb[5] in posWalls: return True
                elif nb[1] in posBox and nb[2] in posWalls and nb[5] in posBox: return True
                elif nb[1] in posBox and nb[2] in posBox and nb[5] in posBox: return True
                elif nb[1] in posBox and nb[6] in posBox and nb[2] in posWalls and nb[3] in posWalls and nb[8] in posWalls: return True
    return False

# ---------------- Search Algorithms ----------------
def breadthFirstSearch():
    beginBox=PosOfBoxes(gameState)
    beginPlayer=PosOfPlayer(gameState)
    startState=(beginPlayer,beginBox)
    frontier=collections.deque([[startState]])
    actions=collections.deque([[0]])
    explored=set()
    while frontier:
        node=frontier.popleft(); node_act=actions.popleft()
        if isEndState(node[-1][-1]): return ''.join(node_act[1:])
        if node[-1] not in explored:
            explored.add(node[-1])
            for act in legalActions(node[-1][0],node[-1][1]):
                newP,newB=updateState(node[-1][0],node[-1][1],act)
                if isFailed(newB): continue
                frontier.append(node+[(newP,newB)]); actions.append(node_act+[act[-1]])

def depthFirstSearch():
    beginBox=PosOfBoxes(gameState); beginPlayer=PosOfPlayer(gameState)
    startState=(beginPlayer,beginBox); frontier=collections.deque([[startState]]); actions=[[0]]; explored=set()
    while frontier:
        node=frontier.pop(); node_act=actions.pop()
        if isEndState(node[-1][-1]): return ''.join(node_act[1:])
        if node[-1] not in explored:
            explored.add(node[-1])
            for act in legalActions(node[-1][0],node[-1][1]):
                newP,newB=updateState(node[-1][0],node[-1][1],act)
                if isFailed(newB): continue
                frontier.append(node+[(newP,newB)]); actions.append(node_act+[act[-1]])

def cost(actions): return len([x for x in actions if x.islower()])
def heuristic(posBox): return sum(abs(b[0]-g[0])+abs(b[1]-g[1]) for b,g in zip(posBox,posGoals))

def uniformCostSearch():
    beginBox=PosOfBoxes(gameState); beginPlayer=PosOfPlayer(gameState)
    start=(beginPlayer,beginBox)
    frontier=PriorityQueue(); actionsQ=PriorityQueue()
    frontier.push([start],0); actionsQ.push([0],0); explored=set()
    while not frontier.isEmpty():
        node=frontier.pop(); node_act=actionsQ.pop()
        if isEndState(node[-1][-1]): return ''.join(node_act[1:])
        if node[-1] not in explored:
            explored.add(node[-1]); Cost=cost(node_act[1:])
            for act in legalActions(node[-1][0],node[-1][1]):
                newP,newB=updateState(node[-1][0],node[-1][1],act)
                if isFailed(newB): continue
                frontier.push(node+[(newP,newB)],Cost); actionsQ.push(node_act+[act[-1]],Cost)

def aStarSearch():
    beginBox=PosOfBoxes(gameState); beginPlayer=PosOfPlayer(gameState)
    start=(beginPlayer,beginBox)
    frontier=PriorityQueue(); actionsQ=PriorityQueue()
    frontier.push([start],heuristic(start[1])); actionsQ.push([0],heuristic(start[1])); explored=set()
    while not frontier.isEmpty():
        node=frontier.pop(); node_act=actionsQ.pop()
        if isEndState(node[-1][-1]): return ''.join(node_act[1:])
        if node[-1] not in explored:
            explored.add(node[-1]); Cost=cost(node_act[1:])
            for act in legalActions(node[-1][0],node[-1][1]):
                newP,newB=updateState(node[-1][0],node[-1][1],act)
                if isFailed(newB): continue
                H=heuristic(newB)
                frontier.push(node+[(newP,newB)],Cost+H); actionsQ.push(node_act+[act[-1]],Cost+H)

# ---------------- GUI ----------------
CELL_SIZE=50
parser=OptionParser()
parser.add_option("-l","--level",dest="level",default="level1.txt")
parser.add_option("-m","--method",dest="method",default="bfs")
options,_=parser.parse_args(sys.argv[1:])
layout=open("sokobanLevels/"+options.level,"r").readlines()
gameState=transferToGameState(layout)
ROWS,COLS=gameState.shape
posWalls=PosOfWalls(gameState); posGoals=PosOfGoals(gameState)

root=tk.Tk(); root.title("Auto Sokoban"); canvas=tk.Canvas(root,width=COLS*CELL_SIZE,height=ROWS*CELL_SIZE); canvas.pack()
def draw_game(state):
    canvas.delete("all")
    for r in range(ROWS):
        for c in range(COLS):
            x1,y1=c*CELL_SIZE,r*CELL_SIZE; x2,y2=x1+CELL_SIZE,y1+CELL_SIZE
            val=state[r,c]
            if val==0: canvas.create_rectangle(x1,y1,x2,y2,fill="white")
            elif val==1: canvas.create_rectangle(x1,y1,x2,y2,fill="black")
            elif val==2: canvas.create_rectangle(x1,y1,x2,y2,fill="white"); canvas.create_oval(x1+10,y1+10,x2-10,y2-10,fill="blue")
            elif val==3: canvas.create_rectangle(x1,y1,x2,y2,fill="brown")
            elif val==4: canvas.create_rectangle(x1,y1,x2,y2,fill="yellow")
            elif val==5: canvas.create_rectangle(x1,y1,x2,y2,fill="green")
def get_player_pos(state): return tuple(np.argwhere(state==2)[0])
move_map={'U':(-1,0),'D':(1,0),'L':(0,-1),'R':(0,1),'u':(-1,0),'d':(1,0),'l':(0,-1),'r':(0,1)}

# ---------------- Solve & Auto Play ----------------
method=options.method.lower()
if method=='bfs': moves=breadthFirstSearch()
elif method=='dfs': moves=depthFirstSearch()
elif method=='ucs': moves=uniformCostSearch()
elif method=='astar': moves=aStarSearch()
else: raise ValueError("Invalid method.")

def play_moves(index=0):
    global gameState
    if index>=len(moves): return
    move=moves[index]
    dx,dy=move_map[move]
    px,py=get_player_pos(gameState)
    nx,ny=px+dx,py+dy
    if gameState[nx,ny] in [3,5]:
        bx,by=nx+dx,ny+dy
        gameState[bx,by]=3 if gameState[bx,by]!=4 else 5
        gameState[nx,ny]=2
    else: gameState[nx,ny]=2
    gameState[px,py]=0 if gameState[px,py]!=5 else 4
    draw_game(gameState)
    root.after(200,play_moves,index+1)

draw_game(gameState); root.after(1000,play_moves); root.mainloop()
