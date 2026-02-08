import random
import sys
from ctypes import windll
import pgzrun
import pgzero
import pygame
from pgzero import clock
from pgzero.actor import Actor
from pgzero.keyboard import keyboard
from pgzero.loaders import sounds
import math

WIDTH = 1280
HEIGHT = 720
hwnd = pygame.display.get_wm_info()['window']
windll.user32.MoveWindow(hwnd, 10, 10, WIDTH, HEIGHT, False)
r = 1
status = "home"
previous_status = "play"
intro_shown = False
back = Actor("back")
back2 = Actor("back2")
back3 = Actor("back3")
trap_back = Actor("back")
intro_back = Actor("home_blur")
boy = Actor("boy_right")
girl = Actor("girl_right")
boy.score = 0
girl.score = 0
enemy = Actor("enemy_right")
enemy.x_dir = 1
enemy.y_dir = 1
enemy2 = Actor("enemy_left")
enemy2.x_dir = 1
enemy2.y_dir = 1
recyclebin = Actor("bin")
shelf = Actor("shelf")
recyclebin.x, recyclebin.y = 640, 630
shelf.x, shelf.y = 640, 630
items = []
recyclebin_score = 0
trap_books = []
yellow_book_active = False
book_yellow = Actor("book2")

def enemy_random_dir():
    speed = random.randint(2, 4)
    angle = random.uniform(0, 360)
    enemy.x_dir = speed * math.cos(math.radians(angle))
    enemy.y_dir = speed * math.sin(math.radians(angle))
    enemy2.x_dir = speed * math.cos(math.radians(angle + 180))
    enemy2.y_dir = speed * math.sin(math.radians(angle + 180))
    enemy.image = "enemy_right" if enemy.x_dir >= 0 else "enemy_left"
    enemy2.image = "enemy_right" if enemy2.x_dir >= 0 else "enemy_left"

def random_location(actor):
    actor.x = random.randint(actor.width // 2, WIDTH - actor.width // 2)
    actor.y = random.randint(actor.height // 2, HEIGHT - actor.height // 2)

def not_colliding_with_others(actor, others):
    for other in others:
        if actor.colliderect(other):
            return False
    return True

def show_item(number, item_type="cigar"):
    global items
    items = []
    for _ in range(number):
        new_item = Actor(item_type)
        tries = 0
        while True:
            random_location(new_item)
            if not_colliding_with_others(new_item, [girl, boy, *items, recyclebin, shelf]):
                break
            tries += 1
            if tries > 100:
                break
        items.append(new_item)

def correct_location(actor):
    if actor.x > WIDTH + actor.width // 2:
        actor.x = -actor.width // 2
    if actor.x < -actor.width // 2:
        actor.x = WIDTH + actor.width // 2
    if actor.y > HEIGHT + actor.height // 2:
        actor.y = -actor.height // 2
    if actor.y < -actor.height // 2:
        actor.y = HEIGHT + actor.height // 2

def quit_func():
    quit()

def level_up(nround):
    global status, recyclebin_score
    recyclebin_score = 0
    girl.score = 0
    boy.score = 0
    if nround == 2:
        status = "round2"
        show_item(20, "book")
        random_location(enemy)
        clock.schedule_interval(enemy_random_dir, 2.0)
    if nround == 3:
        status = "round3"
        show_item(30, "book")
        random_location(enemy)
        random_location(enemy2)
        clock.schedule_interval(enemy_random_dir, 2.0)

def setup_trap_room():
    global trap_books, yellow_book_active
    trap_books = []
    yellow_book_active = False
    for _ in range(10):
        book = Actor("book")
        random_location(book)
        trap_books.append(book)
    random_location(girl)
    random_location(boy)

def on_key_down():
    global status, intro_shown
    if keyboard.space:
        if status == "home":
            status = "intro"
        elif status == "intro":
            sounds.backmusic.play(-1)
            status = "play"
            show_item(20, "cigar")
    elif keyboard.f:
        screen.surface = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    elif keyboard.n:
        screen.surface = pygame.display.set_mode((WIDTH, HEIGHT))
    elif keyboard.escape:
        status = "end"
        clock.schedule(quit_func, 3)
    elif keyboard.r:
        girl.score = 0
        boy.score = 0
        random_location(girl)
        random_location(boy)
        if status == "round2":
            show_item(20, "book")
        elif status == "round3":
            show_item(30, "book")
        else:
            show_item(20, "cigar")

def draw():
    global status
    if status == "home":
        screen.blit("home", (0, 0))

    elif status == "intro":
        intro_back.draw()
      
    elif status == "play":
        back.draw()
    elif status == "round2":
        back2.draw()
    elif status == "round3":
        back3.draw()
    elif status == "trap_room":
        trap_back.draw()

    if status in ["play", "round2", "round3"]:
        if status in ["round2", "round3"]:
            shelf.draw()
            enemy.draw()
            if status == "round3":
                enemy2.draw()
        else:
            recyclebin.draw()
        for item in items:
            item.draw()
        boy.draw()
        girl.draw()
        screen.draw.text("boy score: " + str(boy.score), (10, 10), color="yellow", fontsize=30)
        screen.draw.text("girl score: " + str(girl.score), (1100, 10), color="yellow", fontsize=30)
        screen.draw.text(f"Score {recyclebin_score}  Round: {r}", (WIDTH // 2 - 100 , 10), color="yellow", fontsize=30)

    elif status == "trap_room":
        for b in trap_books:
            b.draw()
        if yellow_book_active:
            book_yellow.draw()
        girl.draw()
        boy.draw()
    elif status == "boy_win":
        screen.blit("boy_win", (0, 0))
    elif status == "girl_win":
        screen.blit("girl_win", (0, 0))
    elif status == "end":
        screen.blit("end", (0, 0))
def update():
    global status, recyclebin_score, r, previous_status, yellow_book_active

    if status == "trap_room":
        move_players()
        for b in trap_books[:]:
            if girl.colliderect(b) or boy.colliderect(b):
                trap_books.remove(b)
                sounds.pop.play()
        if not trap_books and not yellow_book_active:
            random_location(book_yellow)
            yellow_book_active = True
        if yellow_book_active and (girl.colliderect(book_yellow) or boy.colliderect(book_yellow)):
            yellow_book_active = False
            status = previous_status
            show_item(20 if status == "round2" else 30, "book")
        return

    if status in ["play", "round2", "round3"]:
        for item in items[:]:
            if girl.colliderect(item):
                items.remove(item)
                girl.score += 1
                sounds.pop.play()
            elif boy.colliderect(item):
                items.remove(item)
                boy.score += 1
                sounds.pop.play()

        if status in ["round2", "round3"]:
            if girl.colliderect(shelf):
                recyclebin_score += girl.score
                girl.score = 0
                sounds.colid.play()
            if boy.colliderect(shelf):
                recyclebin_score += boy.score
                boy.score = 0
                sounds.colid.play()

            enemy.x += enemy.x_dir
            enemy.y += enemy.y_dir
            correct_location(enemy)
            if status == "round3":
                enemy2.x += enemy2.x_dir
                enemy2.y += enemy2.y_dir
                correct_location(enemy2)
            for e in [enemy, enemy2] if status == "round3" else [enemy]:
                if e.colliderect(girl) or e.colliderect(boy):
                    sounds.lose.play()
                    previous_status = status
                    status = "trap_room"
                    setup_trap_room()
        else:
            if girl.colliderect(recyclebin):
                recyclebin_score += girl.score
                girl.score = 0
                sounds.colid.play()
            if boy.colliderect(recyclebin):
                recyclebin_score += boy.score
                boy.score = 0
                sounds.colid.play()

        move_players()

        if len(items) == 0 and girl.score == 0 and boy.score == 0:
            if r == 1:
                r = 2
                level_up(2)
            elif r == 2:
                r = 3
                level_up(3)
            elif r == 3:
                status = "end"

def move_players():
    if keyboard.right:
        boy.x += 5
        boy.image = "boy_right"
    if keyboard.left:
        boy.x -= 5
        boy.image = "boy_left"
    if keyboard.up:
        boy.y -= 5
    if keyboard.down:
        boy.y += 5
    correct_location(boy)

    if keyboard.d:
        girl.x += 5
        girl.image = "girl_right"
    if keyboard.a:
        girl.x -= 5
        girl.image = "girl_left"
    if keyboard.w:
        girl.y -= 5
    if keyboard.s:
        girl.y += 5
    correct_location(girl)

random_location(boy)
random_location(girl)

pgzrun.go()