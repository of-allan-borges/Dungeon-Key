import pgzrun
from pgzero.keyboard import keyboard
from pygame.rect import Rect

WIDTH = 800
HEIGHT = 600
TITLE = "Dungeon Key - Tutor Test"
TILE_SIZE = 50

game_state = 'menu'
sounds_enabled = True
player = None
enemies = []
game_map = []
key = None
door = None
initialized = False

LEVEL_DATA = [
    "WWWWWWWWWWWWWWWW",
    "WFFFFFFFFFFFFFFW",
    "WFDFFFPFFFFFFFFW",
    "WFFFFFFFFFFFFFFW",
    "WFFFWWWWWWFFFFWW",
    "WFFFWWFFFFFFFFFW",
    "WFFFWWFFFFFEFFFW",
    "WFFFFFFEFFFFFFFW",
    "WFFFFFFFFFFFFFFW",
    "WFFFFEFFKFFFFFFW",
    "WFFFFFFFFFFFFFFW",
    "WWWWWWWWWWWWWWWW",
]

class AnimatedActor:
    def __init__(self, image_prefix, pos, animation_speed=0.15):
        self.pos = pos
        self.prefix = image_prefix
        self.animations = {
            'idle': [f'{self.prefix}_idle_1', f'{self.prefix}_idle_2'],
            'move': [f'{self.prefix}_move_1', f'{self.prefix}_move_2']
        }
        self.actor = Actor(self.animations['idle'][0], center=self.pos)
        self.frame = 0
        self.animation_timer = 0
        self.animation_speed = animation_speed
        self.is_moving = False

    def update_animation(self, dt):
        self.animation_timer += dt
        if self.animation_timer > self.animation_speed:
            self.animation_timer = 0
            anim_type = 'move' if self.is_moving else 'idle'
            self.frame = (self.frame + 1) % len(self.animations[anim_type])
            self.actor.image = self.animations[anim_type][self.frame]

    def draw(self):
        self.actor.draw()

    def get_hitbox(self):
        return Rect(
            self.actor.left + self.actor.width*0.2,
            self.actor.top + self.actor.height*0.2,
            self.actor.width*0.6,
            self.actor.height*0.6
        )

class Player(AnimatedActor):
    def __init__(self, pos):
        super().__init__('hero_run', pos)
        self.animations['idle'] = ['hero_idle_1', 'hero_idle_2']
        self.speed = 150
        self.has_key = False
        self.actor.scale = 0.4

    def update(self, dt, walls):
        old_pos = self.actor.pos
        dx, dy = 0, 0
        self.is_moving = False

        if keyboard.left or keyboard.a:
            dx = -self.speed*dt
            self.is_moving = True
        if keyboard.right or keyboard.d:
            dx = self.speed*dt
            self.is_moving = True
        if keyboard.up or keyboard.w:
            dy = -self.speed*dt
            self.is_moving = True
        if keyboard.down or keyboard.s:
            dy = self.speed*dt
            self.is_moving = True

        self.actor.x += dx
        self.actor.y += dy

        player_hitbox = self.get_hitbox()
        for wall in walls:
            wall_rect = Rect(wall.left, wall.top, wall.width, wall.height)
            if player_hitbox.colliderect(wall_rect):
                self.actor.pos = old_pos
                break

        self.update_animation(dt)

class Enemy(AnimatedActor):
    def __init__(self, pos):
        super().__init__('slime', pos, animation_speed=0.25)
        self.speed = 80
        self.patrol_distance = TILE_SIZE*2
        self.start_pos_x = pos[0]
        self.target_x = self.start_pos_x + self.patrol_distance
        self.actor.scale = 0.2

    def update(self, dt, walls):
        self.is_moving = True
        if self.actor.x < self.target_x:
            self.actor.x += self.speed*dt
            if self.actor.x >= self.target_x:
                self.target_x = self.start_pos_x
        else:
            self.actor.x -= self.speed*dt
            if self.actor.x <= self.target_x:
                self.target_x = self.start_pos_x + self.patrol_distance
        self.update_animation(dt)

    def check_collision_with_player(self, player):
        hitbox = Rect(self.actor.left+10, self.actor.top+10, self.actor.width-20, self.actor.height-20)
        return hitbox.colliderect(player.get_hitbox())

def setup_game():
    global player, enemies, game_map, key, door
    enemies = []
    game_map = []
    for y,row in enumerate(LEVEL_DATA):
        for x,tile in enumerate(row):
            pos = (x*TILE_SIZE + TILE_SIZE/2, y*TILE_SIZE + TILE_SIZE/2)
            if tile=='W':
                game_map.append(Actor('wall', center=pos))
            elif tile=='P':
                player = Player(pos)
            elif tile=='E':
                enemies.append(Enemy(pos))
            elif tile=='K':
                key = Actor('key', center=pos)
            elif tile=='D':
                door = Actor('door', center=pos)
    global initialized
    initialized = True

mouse_pos = (0,0)
def on_mouse_move(pos):
    global mouse_pos
    mouse_pos = pos

def draw_menu():
    screen.fill((20,20,40))
    screen.draw.text("Dungeon Key", center=(WIDTH/2,150), fontsize=80, color="white")
    buttons = [
        (start_button, "Start Game"),
        (sound_button, f"Sounds: {'ON' if sounds_enabled else 'OFF'}"),
        (exit_button, "Exit")
    ]
    for rect,text in buttons:
        color = (255,255,255)
        if rect.collidepoint(mouse_pos):
            color = (200,200,0)
        screen.draw.filled_rect(rect, color)
        screen.draw.text(text, center=rect.center, fontsize=40, color="black")

def draw_game():
    screen.fill((50,40,40))
    for tile in game_map:
        if tile.image=='wall':
            tile.draw()
        else:
            screen.blit('floor', tile.topleft)
    if door: door.draw()
    if key: key.draw()
    for enemy in enemies: enemy.draw()
    if player: player.draw()
    key_text = "Key: YES" if player.has_key else "Key: NO"
    screen.draw.text(key_text, (10,10), fontsize=30, color="yellow")

def draw_game_over_screen(message):
    screen.fill((20,20,40))
    screen.draw.text(message, center=(WIDTH/2, HEIGHT/2-50), fontsize=100, color="white")
    screen.draw.text("Press ENTER to return to menu", center=(WIDTH/2, HEIGHT/2+50), fontsize=40, color="white")

def draw():
    screen.clear()
    if game_state=='menu': draw_menu()
    elif game_state=='playing': draw_game()
    elif game_state=='game_over': draw_game_over_screen("GAME OVER")
    elif game_state=='win': draw_game_over_screen("YOU WIN!")

def update(dt):
    global game_state, key
    if not initialized: return
    if game_state=='playing':
        walls = [tile for tile in game_map if tile.image=='wall']
        player.update(dt, walls)
        for enemy in enemies:
            enemy.update(dt, walls)
            if enemy.check_collision_with_player(player):
                if sounds_enabled: sounds.hit.play()
                game_state='game_over'
        if key:
            key_rect = Rect(key.left+5,key.top+5,key.width-10,key.height-10)
            if key_rect.colliderect(player.get_hitbox()):
                player.has_key = True
                if sounds_enabled: sounds.collect_key.play()
                key=None
        if door:
            door_rect = Rect(door.left+5,door.top+5,door.width-10,door.height-10)
            if door_rect.colliderect(player.get_hitbox()) and player.has_key:
                if sounds_enabled: sounds.win.play()
                game_state='win'

def on_key_down(key):
    global game_state
    if game_state in ['game_over','win'] and key==keys.RETURN:
        setup_game()
        game_state='menu'

start_button = Rect((WIDTH/2-150,250),(300,60))
sound_button = Rect((WIDTH/2-150,330),(300,60))
exit_button = Rect((WIDTH/2-150,410),(300,60))

def on_mouse_down(pos):
    global game_state, sounds_enabled
    if game_state=='menu':
        if start_button.collidepoint(pos):
            setup_game()
            game_state='playing'
            if sounds_enabled:
                music.play('background_music')
                music.set_volume(0.3)
        elif sound_button.collidepoint(pos):
            sounds_enabled = not sounds_enabled
            if sounds_enabled:
                music.play('background_music')
                music.set_volume(0.3)
            else:
                music.stop()
        elif exit_button.collidepoint(pos):
            exit()

setup_game()
pgzrun.go()