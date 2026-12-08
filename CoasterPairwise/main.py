# rollercoaster pairwise ranking app
from functools import cmp_to_key
import random
import math
import tkinter as tk
import re

# store past decisions outside the function to prevent repeat questions
match_cache = {}
# history list to enable undo
history = []
# track list size for progress estimation
total_coasters = 0

# exit clause
class UndoException(Exception):
    pass

# themes
BG_COLOUR = "#2b2b2b"
BOX_COLOUR = "#3c3c3c"
TEXT_COLOUR = "#D3D3D3"
MAIN_FONT = "Segoe UI"

# gui setup
root = tk.Tk()
root.title("Rollercoaster Ranking App")
root.geometry("600x500")
root.minsize(600, 500)
root.configure(bg=BG_COLOUR)

user_choice = tk.StringVar()

def clear_window():
    for widget in root.winfo_children():
        widget.destroy()


# input function
def get_coasters(coaster_input):
    # Turn any new lines into commas so both Enter and commas work!
    normalised_input = coaster_input.replace("\n", ",")
    coasters = []
    for coaster in normalised_input.split(","):
        clean_name = re.sub(r"^(?:#?\d+(?:[\.\)\]:\-]\s+|\t+)|[-•*]\s+)", "", coaster.strip()).strip()
        if clean_name and clean_name not in coasters:
            coasters.append(clean_name)

    return coasters

# main comparison work
def compare_coasters(coaster1, coaster2):
    # check if question has already been answered
    if (coaster1, coaster2) in match_cache:
        return match_cache[(coaster1, coaster2)]

    # checking reverse too
    if (coaster2, coaster1) in match_cache:
        return -match_cache[(coaster2, coaster1)]

    # draw the matchup screen
    clear_window()

    # progress estimation
    max_steps = max(1, total_coasters * math.ceil(math.log2(total_coasters)) - total_coasters + 1)
    percent = min(99, int((len(history) / max_steps) * 100))
    tk.Label(root, text=f"Progress: ~{percent}%", bg=BG_COLOUR, fg="gray", font=(MAIN_FONT, 10)).pack(pady=(25, 5))

    tk.Label(root, text="Which Rollercoaster Do You Prefer?",bg=BG_COLOUR, fg=TEXT_COLOUR, font=(MAIN_FONT, 14, "bold")).pack(pady=(40, 20))

    tk.Button(
        root, text=coaster1, width=30, height=2, font=(MAIN_FONT, 12), bg=BOX_COLOUR, fg=TEXT_COLOUR,
        command=lambda: user_choice.set("1")
    ).pack(pady=10)

    tk.Button(
        root, text=coaster2, width=30, height=2, font=(MAIN_FONT, 12), bg=BOX_COLOUR, fg=TEXT_COLOUR,
        command=lambda: user_choice.set("2")
    ).pack(pady=10)

    if history:
        tk.Button(
            root, text="Undo last vote?", font=(MAIN_FONT, 10), bg=BOX_COLOUR, fg=TEXT_COLOUR,
            command=lambda: user_choice.set("u")
        ).pack(pady=(25, 10))

    # pause here until one of the buttons sets user_choice
    user_choice.set("")
    root.wait_variable(user_choice)
    choice = user_choice.get()

    if choice == "u":
        last_pair = history.pop()
        del match_cache[last_pair]
        raise UndoException()

    result = -1 if choice == "1" else 1
    match_cache[(coaster1, coaster2)] = result
    history.append((coaster1, coaster2))
    return result

# clears and sorts tidy in a single function
def run_full_sorting(coasters):
    global total_coasters
    total_coasters = len(coasters)
    match_cache.clear()
    history.clear()
    random.shuffle(coasters)

    while True:
        try:
            return sorted(coasters, key=cmp_to_key(compare_coasters))
        except UndoException:
            continue

# main
def main():
    clear_window()
    tk.Label(root, text="Enter All The Rollercoasters You Have Ridden", bg=BG_COLOUR, fg=TEXT_COLOUR, font=(MAIN_FONT, 12, "bold")).pack(pady=(30, 5))
    tk.Label(root, text="New Coaster = New Line", bg=BG_COLOUR, fg="gray").pack(pady=(0, 15))

    text_box = tk.Text(root, height=8, width=50, font=(MAIN_FONT, 11), bg=BOX_COLOUR, fg=TEXT_COLOUR, insertbackground=TEXT_COLOUR, relief="flat")
    text_box.pack(pady=5)

    error_label = tk.Label(root, text="", bg=BG_COLOUR, fg="red")
    error_label.pack(pady=5)

    # live counter label
    count_label = tk.Label(root, text="Unique coasters: 0", bg=BG_COLOUR, fg="gray", font=(MAIN_FONT, 9))
    count_label.pack(pady=(2, 5))

    def update_count(event=None):
        coasters = get_coasters(text_box.get("1.0", tk.END))
        count_label.config(text=f"Unique coasters: {len(coasters)}")

    text_box.bind("<KeyRelease>", update_count)

    def start_ranking():
        raw_text = text_box.get("1.0", tk.END)
        coasters = get_coasters(raw_text)

        if len(coasters) < 2:
            error_label.config(text="You MUST input at least TWO coasters!")
            return

        ranked_coasters = run_full_sorting(coasters)

        clear_window()
        tk.Label(
            root, text="Ranked Coasters:",
            bg=BG_COLOUR, fg=TEXT_COLOUR, font=(MAIN_FONT, 14, "bold")
        ).pack(pady=(20, 10))

        # pins buttons
        btn_frame = tk.Frame(root, bg=BG_COLOUR)
        btn_frame.pack(side=tk.BOTTOM, pady=20)

        formatted_lines = [f"{rank}. {coaster}" for rank, coaster in enumerate(ranked_coasters, 1)]
        full_text = "\n".join(formatted_lines)

        def copy_list():
            root.clipboard_clear()
            root.clipboard_append(full_text)
            copy_btn.config(text="Copied!")
            root.after(1500, lambda: copy_btn.config(text="Copy to Clipboard"))

        copy_btn = tk.Button(
            btn_frame, text="Copy to Clipboard", font=(MAIN_FONT, 11, "bold"),
            bg=BOX_COLOUR, fg=TEXT_COLOUR, command=copy_list
        )
        copy_btn.pack(side=tk.LEFT, padx=8)

        tk.Button(
            btn_frame, text="Start Again", font=(MAIN_FONT, 11),
            bg=BOX_COLOUR, fg=TEXT_COLOUR, command=main
        ).pack(side=tk.LEFT, padx=8)

        # large box
        results_box = tk.Text(
            root, font=(MAIN_FONT, 11), bg=BOX_COLOUR, fg=TEXT_COLOUR,
            padx=15, pady=12, relief="flat", highlightthickness=0
        )
        results_box.insert("1.0", full_text)
        results_box.config(state="disabled")
        results_box.pack(fill=tk.BOTH, expand=True, padx=60, pady=5)

    tk.Button(root, text="Start Ranking", font=(MAIN_FONT, 12, "bold"), bg=BOX_COLOUR, fg=TEXT_COLOUR,  command=start_ranking).pack(pady=15)

if __name__ == "__main__":
    main()
    root.mainloop()