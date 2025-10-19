import time
 # make sure you have your tone module

# ----- Constants -----
TILE_SIZE = 64
WIDTH = TILE_SIZE * 8
HEIGHT = TILE_SIZE * 8

tiles = ['path', 'wall']

# Maze 2D array
maze = [
    [1, 1, 1, 1, 1, 1, 1, 1],
    [1, 0, 1, 0, 1, 0, 0, 0],
    [0, 0, 0, 0, 1, 0, 1, 0],
    [0, 1, 1, 0, 1, 0, 1, 0],
    [0, 0, 1, 0, 1, 0, 1, 0],
    [1, 0, 0, 0, 0, 0, 0, 0],
    [1, 1, 1, 0, 1, 0, 0, 1],
    [1, 1, 1, 0, 0, 0, 1, 1]
]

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

witch1 = Actor("witch", anchor=(0,0), pos=(3*TILE_SIZE,3*TILE_SIZE))
witch2 = Actor("witch", anchor=(0,0), pos=(4*TILE_SIZE,5*TILE_SIZE))
witch3 = Actor("witch", anchor=(0,0), pos=(5*TILE_SIZE,3*TILE_SIZE))

treat1 = Actor("treat", anchor=(0,0), pos=(1*TILE_SIZE,4*TILE_SIZE))
treat2 = Actor("treat", anchor=(0,0), pos=(7*TILE_SIZE,4*TILE_SIZE))
treat3 = Actor("treat", anchor=(0,0), pos=(3*TILE_SIZE,7*TILE_SIZE))

goal = Actor("goal", anchor=(0,0), pos=(5*TILE_SIZE,1*TILE_SIZE))

# Lists for collision
witches = [witch1, witch2, witch3]
witches_pos = [(3,3),(5,4),(3,5)]
treats = [treat1, treat2, treat3]
treats_pos = [(4,1),(7,3),(4,7)]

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


