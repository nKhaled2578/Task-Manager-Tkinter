import tkinter as tk  # We used tkinter library on our project's GUI
from tkinter import messagebox  # Allows us to show error messages and alerts to the user
from datetime import datetime  # Used to validate date/time formats correctly

# -----------------------------------------------------------------------------------------------------------------
# 1. Colors & Fonts & Setup
# -----------------------------------------------------------------------------------------------------------------
BG_COLOR = "#1e1e2e"
CARD_COLOR = "#313244"
INPUT_BG = "#45475a"
TEXT_COLOR = "#ffffff"
LABEL_COLOR = "#ffffff"
ACCENT_COLOR = "#cba6f7"
DELETE_COLOR = "#f38ba8"

FONT_TITLE = ("Century Gothic", 20, "bold")
FONT_TEXT = ("Century Gothic", 10, "bold")

# ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
# Here we put the color codes into variables to use it as many times as we need in our code
# without typing the color code or the font name each time
# ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

root = tk.Tk()  # Create the main window for the app
root.title("Task Manager")  # Set the name of the app at the top
root.geometry("500x750")  # Set the window size (width x height)
root.configure(bg=BG_COLOR)  # Change the background color
root.resizable(True, True)

tasks = []  # List to store all task data

# This list helps us map listbox lines to the real task index (so delete works correctly)
line_to_task_index = []

# -----------------------------------------------------------------------------------------------------------------
# 2. FUNCTIONS
# -----------------------------------------------------------------------------------------------------------------

def check_format(user_input):  # Basic character check (kept for your original style)
    # This function checks if the user typed weird symbols.
    allowed_characters = "0123456789-/: "  # List of numbers and symbols allowed
    for char in user_input:  # Check every character in the text
        if char not in allowed_characters:
            return False
    return True


def validate_date(date_str):
    # Accept multiple date formats and normalize to YYYY-MM-DD
    date_str = date_str.strip()

    formats = [
        "%Y-%m-%d",  # 2007-02-01
        "%Y/%m/%d",  # 2007/02/01
        "%d/%m/%Y",  # 01/02/2007
        "%d-%m-%Y",  # 01-02-2007
    ]

    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.strftime("%Y-%m-%d")
        except ValueError:
            pass

    return None



def validate_time(time_str):
    # Validates time format strictly as HH:MM
    # Returns normalized time string or None if invalid
    try:
        dt = datetime.strptime(time_str.strip(), "%H:%M")
        return dt.strftime("%H:%M")
    except ValueError:
        return None


def is_end_after_start(start_str, end_str):
    # Checks that end time is after start time
    try:
        start_dt = datetime.strptime(start_str, "%H:%M")
        end_dt = datetime.strptime(end_str, "%H:%M")
        return end_dt > start_dt
    except ValueError:
        return False


def update_list():
    # This function refreshes the screen to show the tasks.
    task_list.delete(0, tk.END)  # Remove everything currently on the screen
    line_to_task_index.clear()

    for idx, task in enumerate(tasks):  # Loop through every task in our list
        # Priority icon
        icon = "🟡"  # Default: Medium
        if task['priority'] == "High":
            icon = "🔴"
        elif task['priority'] == "Low":
            icon = "🟢"

        # Add the title and icon to the screen
        task_list.insert(tk.END, f" {icon}  {task['title']}")
        line_to_task_index.append(idx)

        # Add the date and time details
        task_list.insert(tk.END, f"       📅 {task['date']}    ⏰ {task['start']} - {task['end']}")
        line_to_task_index.append(idx)

        # Add an empty line for better spacing
        task_list.insert(tk.END, "")
        line_to_task_index.append(None)


def load_tasks():
    # This function reads the file to get your saved tasks back when you start the app.
    try:
        with open("tasks.txt", "r", encoding="utf-8") as file:  # Open the file to read data
            for line in file:  # Read every line in the file
                parts = line.strip().split("|")  # Split the line into parts using '|'
                if len(parts) == 5:  # Make sure we have all 5 pieces of info
                    tasks.append({  # Add the task to our list we made before named as tasks using append() function
                        "title": parts[0], "date": parts[1],
                        "start": parts[2], "end": parts[3], "priority": parts[4]
                    })
        update_list()  # Update the screen with the new data
    except FileNotFoundError:  # If the file is not found
        pass  # Do nothing (it is okay if it is the first time)


def save_tasks():
    # This function saves your list into a text file so you don't lose data.
    with open("tasks.txt", "w", encoding="utf-8") as file:  # Open the file to write (clears old data)
        for task in tasks:  # Go through every task in the list
            # Write all task details in one line separated by '|'
            file.write(f"{task['title']}|{task['date']}|{task['start']}|{task['end']}|{task['priority']}\n")


def show_agenda():
    # This function opens a new window to show tasks for upcoming tasks.
    window = tk.Toplevel(root)  # Create a new pop-up window
    window.title("Agenda")  # Name of the new window
    window.geometry("400x420")  # Set size of the new window
    window.configure(bg=BG_COLOR)  # Set background color

    target_date = date_entry.get().strip()  # Get the date the user typed to search for

    # Show a title label in the new window
    tk.Label(window, text="Up-Coming Plans", font=FONT_TITLE, bg=BG_COLOR, fg=ACCENT_COLOR).pack(pady=10)

    # If user typed a date, validate it (so agenda filter doesn't accept random text)
    if target_date != "":
        normalized = validate_date(target_date)
        if normalized is None:
            messagebox.showerror("Error", "Agenda date must be YYYY-MM-DD (example: 2026-01-18).")
            window.destroy()
            return
        target_date = normalized

    found = False  # A flag to check if we found any tasks
    for task in tasks:  # Loop through all tasks
        # Check if the task date matches the date user wants (or if user left it empty)
        if target_date == "" or task["date"] == target_date:
            found = True  # If We found a task
            frame = tk.Frame(window, bg=CARD_COLOR)  # Create a card for this task
            frame.pack(fill="x", padx=10, pady=5)

            # Priority icon
            icon = "🟡"
            if task["priority"] == "High":
                icon = "🔴"
            elif task["priority"] == "Low":
                icon = "🟢"

            # Show the task title
            tk.Label(
                frame,
                text=f"{icon} {task['title']}",
                font=FONT_TEXT,
                bg=CARD_COLOR,
                fg="white"
            ).pack(anchor="w", padx=5, pady=(6, 0))

            # Show the task date & time
            tk.Label(
                frame,
                text=f"📅 {task['date']}    ⏰ {task['start']} - {task['end']}",
                font=("Arial", 9),
                bg=CARD_COLOR,
                fg=DELETE_COLOR
            ).pack(anchor="w", padx=5, pady=(0, 6))

    # If no tasks were found, show a message
    if not found:
        tk.Label(window, text="No tasks found!", bg=BG_COLOR, fg="gray").pack(pady=15)


def add_task():
    # This function takes what you typed and adds it to the list as a new task.

    # Get the text from all the input boxes
    _title = title_entry.get().strip()
    _data = date_entry.get().strip()
    _start_time = start_entry.get().strip()
    _end_time = end_entry.get().strip()
    _priority = priority_var.get()

    # Check if Title or Date boxes are empty
    if _title == "" or _data == "" or _start_time == "" or _end_time == "":
        messagebox.showerror("Error", "Please fill all fields!")  # Show error popup
        return

    # Keep your original quick character check (but we will ALSO do real validation)
    if check_format(_data) == False:
        messagebox.showerror("Error", "Date must contain numbers and (- /) only!")
        return

    if check_format(_start_time) == False or check_format(_end_time) == False:
        messagebox.showerror("Error", "Time must contain numbers and (:) only!")
        return

    # Real validation: Date must be YYYY-MM-DD
    normalized_date = validate_date(_data)
    if normalized_date is None:
        messagebox.showerror("Error", "Date format must be YYYY-MM-DD (example: 2026-01-18).")
        return

    # Real validation: Time must be HH:MM
    normalized_start = validate_time(_start_time)
    normalized_end = validate_time(_end_time)
    if normalized_start is None or normalized_end is None:
        messagebox.showerror("Error", "Time format must be HH:MM (example: 09:30).")
        return

    # Logical check: end must be after start
    if not is_end_after_start(normalized_start, normalized_end):
        messagebox.showerror("Error", "End time must be after start time.")
        return

    # If all is good add the new task to our list
    tasks.append({
        "title": _title,
        "date": normalized_date,
        "start": normalized_start,
        "end": normalized_end,
        "priority": _priority
    })

    save_tasks()  # Save the new list to the file
    update_list()  # Refresh the screen to show the new task

    # Here we will clear all input boxes so they are ready for the next task
    title_entry.delete(0, tk.END)  # tk.END here is a constant in tkinter library represents the position after
    # the last item or character (The very end)
    date_entry.delete(0, tk.END)
    start_entry.delete(0, tk.END)
    end_entry.delete(0, tk.END)


def delete_task():
    # This function removes a task when you click on it and press the Delete button.
    selected_index = task_list.curselection()  # Find which line the user clicked on
    if selected_index:
        line_index = selected_index[0]

        # Use our mapping (safer than dividing by 3)
        if line_index < len(line_to_task_index):
            index = line_to_task_index[line_index]
        else:
            index = None

        # If user clicked the empty spacer line, do nothing
        if index is None:
            return

        if 0 <= index < len(tasks):  # Make sure the number is valid
            tasks.pop(index)  # Remove the task from the list
            save_tasks()  # Save the updated list to file
            update_list()  # Refresh screen to remove it visually


# -----------------------------------------------------------------------------------------------------------------
# 3. GUI LAYOUT
# -----------------------------------------------------------------------------------------------------------------

# (Header)
header_frame = tk.Frame(root, bg=BG_COLOR)
header_frame.pack(pady=30)  # Add space around the header (30 pixels)
tk.Label(header_frame, text="MY TASKS", font=FONT_TITLE, bg=BG_COLOR, fg=ACCENT_COLOR).pack()
tk.Label(header_frame, text="Simple & Productive", font=("Century Gothic", 10), bg=BG_COLOR, fg="gray").pack()

# (Input Frame)
input_frame = tk.Frame(root, bg=CARD_COLOR, padx=20, pady=20)
input_frame.pack(padx=20, fill="x")  # Make the frame fill the width


def create_entry(parent, text):
    # A helper function to create styled text boxes quickly
    tk.Label(parent, text=text, bg=CARD_COLOR, fg=LABEL_COLOR, font=("Century Gothic", 9, "bold")).pack(anchor="w",
                                                                                                        pady=(5, 0))
    entry = tk.Entry(parent, font=FONT_TEXT, bg=INPUT_BG, fg="white", relief="flat")
    entry.pack(fill="x", pady=(0, 10), ipady=5)
    return entry  # Return the box so we can use it


title_entry = create_entry(input_frame, "TASK TITLE")
date_entry = create_entry(input_frame, "DATE (YYYY-MM-DD)")

# (Time Section)
time_frame = tk.Frame(input_frame, bg=CARD_COLOR)  # A container for both times
time_frame.pack(fill="x", pady=5)

start_frame = tk.Frame(time_frame, bg=CARD_COLOR)
start_frame.pack(side="left", expand=True, fill="x")  # Put on the Left side
tk.Label(start_frame, text="START TIME", bg=CARD_COLOR, fg=LABEL_COLOR, font=("Century Gothic", 9, "bold")).pack(
    anchor="w")
start_entry = tk.Entry(start_frame, font=FONT_TEXT, bg=INPUT_BG, fg="white", relief="flat")
start_entry.pack(fill="x", pady=(0, 5), ipady=5)

end_frame = tk.Frame(time_frame, bg=CARD_COLOR)
end_frame.pack(side="left", expand=True, fill="x", padx=(15, 0))  # Put on the Left (next to Start)
tk.Label(end_frame, text="END TIME", bg=CARD_COLOR, fg=LABEL_COLOR, font=("Century Gothic", 9, "bold")).pack(anchor="w")
end_entry = tk.Entry(end_frame, font=FONT_TEXT, bg=INPUT_BG, fg="white", relief="flat")
end_entry.pack(fill="x", pady=(0, 5), ipady=5)

# (Priority)
tk.Label(input_frame, text="PRIORITY", bg=CARD_COLOR, fg=LABEL_COLOR, font=("Century Gothic", 9, "bold")).pack(
    anchor="w", pady=(5, 0))
priority_var = tk.StringVar()
priority_var.set("Medium")  # Set default choice to "Medium"

priority_menu = tk.OptionMenu(input_frame, priority_var, "High", "Medium", "Low")
priority_menu.config(bg=INPUT_BG, fg="white", font=FONT_TEXT, highlightthickness=0, relief="flat")
priority_menu["menu"].config(bg=INPUT_BG, fg="white")
priority_menu.pack(fill="x", pady=5)

# (Buttons)
btn_frame = tk.Frame(root, bg=BG_COLOR)
btn_frame.pack(pady=20)


def create_btn(text, command, color):
    # Helper function to design buttons
    return tk.Button(btn_frame, text=text, command=command, bg=color, fg="#1e1e2e",
                     font=FONT_TEXT, relief="flat", padx=20, pady=5)


create_btn("ADD TASK", add_task, ACCENT_COLOR).pack(side="left", padx=5)
create_btn("AGENDA", show_agenda, "white").pack(side="left", padx=5)
create_btn("DELETE", delete_task, DELETE_COLOR).pack(side="left", padx=5)

# (Listbox & Scrollbar)
list_frame = tk.Frame(root, bg=CARD_COLOR, padx=5, pady=5)
list_frame.pack(padx=20, fill="both", expand=True, pady=(0, 20))

scrollbar = tk.Scrollbar(list_frame)
scrollbar.pack(side="right", fill="y")

task_list = tk.Listbox(list_frame, font=FONT_TEXT, bg=INPUT_BG, fg="white",
                       selectbackground=ACCENT_COLOR, selectforeground="#1e1e2e",
                       relief="flat", height=10, yscrollcommand=scrollbar.set)
task_list.pack(side="left", fill="both", expand=True)

scrollbar.config(command=task_list.yview)

# -----------------------------------------------------------------------------------------------------------------
# 4. INITIALIZATION
# -----------------------------------------------------------------------------------------------------------------
load_tasks()  # Load saved tasks from the file when the app starts
update_list()  # Refresh list after loading
root.mainloop()  # Start the app and keep the window open to listen for clicks
