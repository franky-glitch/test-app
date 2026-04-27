import random
import tkinter as tk
from dataclasses import dataclass


CELL_SIZE = 24
GRID_WIDTH = 28
GRID_HEIGHT = 22
START_DELAY_MS = 115
MIN_DELAY_MS = 55
SPEED_STEP = 3

BACKGROUND = "#101820"
GRID_LINE = "#1c2a34"
SNAKE_HEAD = "#7ee081"
SNAKE_BODY = "#35c46a"
FOOD = "#ff5c5c"
TEXT = "#f6f7f9"
MUTED_TEXT = "#9aa6b2"


@dataclass(frozen=True)
class Point:
    x: int
    y: int


class SnakeGame:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Snake")
        self.root.resizable(False, False)

        self.width_px = GRID_WIDTH * CELL_SIZE
        self.height_px = GRID_HEIGHT * CELL_SIZE

        self.score_var = tk.StringVar()
        self.status_var = tk.StringVar()
        self.after_id = None

        self.build_ui()
        self.bind_keys()
        self.reset()

    def build_ui(self) -> None:
        shell = tk.Frame(self.root, bg=BACKGROUND, padx=14, pady=14)
        shell.pack()

        top_bar = tk.Frame(shell, bg=BACKGROUND)
        top_bar.pack(fill="x", pady=(0, 10))

        tk.Label(
            top_bar,
            textvariable=self.score_var,
            bg=BACKGROUND,
            fg=TEXT,
            font=("Helvetica", 15, "bold"),
        ).pack(side="left")

        tk.Label(
            top_bar,
            text="Arrows/WASD to move  Space to pause  R to restart",
            bg=BACKGROUND,
            fg=MUTED_TEXT,
            font=("Helvetica", 11),
        ).pack(side="right")

        self.canvas = tk.Canvas(
            shell,
            width=self.width_px,
            height=self.height_px,
            bg=BACKGROUND,
            highlightthickness=0,
        )
        self.canvas.pack()

        tk.Label(
            shell,
            textvariable=self.status_var,
            bg=BACKGROUND,
            fg=MUTED_TEXT,
            font=("Helvetica", 12),
        ).pack(fill="x", pady=(10, 0))

    def bind_keys(self) -> None:
        bindings = {
            "<Up>": Point(0, -1),
            "<Down>": Point(0, 1),
            "<Left>": Point(-1, 0),
            "<Right>": Point(1, 0),
            "w": Point(0, -1),
            "s": Point(0, 1),
            "a": Point(-1, 0),
            "d": Point(1, 0),
        }
        for key, direction in bindings.items():
            self.root.bind(key, lambda event, move=direction: self.set_direction(move))
        self.root.bind("<space>", self.toggle_pause)
        self.root.bind("r", lambda event: self.reset())
        self.root.bind("R", lambda event: self.reset())

    def reset(self) -> None:
        self.cancel_timer()
        center = Point(GRID_WIDTH // 2, GRID_HEIGHT // 2)
        self.snake = [
            center,
            Point(center.x - 1, center.y),
            Point(center.x - 2, center.y),
        ]
        self.direction = Point(1, 0)
        self.next_direction = self.direction
        self.score = 0
        self.delay_ms = START_DELAY_MS
        self.paused = False
        self.game_over = False
        self.food = self.place_food()
        self.update_labels()
        self.draw()
        self.schedule_tick()

    def set_direction(self, direction: Point) -> None:
        if self.game_over:
            return
        if direction.x == -self.direction.x and direction.y == -self.direction.y:
            return
        self.next_direction = direction

    def toggle_pause(self, _event: tk.Event) -> None:
        if self.game_over:
            return
        self.paused = not self.paused
        self.update_labels()
        if self.paused:
            self.cancel_timer()
        else:
            self.schedule_tick()

    def schedule_tick(self) -> None:
        if self.after_id is None:
            self.after_id = self.root.after(self.delay_ms, self.tick)

    def cancel_timer(self) -> None:
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def tick(self) -> None:
        self.after_id = None
        if self.game_over or self.paused:
            return

        self.direction = self.next_direction
        head = self.snake[0]
        new_head = Point(head.x + self.direction.x, head.y + self.direction.y)

        if self.hit_wall(new_head) or new_head in self.snake:
            self.end_game()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.delay_ms = max(MIN_DELAY_MS, self.delay_ms - SPEED_STEP)
            self.food = self.place_food()
        else:
            self.snake.pop()

        self.update_labels()
        self.draw()
        self.schedule_tick()

    def hit_wall(self, point: Point) -> bool:
        return point.x < 0 or point.x >= GRID_WIDTH or point.y < 0 or point.y >= GRID_HEIGHT

    def place_food(self) -> Point:
        open_cells = [
            Point(x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if Point(x, y) not in self.snake
        ]
        return random.choice(open_cells)

    def update_labels(self) -> None:
        self.score_var.set(f"Score: {self.score}")
        if self.game_over:
            self.status_var.set("Game over. Press R to play again.")
        elif self.paused:
            self.status_var.set("Paused")
        else:
            self.status_var.set("")

    def end_game(self) -> None:
        self.game_over = True
        self.update_labels()
        self.draw()

    def draw(self) -> None:
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_cell(self.food, FOOD)

        for index, segment in enumerate(reversed(self.snake)):
            color = SNAKE_HEAD if index == len(self.snake) - 1 else SNAKE_BODY
            self.draw_cell(segment, color, inset=2)

        if self.game_over:
            self.draw_overlay("GAME OVER", "Press R to restart")
        elif self.paused:
            self.draw_overlay("PAUSED", "Press Space to continue")

    def draw_grid(self) -> None:
        for x in range(0, self.width_px, CELL_SIZE):
            self.canvas.create_line(x, 0, x, self.height_px, fill=GRID_LINE)
        for y in range(0, self.height_px, CELL_SIZE):
            self.canvas.create_line(0, y, self.width_px, y, fill=GRID_LINE)

    def draw_cell(self, point: Point, color: str, inset: int = 3) -> None:
        left = point.x * CELL_SIZE + inset
        top = point.y * CELL_SIZE + inset
        right = (point.x + 1) * CELL_SIZE - inset
        bottom = (point.y + 1) * CELL_SIZE - inset
        self.canvas.create_rectangle(left, top, right, bottom, fill=color, outline="")

    def draw_overlay(self, title: str, subtitle: str) -> None:
        self.canvas.create_rectangle(
            0,
            0,
            self.width_px,
            self.height_px,
            fill=BACKGROUND,
            stipple="gray50",
            outline="",
        )
        self.canvas.create_text(
            self.width_px // 2,
            self.height_px // 2 - 18,
            text=title,
            fill=TEXT,
            font=("Helvetica", 26, "bold"),
        )
        self.canvas.create_text(
            self.width_px // 2,
            self.height_px // 2 + 18,
            text=subtitle,
            fill=MUTED_TEXT,
            font=("Helvetica", 13),
        )


def main() -> None:
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
