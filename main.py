"""
Reinforcement Learning Maze Game - Educational Demo
====================================================
A kid-friendly demonstration of how AI learns through experience.

Author: Educational AI Demo
Purpose: Teaching children about reinforcement learning concepts
"""

import time
import random
import numpy as np

# =============================================================================
# GAME CONFIGURATION
# =============================================================================

# Display settings
TILE_SIZE = 64
WIDTH = TILE_SIZE * 8
HEIGHT = TILE_SIZE * 8
tiles = ['path', 'wall']

# Maze layout (0 = path, 1 = wall)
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

# Game elements positions
WITCHES_POSITIONS = [(1, 3), (7, 3), (7, 5), (6, 6)]
TREATS_POSITIONS = [
    (4, 7), (3, 0), (5, 1), (2, 2), (2, 3), (3, 3), 
    (5, 3), (5, 5), (5, 6), (4, 7), (2, 7), (4, 5), 
    (3, 5), (2, 5), (1, 5)
]
GOAL_POSITION = (0, 5)
START_POSITION = (1, 1)

# =============================================================================
# REINFORCEMENT LEARNING CONFIGURATION
# =============================================================================

# Learning parameters (optimized for quick learning from few examples)
LEARNING_RATE = 0.3          # How much to update from each experience
DISCOUNT_FACTOR = 0.9        # How much to value future rewards
EPSILON_START = 0.3          # Start with some exploration
EPSILON_DECAY = 0.95         # Reduce exploration over time
EPSILON_MIN = 0.05           # Minimum exploration rate

# Reward structure (designed to teach good behavior)
SCORE_TREAT = 10             # Points for collecting treats
SCORE_GOAL = 100             # Points for reaching the goal
SCORE_WITCH = -50            # Penalty for hitting witches
REWARD_STEP = -0.5           # Small penalty to encourage efficiency
REWARD_WALL = -2             # Penalty for trying to go through walls

# Action space
ACTIONS = {
    'UP': (-1, 0),
    'DOWN': (1, 0),
    'LEFT': (0, -1),
    'RIGHT': (0, 1)
}

# =============================================================================
# AI AGENT - THE BRAIN THAT LEARNS
# =============================================================================

class LearningAgent:
    """
    The AI brain that learns from experience.
    Uses Q-Learning: remembers which actions lead to good outcomes.
    """
    
    def __init__(self):
        self.q_table = {}           # Memory of what it has learned
        self.epsilon = EPSILON_START # How often to try new things
        self.training_episodes = 0   # Count of practice runs
        
    def _get_state_key(self, row, col, treats_collected):
        """
        Creates a unique identifier for the current situation.
        The agent remembers: where am I, and what treats have I collected?
        """
        return (row, col, tuple(sorted(treats_collected)))
    
    def _get_q_value(self, state, action):
        """
        Retrieves the 'quality' score for taking an action in a state.
        Higher scores mean the agent thinks it's a good action.
        """
        if state not in self.q_table:
            # If we haven't been here before, assume all actions are equally unknown
            self.q_table[state] = {action: 0.0 for action in ACTIONS.keys()}
        return self.q_table[state][action]
    
    def choose_action(self, state, is_demo=False):
        """
        Decides what action to take.
        - During learning: Sometimes tries random actions (exploration)
        - During demo: Always picks the best known action (exploitation)
        """
        # Pick the best action we know
        action_values = {action: self._get_q_value(state, action) 
                       for action in ACTIONS.keys()}
        best_value = max(action_values.values())
        best_actions = [action for action, value in action_values.items() 
                      if value == best_value]
        
        # During demo: ONLY use learned knowledge, no exploration
        if is_demo:
            return random.choice(best_actions)
        
        # During training: Sometimes explore (try random actions)
        if random.random() < self.epsilon:
            return random.choice(list(ACTIONS.keys()))
        else:
            return random.choice(best_actions)
    
    def learn(self, state, action, reward, next_state):
        """
        Updates the agent's knowledge based on experience.
        This is where the learning happens!
        
        The formula: New knowledge = Old knowledge + Learning rate * (Reality - Old knowledge)
        """
        current_q = self._get_q_value(state, action)
        
        # What's the best we can do from the next state?
        max_next_q = max(self._get_q_value(next_state, a) for a in ACTIONS.keys())
        
        # Update our knowledge (Q-learning formula)
        target_q = reward + DISCOUNT_FACTOR * max_next_q
        new_q = current_q + LEARNING_RATE * (target_q - current_q)
        
        # Store the updated knowledge
        if state not in self.q_table:
            self.q_table[state] = {a: 0.0 for a in ACTIONS.keys()}
        self.q_table[state][action] = new_q
    
    def reduce_exploration(self):
        """
        Over time, the agent explores less and uses what it learned more.
        """
        self.epsilon = max(EPSILON_MIN, self.epsilon * EPSILON_DECAY)
    
    def record_episode(self):
        """Track how many times the agent has practiced."""
        self.training_episodes += 1
    
    def get_statistics(self):
        """Returns useful information about the agent's learning."""
        return {
            'episodes': self.training_episodes,
            'states_learned': len(self.q_table),
            'exploration_rate': self.epsilon
        }

# =============================================================================
# GAME ENVIRONMENT - THE WORLD THE AGENT EXPLORES
# =============================================================================

class MazeEnvironment:
    """
    Represents the game world. Handles movement, scoring, and game rules.
    """
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Start a new game episode."""
        self.player_row, self.player_col = START_POSITION
        self.treats_collected = []
        self.treats_remaining = set(range(len(TREATS_POSITIONS)))
        self.is_finished = False
        self.score = 0
        self.step_count = 0
        return self._get_state()
    
    def _get_state(self):
        """Get the current state as the agent sees it."""
        return (self.player_row, self.player_col, tuple(sorted(self.treats_collected)))
    
    def _is_valid_position(self, row, col):
        """Check if a position is within bounds and not a wall."""
        if not (0 <= row < 8 and 0 <= col < 8):
            return False
        return tiles[maze[row][col]] == 'path'
    
    def execute_action(self, action):
        """
        Execute an action and return the results.
        Returns: (new_state, reward, is_finished, event)
        """
        if self.is_finished:
            return self._get_state(), 0, True, 'already_finished'
        
        # Calculate new position
        delta_row, delta_col = ACTIONS[action]
        new_row = self.player_row + delta_row
        new_col = self.player_col + delta_col
        
        # Initialize reward
        reward = REWARD_STEP
        event = 'move'
        
        # Check if move is valid
        if not self._is_valid_position(new_row, new_col):
            return self._get_state(), REWARD_WALL, False, 'wall'
        
        # Move player
        self.player_row = new_row
        self.player_col = new_col
        self.step_count += 1
        
        # Check for witch collision
        for witch_row, witch_col in WITCHES_POSITIONS:
            if (new_row, new_col) == (witch_row, witch_col):
                self.is_finished = True
                self.score += SCORE_WITCH
                return self._get_state(), SCORE_WITCH, True, 'witch'
        
        # Check for treat collection
        for idx, (treat_row, treat_col) in enumerate(TREATS_POSITIONS):
            if (new_row, new_col) == (treat_row, treat_col) and idx in self.treats_remaining:
                self.treats_collected.append(idx)
                self.treats_remaining.remove(idx)
                self.score += SCORE_TREAT
                reward += SCORE_TREAT
                event = 'treat'
                break
        
        # Check for goal
        goal_row, goal_col = GOAL_POSITION
        if (new_row, new_col) == (goal_row, goal_col):
            self.is_finished = True
            self.score += SCORE_GOAL
            reward += SCORE_GOAL
            event = 'goal'
        
        return self._get_state(), reward, self.is_finished, event

# =============================================================================
# GAME MODES
# =============================================================================

class GameMode:
    """Enumeration of available game modes."""
    MENU = 'menu'
    HUMAN_TEACHING = 'human_teaching'
    AI_LEARNING = 'ai_learning'
    AI_DEMONSTRATION = 'ai_demonstration'

# =============================================================================
# AUDIO SYSTEM
# =============================================================================

class AudioManager:
    """Handles all game sound effects."""
    
    def __init__(self):
        self.move_sound = None
        self._initialize_sounds()
    
    def _initialize_sounds(self):
        """Initialize sound effects if tone module is available."""
        try:
            self.move_sound = tone.create('C5', 0.2)
        except:
            pass
    
    def play_move(self):
        """Play movement sound."""
        if self.move_sound:
            self.move_sound.play()
    
    def play_treat(self):
        """Play treat collection sound."""
        try:
            notes = ['C5', 'E5', 'G5']
            for i, note in enumerate(notes):
                clock.schedule(lambda n=note: tone.create(n, 0.2).play(), i * 0.2)
        except:
            pass
    
    def play_goal(self):
        """Play goal reached sound."""
        try:
            notes = ['E5', 'G5', 'C6']
            for i, note in enumerate(notes):
                clock.schedule(lambda n=note: tone.create(n, 0.3).play(), i * 0.25)
        except:
            pass
    
    def play_witch(self):
        """Play witch collision sound."""
        try:
            notes = ['E4', 'G4']
            for i, note in enumerate(notes):
                clock.schedule(lambda n=note: tone.create(n, 0.2).play(), i * 0.2)
        except:
            pass

# =============================================================================
# GAME CONTROLLER - MAIN GAME LOGIC
# =============================================================================

class GameController:
    """Main controller that manages the game state and interactions."""
    
    def __init__(self):
        self.mode = GameMode.MENU
        self.agent = LearningAgent()
        self.environment = None
        self.audio = AudioManager()
        
        # AI demonstration state
        self.demo_running = False
        self.demo_delay = 0.4  # Seconds between moves
        
        # Initialize sprites
        self._initialize_sprites()
        
    def _initialize_sprites(self):
        """Create all game sprites."""
        self.player = Actor("dog", anchor=(0, 0), 
                          pos=(START_POSITION[1] * TILE_SIZE, START_POSITION[0] * TILE_SIZE))
        
        self.witches = [
            Actor("witch", anchor=(0, 0), pos=(col * TILE_SIZE, row * TILE_SIZE))
            for row, col in WITCHES_POSITIONS
        ]
        
        self.treats = [
            Actor("treat", anchor=(0, 0), pos=(col * TILE_SIZE, row * TILE_SIZE))
            for row, col in TREATS_POSITIONS
        ]
        
        goal_row, goal_col = GOAL_POSITION
        self.goal = Actor("goal", anchor=(0, 0), pos=(goal_col * TILE_SIZE, goal_row * TILE_SIZE))
    
    def start_human_teaching(self):
        """Start human teaching mode."""
        self.mode = GameMode.HUMAN_TEACHING
        self.environment = MazeEnvironment()
        self._update_player_sprite()
        print("\n" + "="*70)
        print("TEACHING MODE - You're the Teacher!")
        print("="*70)
        print("Play the game and the computer watches and learns from you!")
        print("Use arrow keys to move")
        print("")
        print("TEACH BY SHOWING BOTH GOOD AND BAD:")
        print("  - Hit witches (-50 points) -> AI learns: AVOID this path!")
        print("  - Collect treats (+10 points) -> AI learns: GOOD path!")
        print("  - Reach goal (+100 points) -> AI learns: BEST path!")
        print("")
        print("TIP: Play 8-10 games showing mistakes AND successes")
        print("Press R to restart | Press ESC for menu")
        print("="*70 + "\n")
    
    def start_ai_demonstration(self):
        """Start AI demonstration mode."""
        if self.agent.training_episodes == 0:
            print("\nThe computer hasn't learned anything yet!")
            print("Please teach it first using mode 1.\n")
            return
        
        self.mode = GameMode.AI_DEMONSTRATION
        self.environment = MazeEnvironment()
        self._update_player_sprite()
        self.demo_running = True
        
        stats = self.agent.get_statistics()
        print("\n" + "="*70)
        print("AI DEMONSTRATION - Watch What I Learned!")
        print("="*70)
        print(f"Training episodes: {stats['episodes']}")
        print(f"States learned: {stats['states_learned']}")
        print("Now performing...")
        print("="*70 + "\n")
        
        clock.schedule(self._execute_ai_step, self.demo_delay)
    
    def _execute_ai_step(self):
        """Execute one step of AI demonstration."""
        if not self.demo_running or self.environment.is_finished:
            if self.environment.is_finished:
                self._on_demo_complete()
            return
        
        # Get AI decision
        state = self.environment._get_state()
        action = self.agent.choose_action(state, is_demo=True)
        
        # Execute action
        next_state, reward, done, event = self.environment.execute_action(action)
        
        # Update display
        self._update_player_sprite()
        self._play_event_sound(event)
        
        # Schedule next step
        if not done:
            clock.schedule(self._execute_ai_step, self.demo_delay)
        else:
            self.demo_running = False
            self._on_demo_complete()
    
    def _on_demo_complete(self):
        """Handle end of AI demonstration."""
        print(f"Demo complete!")
        print(f"   Score: {self.environment.score}")
        print(f"   Treats collected: {len(self.environment.treats_collected)}")
        print(f"   Steps taken: {self.environment.step_count}\n")
    
    def handle_human_move(self, key):
        """Process human player input."""
        if self.environment.is_finished:
            return
        
        # Map key to action
        action_map = {
            keys.UP: 'UP',
            keys.DOWN: 'DOWN',
            keys.LEFT: 'LEFT',
            keys.RIGHT: 'RIGHT'
        }
        
        action = action_map.get(key)
        if not action:
            return
        
        # Get current state for learning
        current_state = self.environment._get_state()
        
        # Execute action
        next_state, reward, done, event = self.environment.execute_action(action)
        
        # Teach the agent from this experience
        self.agent.learn(current_state, action, reward, next_state)
        
        # Update display
        self._update_player_sprite()
        self._play_event_sound(event)
        
        # Track episode completion
        if done:
            self.agent.record_episode()
            self.agent.reduce_exploration()
            
            stats = self.agent.get_statistics()
            
            # Determine if this was a good or bad lesson
            if event == 'witch':
                lesson_type = "BAD PATH (witch hit)"
                print(f"\nLesson {stats['episodes']}: {lesson_type}")
                print(f"  AI learned: AVOID this path!")
                print(f"  Score: {self.environment.score}")
            elif event == 'goal':
                lesson_type = "GOOD PATH (goal reached)"
                print(f"\nLesson {stats['episodes']}: {lesson_type}")
                print(f"  AI learned: This path is GREAT!")
                print(f"  Score: {self.environment.score}")
                print(f"  Treats collected: {len(self.environment.treats_collected)}")
            
            print(f"  AI exploration rate: {stats['exploration_rate']:.1%}")
            print(f"  Total lessons taught: {stats['episodes']}\n")
    
    def _update_player_sprite(self):
        """Update player sprite position."""
        x = self.environment.player_col * TILE_SIZE
        y = self.environment.player_row * TILE_SIZE
        animate(self.player, duration=0.15, pos=(x, y), tween='accel_decel')
    
    def _play_event_sound(self, event):
        """Play appropriate sound for event."""
        sound_map = {
            'move': self.audio.play_move,
            'treat': self.audio.play_treat,
            'goal': self.audio.play_goal,
            'witch': self.audio.play_witch
        }
        sound_func = sound_map.get(event)
        if sound_func:
            sound_func()
    
    def restart_episode(self):
        """Restart the current episode."""
        if self.mode in [GameMode.HUMAN_TEACHING, GameMode.AI_DEMONSTRATION]:
            self.demo_running = False
            self.environment = MazeEnvironment()
            self._update_player_sprite()
            
            if self.mode == GameMode.AI_DEMONSTRATION:
                self.demo_running = True
                clock.schedule(self._execute_ai_step, self.demo_delay)
    
    def return_to_menu(self):
        """Return to main menu."""
        self.mode = GameMode.MENU
        self.demo_running = False
        self.environment = None
    
    def draw_game(self, screen):
        """Draw the current game state."""
        screen.clear()
        
        # Draw maze
        for row in range(len(maze)):
            for col in range(len(maze[row])):
                x = col * TILE_SIZE
                y = row * TILE_SIZE
                tile_name = tiles[maze[row][col]]
                screen.blit(tile_name, (x, y))
        
        # Draw witches
        for witch in self.witches:
            witch.draw()
        
        # Draw treats (only uncollected ones)
        if self.environment:
            for idx, treat in enumerate(self.treats):
                if idx in self.environment.treats_remaining:
                    treat.draw()
        else:
            for treat in self.treats:
                treat.draw()
        
        # Draw player and goal
        self.player.draw()
        self.goal.draw()
        
        # Draw UI based on mode
        if self.mode == GameMode.MENU:
            self._draw_menu(screen)
        elif self.mode == GameMode.HUMAN_TEACHING:
            self._draw_human_teaching_ui(screen)
        elif self.mode == GameMode.AI_DEMONSTRATION:
            self._draw_demonstration_ui(screen)
    
    def _draw_menu(self, screen):
        """Draw main menu."""
        # Title
        screen.draw.text("AI LEARNING MAZE", 
                        (WIDTH//2 - 140, 80), 
                        color="yellow", fontsize=32)
        
        screen.draw.text("How Computers Learn From Experience", 
                        (WIDTH//2 - 180, 130), 
                        color="white", fontsize=20)
        
        # Menu options
        y_start = 200
        spacing = 60
        
        screen.draw.text("Press 1: I'll Teach the Computer", 
                        (WIDTH//2 - 180, y_start), 
                        color="cyan", fontsize=24)
        
        screen.draw.text("         (You play, computer learns)", 
                        (WIDTH//2 - 180, y_start + 30), 
                        color="white", fontsize=18)
        
        screen.draw.text("Press 3: Show Me What You Learned", 
                        (WIDTH//2 - 180, y_start + spacing + 30), 
                        color="lime", fontsize=24)
        
        screen.draw.text("         (Computer plays automatically)", 
                        (WIDTH//2 - 180, y_start + spacing + 60), 
                        color="white", fontsize=18)
        
        # Show training status
        stats = self.agent.get_statistics()
        if stats['episodes'] > 0:
            screen.draw.text(f"Computer has learned from {stats['episodes']} games!", 
                            (WIDTH//2 - 200, y_start + 180), 
                            color="green", fontsize=22)
        else:
            screen.draw.text("Computer hasn't learned anything yet", 
                            (WIDTH//2 - 180, y_start + 180), 
                            color="orange", fontsize=22)
    
    def _draw_human_teaching_ui(self, screen):
        """Draw UI for human teaching mode."""
        # Header
        screen.draw.text("TEACHING MODE", (10, 10), 
                        color="yellow", fontsize=28)
        
        # Instructions
        screen.draw.text("Show Good AND Bad Examples!", (10, 45), 
                        color="cyan", fontsize=18)
        
        # Stats
        if self.environment:
            stats = self.agent.get_statistics()
            
            screen.draw.text(f"Lessons Taught: {stats['episodes']}", 
                            (10, 80), color="cyan", fontsize=20)
            
            screen.draw.text(f"Treats: {len(self.environment.treats_collected)}", 
                            (10, 110), color="white", fontsize=20)
            
            score_color = "green" if self.environment.score >= 0 else "red"
            screen.draw.text(f"Score: {self.environment.score}", 
                            (10, 140), color=score_color, fontsize=20)
            
            # Show what type of lesson this is
            if self.environment.score < 0:
                screen.draw.text("Teaching: BAD path (avoid)", 
                                (10, 170), color="red", fontsize=18)
            elif self.environment.score > 50:
                screen.draw.text("Teaching: GOOD path (follow)", 
                                (10, 170), color="green", fontsize=18)
        
        # Controls
        screen.draw.text("Press R to Restart | ESC for Menu", 
                        (10, HEIGHT - 30), color="cyan", fontsize=18)
        
        # Episode end message
        if self.environment and self.environment.is_finished:
            if self.environment.player_row == GOAL_POSITION[0] and \
               self.environment.player_col == GOAL_POSITION[1]:
                screen.draw.text("GOAL REACHED!", 
                               (WIDTH//2 - 100, HEIGHT//2), 
                               color="green", fontsize=40)
                screen.draw.text("AI learned: This is a GREAT path!", 
                               (WIDTH//2 - 160, HEIGHT//2 + 50), 
                               color="green", fontsize=20)
            else:
                screen.draw.text("HIT WITCH!", 
                               (WIDTH//2 - 80, HEIGHT//2), 
                               color="red", fontsize=40)
                screen.draw.text("AI learned: AVOID this path!", 
                               (WIDTH//2 - 140, HEIGHT//2 + 50), 
                               color="red", fontsize=20)
            
            screen.draw.text("Press R to Teach More", 
                           (WIDTH//2 - 100, HEIGHT//2 + 90), 
                           color="white", fontsize=24)
    
    def _draw_demonstration_ui(self, screen):
        """Draw UI for AI demonstration mode."""
        # Header
        screen.draw.text("AI PLAYING", (10, 10), 
                        color="lime", fontsize=28)
        
        # Stats
        if self.environment:
            stats = self.agent.get_statistics()
            
            screen.draw.text(f"Learned from: {stats['episodes']} games", 
                            (10, 50), color="cyan", fontsize=20)
            
            screen.draw.text(f"Treats: {len(self.environment.treats_collected)}", 
                            (10, 85), color="white", fontsize=20)
            
            score_color = "green" if self.environment.score >= 0 else "red"
            screen.draw.text(f"Score: {self.environment.score}", 
                            (10, 120), color=score_color, fontsize=20)
            
            screen.draw.text(f"Steps: {self.environment.step_count}", 
                            (10, 155), color="white", fontsize=20)
        
        # Controls
        screen.draw.text("Press R to Watch Again | ESC for Menu", 
                        (10, HEIGHT - 30), color="cyan", fontsize=18)
        
        # Episode end message
        if self.environment and self.environment.is_finished and not self.demo_running:
            screen.draw.text(f"AI Finished!", 
                           (WIDTH//2 - 80, HEIGHT//2 - 40), 
                           color="yellow", fontsize=32)
            
            screen.draw.text(f"Score: {self.environment.score} | Treats: {len(self.environment.treats_collected)}", 
                           (WIDTH//2 - 150, HEIGHT//2 + 20), 
                           color="white", fontsize=22)
            
            screen.draw.text("Press R to See Again", 
                           (WIDTH//2 - 100, HEIGHT//2 + 60), 
                           color="cyan", fontsize=20)

# =============================================================================
# PYGAME ZERO INTERFACE
# =============================================================================

# Initialize game controller
game = GameController()

def draw():
    """Pygame Zero draw function."""
    game.draw_game(screen)

def on_key_down(key):
    """Pygame Zero keyboard handler."""
    # Global controls
    if key == keys.ESCAPE:
        game.return_to_menu()
        return
    
    # Mode-specific controls
    if game.mode == GameMode.MENU:
        if key == keys.K_1:
            game.start_human_teaching()
        elif key == keys.K_3:
            game.start_ai_demonstration()
    
    elif game.mode == GameMode.HUMAN_TEACHING:
        if key == keys.R:
            game.restart_episode()
        elif key in [keys.UP, keys.DOWN, keys.LEFT, keys.RIGHT]:
            game.handle_human_move(key)
    
    elif game.mode == GameMode.AI_DEMONSTRATION:
        if key == keys.R and not game.demo_running:
            game.restart_episode()

# =============================================================================
# STARTUP MESSAGE
# =============================================================================

print("\n" + "="*70)
print("AI LEARNING MAZE - Educational Demo")
print("="*70)
print("Welcome! This game teaches kids how computers learn.")
print("")
print("How it works:")
print("1. YOU TEACH by playing (show good AND bad examples)")
print("   - Hit witches = AI learns to AVOID those paths")
print("   - Reach goal = AI learns to FOLLOW those paths")
print("2. Computer remembers what worked and what didn't")
print("3. Computer uses lessons to play by itself!")
print("")
print("TIP: Teach 8-10 games (mix of successes and failures)")
print("Ready to teach the AI? Let's go!")
print("="*70 + "\n")