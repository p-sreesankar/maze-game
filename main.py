import time
 # make sure you have your tone module

# ----- Constants -----
TILE_SIZE = 64
WIDTH = TILE_SIZE * 8
HEIGHT = TILE_SIZE * 8

tiles = ['path', 'wall']

# Maze 2D array
maze = [
    [1, 1, 1, 1, 1, 0, 1, 1],
    [1, 0, 1, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 0],
    [0, 1, 1, 0, 1, 0, 1, 0],
    [0, 0, 1, 0, 1, 0, 1, 0],
    [1, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 0, 1, 0, 0, 1],
    [1, 1, 1, 0, 0, 0, 1, 1]
]

# Lists for collision detection
witches_pos = [(1,3),(7,3),(7,5),(6,6)]
treats_pos = [(4,7),(3,0),(5,1),(2,2),(2,3),(3,3),(5,3),(5,5),(5,6),(4,7),(2,7),(4,5),(3,5),(3,5),(2,5),(1,5)]

# ----- Audio -----
move_audio = tone.create('C5', 0.2)

def treat_audio_play():
    notes = ['C5', 'E5', 'G5']
    for i, n in enumerate(notes):
        clock.schedule(lambda n=n: tone.create(n, 0.2).play(), i * 0.2)

def goal_audio_play():
    notes = ['E5', 'G5', 'C6']
    for i, n in enumerate(notes):
        clock.schedule(lambda n=n: tone.create(n, 0.3).play(), i * 0.25)

def witch_audio_play():
    notes = ['E4', 'G4']
    for i, n in enumerate(notes):
        clock.schedule(lambda n=n: tone.create(n, 0.2).play(), i * 0.2)

# ----- Sprites -----
player = Actor("dog", anchor=(0,0), pos=(1*TILE_SIZE,1*TILE_SIZE))

witches = []
for row, col in witches_pos:
    witches.append(Actor("witch", anchor=(0,0), pos=(col*TILE_SIZE, row*TILE_SIZE)))


treats = []
for row, col in treats_pos:
    treats.append(Actor("treat", anchor=(0,0), pos=(col*TILE_SIZE, row*TILE_SIZE)))

goal = Actor("goal", anchor=(0,0), pos=(5*TILE_SIZE,0*TILE_SIZE))

goal_reached = False

# ----- Drawing -----
def draw():
    screen.clear()
    for row in range(len(maze)):
        for col in range(len(maze[row])):
            x = col * TILE_SIZE
            y = row * TILE_SIZE
            tile_name = tiles[maze[row][col]]
            screen.blit(tile_name, (x, y))

    for witch in witches:
        witch.draw()

    for treat in treats:
        # Only draw treats that haven't been collected
        if treat.pos != (-100,-100):
            treat.draw()

    player.draw()

    # Draw goal on top if reached
    goal.draw()

# ----- Movement & Collisions -----
def on_key_down(key):
    global goal_reached

    row = int(player.y / TILE_SIZE)
    col = int(player.x / TILE_SIZE)
    new_row, new_col = row, col

    if key == keys.UP:
        new_row -= 1
    elif key == keys.DOWN:
        new_row += 1
    elif key == keys.LEFT:
        new_col -= 1
    elif key == keys.RIGHT:
        new_col += 1

    # Check bounds
    if not (0 <= new_row < 8 and 0 <= new_col < 8):
        return

    current_tile = tiles[maze[new_row][new_col]]

    if current_tile != 'path':
        return  # cannot move into walls

    # Check witches
    for r, c in witches_pos:
        if (new_row, new_col) == (r, c):
            print("You died")
            witch_audio_play()
            return

    # Check treats
    for i, (r, c) in enumerate(treats_pos):
        if (new_row, new_col) == (r, c):
            print("Treat collected!")
            treat_audio_play()
            treats[i].pos = (-100, -100)
            treats_pos[i] = (-1, -1)

    # Check goal
    goal_row = int(goal.y / TILE_SIZE)
    goal_col = int(goal.x / TILE_SIZE)
    if (new_row, new_col) == (goal_row, goal_col):
        print("Goal reached!")
        goal_audio_play()
        goal_reached = True

    # Animate player
    x = new_col * TILE_SIZE
    y = new_row * TILE_SIZE
    animate(player, duration=0.1, pos=(x, y), tween='accel_decel')
    move_audio.play()


