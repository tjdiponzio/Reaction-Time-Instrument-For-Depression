import tkinter as tk
import time
import random

word_pool = {
    "depression": [
        "low", "down", "blue", "funky", "hollow", "gloom", "grump",
        "droop", "grim", "bleak", "dark", "empty", "helplessness", "sad", "joyless"
    ],
    "pain": [
        "hurt", "twinge", "ache", "sore", "ouch", "agony", "irritation",
        "cramp", "groan", "throb", "sting", "burning", "stabbing", "numb", "stiffness"
    ],
    "positive": [
        "glad", "cheer", "merry", "high", "frolic", "jolly", "light",
        "delight", "excited", "joy", "bliss", "love", "wonder", "sparkle", "smile"
    ],
    "fake": [
        "xyplorbs", "vozzleblat", "zkorkshwag", "quixorplik", "chwopadunk",
        "blibboplix", "glimp", "zrakdorn", "drazzle", "xorbulax", "vrunkeldorp",
        "plimpzog", "skrizzleboot", "hanziblorp", "flibber", "yibber",
        "klompfjort", "tronzok", "snibberplink",
    ]
}

KEY_MAP = {
    'a': 'a', 'r': 'a', '4': 'a', 'kp_4': 'a',  # Real Word inputs
    'l': 'l', 'f': 'l', '6': 'l', 'kp_6': 'l',  # Fake Word inputs
}

all_trials = []
for cat, words in word_pool.items():
    for word in words:
        correct_key = 'l' if cat == 'fake' else 'a'
        all_trials.append((word, correct_key, cat.capitalize()))

random.shuffle(all_trials)

class LexicalExperiment:
    def __init__(self, root):
        self.root = root
        self.root.title("Lexical Decision Task")
        self.root.geometry("1000x800")
        self.root.configure(bg="white")

        self.results = []
        self.trial_index = 0
        self.start_time = 0
        self.is_accepting_input = False
        self.experiment_started = False

        self.instr_label = tk.Label(
            root,
            text="REAL: [A][R][4][Green] | FAKE: [L][F][6][Red]",
            fg="gray", bg="white", font=("Arial", 14)
        )
        self.instr_label.pack(pady=20)

        instructions = (
            "LEXICAL TASK\n\n"
            "You will see some words. Some are real English words\n"
            "and some are not.\n\n"
            "Push either the [A][R][4][Green] keys if it is REAL\nPush either the [L][F][6][Red] keys if it is NOT.\n"
            "Respond as quickly as possible.\n\n"
            "Press SPACE to begin."
        )

        self.display_label = tk.Label(
            root,
            text=instructions,
            fg="black", bg="white", font=("Arial", 24), wraplength=900, justify="center"
        )
        self.display_label.pack(expand=True)

        self.root.bind("<Key>", self.process_keypress)

    def process_keypress(self, event):
        key = event.char.lower()
        keysym = event.keysym.lower()

        if key == 'q':
            self.end_experiment()
            return

        if not self.experiment_started:
            if keysym == 'space' or key == ' ':
                self.experiment_started = True
                self.run_next_trial()
            return

        if self.is_accepting_input:
            user_choice = KEY_MAP.get(key) or KEY_MAP.get(keysym)

            if user_choice:
                rt = (time.time() - self.start_time) * 1000
                stim, correct_key, cond = all_trials[self.trial_index]

                accuracy = 1 if user_choice == correct_key else 0
                self.results.append((cond, rt, accuracy))

                self.is_accepting_input = False
                self.trial_index += 1

                self.display_label.config(text="")
                self.root.after(400, self.run_next_trial)

    def run_next_trial(self):
        if self.trial_index >= len(all_trials):
            self.end_experiment()
            return

        self.display_label.config(text="+", font=("Arial", 80), fg="gray")
        self.root.after(700, self.show_stimulus)

    def show_stimulus(self):
        stim_text, _, _ = all_trials[self.trial_index]
        self.display_label.config(text=stim_text, font=("Arial", 56, "bold"), fg="black")
        self.start_time = time.time()
        self.is_accepting_input = True

    def end_experiment(self):
        self.is_accepting_input = False
        self.root.unbind("<Key>")
        for widget in self.root.winfo_children():
            widget.destroy()
        self.show_results_page()

    def show_results_page(self):
        res_frame = tk.Frame(self.root, bg="white")
        res_frame.pack(expand=True, fill="both")

        tk.Label(res_frame, text="TASK COMPLETE", fg="black", bg="white", font=("Arial", 32, "bold")).pack(pady=30)

        header = f"{'Category':<15} | {'Avg RT (ms)':<15} | {'Accuracy'}"
        tk.Label(res_frame, text=header, fg="black", bg="white", font=("Courier", 16, "bold")).pack()
        tk.Label(res_frame, text="-" * 55, fg="black", bg="white", font=("Courier", 16)).pack()

        categories = ["Fake", "Depression", "Pain", "Positive"]
        for cond_name in categories:
            data = [r for r in self.results if r[0] == cond_name]
            if not data: continue

            correct_rts = [r[1] for r in data if r[2] == 1]
            avg_rt = sum(correct_rts) / len(correct_rts) if correct_rts else 0
            acc_count = sum(r[2] for r in data)
            total = len(data)

            row = f"{cond_name:<15} | {avg_rt:<15.2f} | {acc_count}/{total}"
            tk.Label(res_frame, text=row, fg="black", bg="white", font=("Courier", 16)).pack(pady=5)

        tk.Button(
            res_frame, text="CLOSE TASK", font=("Arial", 14),
            command=self.root.destroy, bg="black", fg="white", padx=20
        ).pack(pady=40)

if __name__ == "__main__":
    root = tk.Tk()
    app = LexicalExperiment(root)
    root.mainloop()