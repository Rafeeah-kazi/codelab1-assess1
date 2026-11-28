

import os
import random
import tkinter as tk
from tkinter import messagebox

# Game settings
WINDOW_W, WINDOW_H = 718, 428
TOTAL_QUESTIONS = 10
QUESTION_TIME = 20
MAX_HEARTS = 3

# Possible locations of the background image
IMAGE_CANDIDATES = [
    "bg.png",
    os.path.join("assets", "bg.png"),
    os.path.join("public", "assets", "aistudio", "bg.png"),
]


class AlienMathsQuiz:
    # Set up the main game window and variables
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Alien Maths Quiz")
        self.root.geometry(f"{WINDOW_W}x{WINDOW_H}")
        self.root.resizable(False, False)

        # Initialise game values
        self.difficulty = "easy"
        self.score = 0
        self.hearts = MAX_HEARTS
        self.question_num = 0
        self.attempt = 1
        self.time_left = QUESTION_TIME
        self.question_done = False
        self.num1 = 0
        self.num2 = 0
        self.operation = "+"
        self.correct_answer = 0
        self.bg_photo = None
        self.timer_id = None
        self.advance_id = None

        # Create the canvas for the game interface
        self.canvas = tk.Canvas(
            root, width=WINDOW_W, height=WINDOW_H, highlightthickness=0, bg="#0d1330"
        )
        self.canvas.pack(fill="both", expand=True)
        self._load_background()

        self.answer_var = tk.StringVar()
        self.displayStartScreen()

    # Load the background image if it exists
    def _load_background(self) -> None:
        img_path = next((p for p in IMAGE_CANDIDATES if os.path.exists(p)), None)
        if not img_path:
            return
        try:
            self.bg_photo = tk.PhotoImage(file=img_path)
            self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo, tags="bg")
        except tk.TclError:
            self.bg_photo = None

    # Stop any active timers
    def _cancel_timers(self) -> None:
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        if self.advance_id is not None:
            self.root.after_cancel(self.advance_id)
            self.advance_id = None

    # Clear the screen before displaying new content
    def _clear_ui(self) -> None:
        self._cancel_timers()
        for item in self.canvas.find_all():
            if "bg" not in self.canvas.gettags(item):
                self.canvas.delete(item)

    # Display the remaining hearts
    def _hearts_text(self) -> str:
        filled = "♥ " * self.hearts
        empty = "♡ " * (MAX_HEARTS - self.hearts)
        return f"{(filled + empty).strip()} ({self.hearts}/{MAX_HEARTS})"

    # Display the welcome screen
    def displayStartScreen(self) -> None:
        self._clear_ui()
        self.canvas.create_polygon(
            WINDOW_W - 115, 0, WINDOW_W - 60, 0, WINDOW_W, 60, WINDOW_W, 115,
            fill="#dc2626", outline="#b91c1c", width=2
        )
        self.canvas.create_text(
            WINDOW_W - 42, 42, text="Play now!", angle=-45,
            fill="white", font=("Comic Sans MS", 11, "bold")
        )

        cx = 475
        self.canvas.create_text(
            cx + 2, 82, text="ALIEN", fill="#1e1b4b", font=("Comic Sans MS", 36, "bold")
        )
        self.canvas.create_text(
            cx, 80, text="ALIEN", fill="#fde047", font=("Comic Sans MS", 36, "bold")
        )

        banner = tk.Label(
            self.root, text="MATHS QUIZ", font=("Comic Sans MS", 17, "bold"),
            bg="#f43f5e", fg="white", padx=22, pady=4, relief="ridge", bd=3
        )
        self.canvas.create_window(cx, 134, window=banner)

        # Play button opens the difficulty menu
        play_btn = tk.Button(
            self.root, text="▶  PLAY", font=("Comic Sans MS", 17, "bold"),
            bg="#2563eb", fg="white", activebackground="#1d4ed8",
            activeforeground="white", padx=24, pady=10, bd=4, relief="raised",
            cursor="hand2", command=self.displayMenu
        )
        self.canvas.create_window(cx, 230, window=play_btn)

        prompt_lbl = tk.Label(
            self.root, text="Press play to start the quiz!",
            font=("Comic Sans MS", 12, "bold"), bg="#0f172a", fg="white", padx=12, pady=4
        )
        self.canvas.create_window(cx, 298, window=prompt_lbl)

    # Display the difficulty selection menu
    def displayMenu(self) -> None:
        self._clear_ui()
        panel = tk.Frame(self.root, bg="#0f172a", bd=3, relief="ridge", padx=22, pady=18)
        self.canvas.create_window(475, 218, window=panel)

        tk.Label(
            panel, text="ALIEN MATHS QUIZ", font=("Comic Sans MS", 16, "bold"),
            bg="#0f172a", fg="#fde047"
        ).pack(pady=(0, 2))

        tk.Label(
            panel, text="DIFFICULTY LEVEL", font=("Arial", 12, "bold"),
            bg="#0f172a", fg="white"
        ).pack(pady=(2, 8))

        # Each button starts the quiz at a different difficulty
        options = [
            ("1. Easy (Single-digit)", "easy", "#16a34a"),
            ("2. Moderate (Double-digit)", "moderate", "#d97706"),
            ("3. Advanced (4-digit)", "advanced", "#dc2626"),
        ]
        for label, level, color in options:
            tk.Button(
                panel, text=label, font=("Arial", 11, "bold"), bg=color, fg="white",
                width=24, pady=6, cursor="hand2",
                command=lambda lvl=level: self._start_quiz(lvl)
            ).pack(pady=5)

        tk.Button(
            panel, text="Back", font=("Arial", 10), bg="#334155", fg="white",
            width=10, pady=3, cursor="hand2", command=self.displayStartScreen
        ).pack(pady=(10, 0))

    # Generate random numbers based on difficulty
    def randomInt(self, difficulty: str) -> int:
        if difficulty == "easy":
            return random.randint(1, 9)
        if difficulty == "moderate":
            return random.randint(10, 99)
        return random.randint(1000, 9999)

    # Randomly choose addition or subtraction
    def decideOperation(self) -> str:
        return random.choice(["+", "-"])

    # Start a new quiz and reset the game values
    def _start_quiz(self, difficulty: str) -> None:
        self.difficulty = difficulty
        self.score = 0
        self.hearts = MAX_HEARTS
        self.question_num = 0
        self._next_question()

    # Generate the next question or display the results
    def _next_question(self) -> None:
        if self.hearts <= 0:
            self.displayResults(self.score, game_over=True)
            return
        if self.question_num >= TOTAL_QUESTIONS:
            self.displayResults(self.score, game_over=False)
            return
        self.question_num += 1
        self.attempt = 1
        self.question_done = False
        self.time_left = QUESTION_TIME
        self.num1 = self.randomInt(self.difficulty)
        self.num2 = self.randomInt(self.difficulty)
        self.operation = self.decideOperation()
        self.correct_answer = (
            self.num1 + self.num2 if self.operation == "+" else self.num1 - self.num2
        )
        self.displayProblem(self.num1, self.num2, self.operation)

    # Display the maths question, timer and answer box
    def displayProblem(self, num1: int, num2: int, operation: str) -> None:
        self._clear_ui()
        self.answer_var.set("")

        card = tk.Frame(self.root, bg="#0f172a", bd=3, relief="ridge", padx=24, pady=16)
        self.canvas.create_window(475, 218, window=card)

        tk.Label(
            card,
            text=f"Question {self.question_num} of {TOTAL_QUESTIONS}   |   Score: {self.score}/100",
            font=("Arial", 10, "bold"), bg="#0f172a", fg="#93c5fd"
        ).pack(pady=(0, 4))

        # Display hearts and countdown timer
        hud = tk.Frame(card, bg="#0f172a")
        hud.pack(fill="x", pady=(0, 8))
        self.hearts_lbl = tk.Label(
            hud, text=f"Hearts: {self._hearts_text()}",
            font=("Arial", 11, "bold"), bg="#0f172a", fg="#f87171"
        )
        self.hearts_lbl.pack(side="left", padx=(0, 14))

        self.timer_lbl = tk.Label(
            hud, text=f"Time: {self.time_left}s",
            font=("Arial", 11, "bold"), bg="#0f172a", fg="#4ade80"
        )
        self.timer_lbl.pack(side="right")

        tk.Label(
            card, text=f"{num1} {operation} {num2} =",
            font=("Comic Sans MS", 24, "bold"), bg="#0f172a", fg="#fde047"
        ).pack(pady=6)

        self.feedback_lbl = tk.Label(
            card, text="Attempt 1 of 2 (10 pts)",
            font=("Arial", 10, "bold"), bg="#0f172a", fg="#cbd5e1"
        )
        self.feedback_lbl.pack(pady=(0, 6))

        # Answer entry box
        entry = tk.Entry(
            card, textvariable=self.answer_var, font=("Arial", 16, "bold"),
            width=12, justify="center"
        )
        entry.pack(pady=4)
        entry.focus_set()
        entry.bind("<Return>", lambda _e: self._submit_answer())

        # Submit the user's answer
        tk.Button(
            card, text="Submit Answer", font=("Arial", 11, "bold"),
            bg="#2563eb", fg="white", padx=18, pady=6, cursor="hand2",
            command=self._submit_answer
        ).pack(pady=(10, 2))

        self.timer_id = self.root.after(1000, self._tick_timer)

    # Update the countdown timer every second
    def _tick_timer(self) -> None:
        if self.question_done:
            return
        self.time_left -= 1
        color = "#4ade80" if self.time_left > 10 else ("#fbbf24" if self.time_left > 5 else "#f87171")
        self.timer_lbl.config(text=f"Time: {self.time_left}s", fg=color)

        if self.time_left <= 0:
            self._handle_timeout()
        else:
            self.timer_id = self.root.after(1000, self._tick_timer)

    # Remove a heart when the player runs out of time
    def _handle_timeout(self) -> None:
        self.question_done = True
        self.hearts -= 1
        self.hearts_lbl.config(text=f"Hearts: {self._hearts_text()}")
        self.feedback_lbl.config(
            text=f"Time's up! -1 Heart! Answer was {self.correct_answer}.",
            fg="#f87171",
        )
        self.advance_id = self.root.after(1200, self._next_question)

    # Check the answer and award points based on the attempt
    def isCorrect(self, user_answer: int, correct_answer: int, attempt: int) -> tuple[bool, int]:
        if user_answer == correct_answer:
            pts = 10 if attempt == 1 else 5
            self.feedback_lbl.config(text=f"Correct! +{pts} points!", fg="#4ade80")
            return True, pts
        if attempt == 1:
            self.feedback_lbl.config(
                text="Wrong! Try once more (Attempt 2 of 2 for 5 pts).", fg="#fbbf24"
            )
        else:
            self.feedback_lbl.config(
                text=f"Wrong! -1 Heart! The answer was {correct_answer}.", fg="#f87171"
            )
        return False, 0

    # Check the submitted answer and update the score or hearts
    def _submit_answer(self) -> None:
        if self.question_done:
            return
        raw = self.answer_var.get().strip()
        try:
            user_val = int(raw)
        except ValueError:
            messagebox.showwarning("Invalid Input", "Please enter a whole number!")
            self.answer_var.set("")
            return

        matched, points = self.isCorrect(user_val, self.correct_answer, self.attempt)
        if matched:
            self.question_done = True
            self._cancel_timers()
            self.score += points
            self.advance_id = self.root.after(750, self._next_question)
        elif self.attempt == 1:
            self.attempt = 2
            self.answer_var.set("")
        else:
            self.question_done = True
            self._cancel_timers()
            self.hearts -= 1
            self.hearts_lbl.config(text=f"Hearts: {self._hearts_text()}")
            self.advance_id = self.root.after(1200, self._next_question)

    # Calculate the player's final grade
    def _calculate_rank(self, score: int) -> str:
        if score > 90:
            return "A+"
        if score >= 80:
            return "A"
        if score >= 70:
            return "B"
        if score >= 60:
            return "C"
        if score >= 50:
            return "D"
        return "F"

    # Display the final score, rank and replay options
    def displayResults(self, score: int, game_over: bool = False) -> None:
        self._clear_ui()
        rank = self._calculate_rank(score)
        heading = "GAME OVER!" if game_over else "QUIZ COMPLETE!"
        heading_color = "#f87171" if game_over else "#fde047"

        card = tk.Frame(self.root, bg="#0f172a", bd=3, relief="ridge", padx=26, pady=18)
        self.canvas.create_window(475, 218, window=card)

        tk.Label(
            card, text=heading, font=("Comic Sans MS", 19, "bold"),
            bg="#0f172a", fg=heading_color
        ).pack(pady=(0, 6))

        tk.Label(
            card, text=f"Final Score: {score} / 100   |   Hearts: {self.hearts}/{MAX_HEARTS}",
            font=("Arial", 13, "bold"), bg="#0f172a", fg="white"
        ).pack(pady=3)

        tk.Label(
            card, text=f"Rank: {rank}", font=("Comic Sans MS", 22, "bold"),
            bg="#0f172a", fg="#4ade80"
        ).pack(pady=6)

        tk.Label(
            card, text="Would you like to play again?", font=("Arial", 11),
            bg="#0f172a", fg="#cbd5e1"
        ).pack(pady=(4, 10))

        # Buttons to restart or quit the game
        btn_row = tk.Frame(card, bg="#0f172a")
        btn_row.pack()
        tk.Button(
            btn_row, text="Play Again", font=("Arial", 11, "bold"),
            bg="#16a34a", fg="white", padx=14, pady=6, cursor="hand2",
            command=self.displayMenu
        ).pack(side="left", padx=8)
        tk.Button(
            btn_row, text="Quit", font=("Arial", 11, "bold"),
            bg="#475569", fg="white", padx=14, pady=6, cursor="hand2",
            command=self.root.destroy
        ).pack(side="left", padx=8)


# Run the game
if __name__ == "__main__":
    app_root = tk.Tk()
    AlienMathsQuiz(app_root)
    app_root.mainloop()