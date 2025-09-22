import tkinter as tk
from tkinter import ttk, messagebox

# Dictionary to store student records (ID as key)
student_records = {}

# Function to add or update student
def add_or_update_student():
    student_id = entry_id.get().strip()
    name = entry_name.get().strip()
    course = entry_course.get().strip()
    duration = entry_duration.get().strip()
    fee = entry_fee.get().strip()
    mode = mode_var.get().strip()

    if not all([student_id, name, course, duration, fee, mode]):
        messagebox.showwarning("Input Error", "All fields must be filled!")
        return

    if student_id in student_records and not is_editing.get():
        messagebox.showerror("Duplicate ID", f"Student ID {student_id} already exists.")
        return

    student_records[student_id] = (name, course, duration, fee, mode)

    refresh_table()
    clear_fields()

# Function to refresh the Treeview
def refresh_table():
    for row in tree.get_children():
        tree.delete(row)
    for sid, data in student_records.items():
        tree.insert('', 'end', values=(sid, *data))

# Function to delete selected student
def delete_student():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showwarning("Select Student", "Please select a student to delete.")
        return
    values = tree.item(selected_item[0], 'values')
    student_id = values[0]
    if student_id in student_records:
        del student_records[student_id]
        refresh_table()
        clear_fields()

# Function to search student by ID
def search_student():
    student_id = entry_id.get().strip()
    if not student_id:
        messagebox.showinfo("Input Needed", "Enter Student ID to search.")
        return
    student = student_records.get(student_id)
    if student:
        entry_name.delete(0, tk.END)
        entry_name.insert(0, student[0])

        entry_course.delete(0, tk.END)
        entry_course.insert(0, student[1])

        entry_duration.delete(0, tk.END)
        entry_duration.insert(0, student[2])

        entry_fee.delete(0, tk.END)
        entry_fee.insert(0, student[3])

        mode_var.set(student[4])
        is_editing.set(True)
    else:
        messagebox.showerror("Not Found", f"No record found for ID {student_id}.")

# Function to load selected row into input fields for editing
def on_row_select(event):
    selected = tree.selection()
    if not selected:
        return
    values = tree.item(selected[0])['values']
    if not values:
        return
    entry_id.delete(0, tk.END)
    entry_id.insert(0, values[0])

    entry_name.delete(0, tk.END)
    entry_name.insert(0, values[1])

    entry_course.delete(0, tk.END)
    entry_course.insert(0, values[2])

    entry_duration.delete(0, tk.END)
    entry_duration.insert(0, values[3])

    entry_fee.delete(0, tk.END)
    entry_fee.insert(0, values[4])

    mode_var.set(values[5])
    is_editing.set(True)

# Function to clear input fields
def clear_fields():
    entry_id.delete(0, tk.END)
    entry_name.delete(0, tk.END)
    entry_course.delete(0, tk.END)
    entry_duration.delete(0, tk.END)
    entry_fee.delete(0, tk.END)
    mode_var.set("Online")
    is_editing.set(False)

# GUI Window
root = tk.Tk()
root.title("Student Management System")
root.geometry("900x600")

is_editing = tk.BooleanVar(value=False)

# Title
title = tk.Label(root, text="Student Management System", font=("Arial", 24, "bold"), fg="blue")
title.pack(pady=20)

# Form Frame
form_frame = tk.Frame(root)
form_frame.pack(pady=10)

# Student ID
tk.Label(form_frame, text="Student ID").grid(row=0, column=0, padx=10, pady=5, sticky='e')
entry_id = tk.Entry(form_frame)
entry_id.grid(row=0, column=1, padx=10, pady=5)

# Student Name
tk.Label(form_frame, text="Student Name").grid(row=1, column=0, padx=10, pady=5, sticky='e')
entry_name = tk.Entry(form_frame)
entry_name.grid(row=1, column=1, padx=10, pady=5)

# Course
tk.Label(form_frame, text="Course").grid(row=2, column=0, padx=10, pady=5, sticky='e')
entry_course = tk.Entry(form_frame)
entry_course.grid(row=2, column=1, padx=10, pady=5)

# Duration
tk.Label(form_frame, text="Duration").grid(row=3, column=0, padx=10, pady=5, sticky='e')
entry_duration = tk.Entry(form_frame)
entry_duration.grid(row=3, column=1, padx=10, pady=5)

# Fee
tk.Label(form_frame, text="Fee").grid(row=4, column=0, padx=10, pady=5, sticky='e')
entry_fee = tk.Entry(form_frame)
entry_fee.grid(row=4, column=1, padx=10, pady=5)

# Mode (Online/Offline)
tk.Label(form_frame, text="Mode").grid(row=5, column=0, padx=10, pady=5, sticky='e')
mode_var = tk.StringVar(value="Online")
mode_menu = ttk.Combobox(form_frame, textvariable=mode_var, values=["Online", "Offline"], state="readonly")
mode_menu.grid(row=5, column=1, padx=10, pady=5)

# Buttons
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(button_frame, text="Add / Update", command=add_or_update_student, bg="green", fg="white", width=15).grid(row=0, column=0, padx=10)
tk.Button(button_frame, text="Delete", command=delete_student, bg="red", fg="white", width=15).grid(row=0, column=1, padx=10)
tk.Button(button_frame, text="Search by ID", command=search_student, bg="blue", fg="white", width=15).grid(row=0, column=2, padx=10)
tk.Button(button_frame, text="Clear", command=clear_fields, bg="gray", fg="white", width=15).grid(row=0, column=3, padx=10)

# Treeview to show student records
columns = ("ID", "Name", "Course", "Duration", "Fee", "Mode")
tree = ttk.Treeview(root, columns=columns, show='headings')
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130, anchor='center')
tree.pack(pady=20, fill=tk.X, padx=20)

tree.bind("<<TreeviewSelect>>", on_row_select)

# Run the GUI loop
root.mainloop()
