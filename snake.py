#!/usr/bin/env python3
"""Terminal Snake — arrow keys to move, q to quit."""

import curses
import random
import time

WIDTH, HEIGHT = 40, 20
TICK_BASE = 0.15


def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)   # snake
    curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)     # food
    curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)  # border/score
    curses.init_pair(4, curses.COLOR_CYAN, curses.COLOR_BLACK)    # title

    stdscr.keypad(True)
    stdscr.nodelay(True)

    def new_game():
        snake = [(HEIGHT // 2, WIDTH // 2 + i) for i in range(3, 0, -1)]
        direction = (0, 1)
        food = place_food(snake)
        return snake, direction, food, 0

    def place_food(snake):
        while True:
            pos = (random.randint(1, HEIGHT - 2), random.randint(1, WIDTH - 2))
            if pos not in snake:
                return pos

    def draw_border(win):
        win.attron(curses.color_pair(3))
        win.border()
        win.attroff(curses.color_pair(3))

    def draw(win, snake, food, score, level):
        win.erase()
        draw_border(win)

        title = " SNAKE "
        win.attron(curses.color_pair(4) | curses.A_BOLD)
        win.addstr(0, (WIDTH - len(title)) // 2, title)
        win.attroff(curses.color_pair(4) | curses.A_BOLD)

        win.attron(curses.color_pair(3))
        win.addstr(0, 2, f" Score: {score} ")
        win.addstr(0, WIDTH - 12, f" Lvl: {level} ")
        win.attroff(curses.color_pair(3))

        win.attron(curses.color_pair(2) | curses.A_BOLD)
        win.addstr(food[0], food[1], "●")
        win.attroff(curses.color_pair(2) | curses.A_BOLD)

        for i, (r, c) in enumerate(snake):
            win.attron(curses.color_pair(1) | curses.A_BOLD)
            ch = "█" if i == 0 else "▓"
            win.addstr(r, c, ch)
            win.attroff(curses.color_pair(1) | curses.A_BOLD)

        win.refresh()

    def game_over_screen(win, score):
        win.erase()
        draw_border(win)
        msgs = [
            ("GAME OVER", curses.color_pair(2) | curses.A_BOLD),
            (f"Score: {score}", curses.color_pair(3) | curses.A_BOLD),
            ("", 0),
            ("r = restart", curses.color_pair(1)),
            ("q = quit", curses.color_pair(1)),
        ]
        start_row = HEIGHT // 2 - len(msgs) // 2
        for i, (msg, attr) in enumerate(msgs):
            win.attron(attr)
            win.addstr(start_row + i, (WIDTH - len(msg)) // 2, msg)
            win.attroff(attr)
        win.refresh()

    sh, sw = stdscr.getmaxyx()
    win_y = max(0, (sh - HEIGHT) // 2)
    win_x = max(0, (sw - WIDTH) // 2)
    win = curses.newwin(HEIGHT, WIDTH, win_y, win_x)

    DIRS = {
        curses.KEY_UP: (-1, 0),
        curses.KEY_DOWN: (1, 0),
        curses.KEY_LEFT: (0, -1),
        curses.KEY_RIGHT: (0, 1),
        ord("w"): (-1, 0),
        ord("s"): (1, 0),
        ord("a"): (0, -1),
        ord("d"): (0, 1),
    }

    snake, direction, food, score = new_game()
    last_tick = time.time()

    while True:
        level = score // 5 + 1
        tick = max(0.05, TICK_BASE - (level - 1) * 0.01)

        key = stdscr.getch()
        if key == ord("q"):
            break
        if key in DIRS:
            nd = DIRS[key]
            if (nd[0] + direction[0], nd[1] + direction[1]) != (0, 0):
                direction = nd

        now = time.time()
        if now - last_tick >= tick:
            last_tick = now
            head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

            if (
                head[0] <= 0 or head[0] >= HEIGHT - 1
                or head[1] <= 0 or head[1] >= WIDTH - 1
                or head in snake
            ):
                game_over_screen(win, score)
                stdscr.nodelay(False)
                while True:
                    k = stdscr.getch()
                    if k == ord("q"):
                        return
                    if k == ord("r"):
                        snake, direction, food, score = new_game()
                        stdscr.nodelay(True)
                        break
                continue

            snake.insert(0, head)
            if head == food:
                score += 1
                food = place_food(snake)
            else:
                snake.pop()

        draw(win, snake, food, score, level)
        time.sleep(0.01)


if __name__ == "__main__":
    curses.wrapper(main)
