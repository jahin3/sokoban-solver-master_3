import numpy as np
import tkinter as tk

# ---------------- Game Configuration ----------------
CELL_SIZE = 50
layout_file = "sokobanLevels/level2.txt"  # level path

# ---------------- Load Level ----------------
def transferToGameState(layout):
    layout = [x.replace('\n','') for x in layout]
    layout = [','.join(layout[i]) for i in range(len(layout))]
    layout = [x.split(',') for x in layout]
    maxColsNum = max([len(x) for x in layout])
    for irow in range(len(layout)):
        for icol in range(len(layout[irow])):
            if layout[irow][icol] == ' ': layout[irow][icol] = 0
            elif layout[irow][icol] == '#': layout[irow][icol] = 1
            elif layout[irow][icol] == '&': layout[irow][icol] = 2
            elif layout[irow][icol] == 'B': layout[irow][icol] = 3
            elif layout[irow][icol] == '.': layout[irow][icol] = 4
            elif layout[irow][icol] == 'X': layout[irow][icol] = 5
        colsNum = len(layout[irow])
        if colsNum < maxColsNum:
            layout[irow].extend([1 for _ in range(maxColsNum-colsNum)])
    return np.array(layout)

# ---------------- Game State Helpers ----------------
def PosOfPlayer(state):
    return tuple(np.argwhere(state==2)[0])

def draw_game(state):
    canvas.delete("all")
    for r in range(ROWS):
        for c in range(COLS):
            x1, y1 = c*CELL_SIZE, r*CELL_SIZE
            x2, y2 = x1+CELL_SIZE, y1+CELL_SIZE
            if state[r,c]==1:
                canvas.create_rectangle(x1,y1,x2,y2,fill="black")
            elif state[r,c]==0:
                canvas.create_rectangle(x1,y1,x2,y2,fill="white")
            elif state[r,c]==2:
                canvas.create_rectangle(x1,y1,x2,y2,fill="white")
                canvas.create_oval(x1+10,y1+10,x2-10,y2-10,fill="blue")
            elif state[r,c]==3:
                canvas.create_rectangle(x1,y1,x2,y2,fill="brown")
            elif state[r,c]==4:
                canvas.create_rectangle(x1,y1,x2,y2,fill="yellow")
            elif state[r,c]==5:
                canvas.create_rectangle(x1,y1,x2,y2,fill="green")

def get_player_pos(state):
    return tuple(np.argwhere(state==2)[0])

# ---------------- Main ----------------
gameState = transferToGameState(open(layout_file,"r").readlines())
ROWS, COLS = gameState.shape

root = tk.Tk()
root.title("Auto Sokoban Visualizer")
canvas = tk.Canvas(root, width=COLS*CELL_SIZE, height=ROWS*CELL_SIZE)
canvas.pack()

# ---------------- Move Mapping ----------------
move_map = {
    'U': (-1,0), 'D': (1,0), 'L': (0,-1), 'R': (0,1),
    'u': (-1,0), 'd': (1,0), 'l': (0,-1), 'r': (0,1)
}

# ---------------- Solver Output (BFS Example) ----------------
# Replace this string with actual solver output
moves = "drruullDDDlddRrrruuulDlllddrrURDDrrruulluurDLuuurrddD"

def play_moves(index=0):
    global gameState
    if index >= len(moves):
        return
    move = moves[index]
    dx, dy = move_map[move]
    px, py = get_player_pos(gameState)
    nx, ny = px + dx, py + dy
    
    # Check for box push
    if gameState[nx, ny] in [3,5]:
        bx, by = nx + dx, ny + dy
        gameState[bx, by] = 3 if gameState[bx, by] != 4 else 5
        gameState[nx, ny] = 2
    else:
        gameState[nx, ny] = 2
    
    # Clear old player position
    gameState[px, py] = 0 if gameState[px, py] != 5 else 4
    
    draw_game(gameState)
    root.after(300, play_moves, index+1)  # delay 300ms between moves

draw_game(gameState)
root.after(1000, play_moves)
root.mainloop()
