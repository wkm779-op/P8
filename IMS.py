import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime


# Database setup
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('corvit_ims.db')
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                registration_date TEXT
            )
        ''')

        # Teachers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                specialization TEXT,
                hire_date TEXT
            )
        ''')

        # Courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                duration_weeks INTEGER,
                teacher_id INTEGER,
                FOREIGN KEY (teacher_id) REFERENCES teachers (id)
            )
        ''')

        # Enrollment table (many-to-many relationship)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enrollments (
                student_id INTEGER,
                course_id INTEGER,
                enrollment_date TEXT,
                PRIMARY KEY (student_id, course_id),
                FOREIGN KEY (student_id) REFERENCES students (id),
                FOREIGN KEY (course_id) REFERENCES courses (id)
            )
        ''')

        self.conn.commit()


# Abstract Person class
class Person:
    def __init__(self, name, email, phone):
        self.name = name
        self.email = email
        self.phone = phone

    def get_details(self):
        raise NotImplementedError("Subclasses must implement get_details()")


# Student class
class Student(Person):
    def __init__(self, name, email, phone, registration_date=None):
        super().__init__(name, email, phone)
        self.registration_date = registration_date or datetime.now().strftime("%Y-%m-%d")

    def get_details(self):
        return f"Student: {self.name} | Email: {self.email} | Phone: {self.phone} | Registered: {self.registration_date}"


# Teacher class
class Teacher(Person):
    def __init__(self, name, email, phone, specialization, hire_date=None):
        super().__init__(name, email, phone)
        self.specialization = specialization
        self.hire_date = hire_date or datetime.now().strftime("%Y-%m-%d")

    def get_details(self):
        return f"Teacher: {self.name} | Specialization: {self.specialization} | Email: {self.email}"


# Course class
class Course:
    def __init__(self, title, description, duration_weeks, teacher_id=None):
        self.title = title
        self.description = description
        self.duration_weeks = duration_weeks
        self.teacher_id = teacher_id

    def get_details(self, db):
        teacher_name = "Not assigned"
        if self.teacher_id:
            cursor = db.conn.cursor()
            cursor.execute("SELECT name FROM teachers WHERE id=?", (self.teacher_id,))
            result = cursor.fetchone()
            if result:
                teacher_name = result[0]

        return f"Course: {self.title} | Duration: {self.duration_weeks} weeks | Teacher: {teacher_name}"


# Main Application
class IMSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Corvit Institute Management System")
        self.root.geometry("1000x600")
        self.db = Database()

        # Create notebook (tabbed interface)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        # Create frames for each tab
        self.student_frame = ttk.Frame(self.notebook)
        self.teacher_frame = ttk.Frame(self.notebook)
        self.course_frame = ttk.Frame(self.notebook)
        self.report_frame = ttk.Frame(self.notebook)

        self.notebook.add(self.student_frame, text='Students')
        self.notebook.add(self.teacher_frame, text='Teachers')
        self.notebook.add(self.course_frame, text='Courses')
        self.notebook.add(self.report_frame, text='Reports')

        # Initialize each tab
        self.init_student_tab()
        self.init_teacher_tab()
        self.init_course_tab()
        self.init_report_tab()

    def init_student_tab(self):
        # Student form
        ttk.Label(self.student_frame, text="Student Name:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.student_name = ttk.Entry(self.student_frame, width=30)
        self.student_name.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.student_frame, text="Email:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.student_email = ttk.Entry(self.student_frame, width=30)
        self.student_email.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.student_frame, text="Phone:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.student_phone = ttk.Entry(self.student_frame, width=30)
        self.student_phone.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(self.student_frame, text="Add Student", command=self.add_student).grid(row=3, column=0, columnspan=2,
                                                                                          pady=10)

        # Student list
        columns = ('ID', 'Name', 'Email', 'Phone', 'Registration Date')
        self.student_tree = ttk.Treeview(self.student_frame, columns=columns, show='headings')
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=120)
        self.student_tree.grid(row=4, column=0, columnspan=2, padx=5, pady=5)

        # Buttons for student operations
        ttk.Button(self.student_frame, text="Refresh", command=self.refresh_students).grid(row=5, column=0, pady=5)
        ttk.Button(self.student_frame, text="Delete Selected", command=self.delete_student).grid(row=5, column=1,
                                                                                                 pady=5)

        # Load initial data
        self.refresh_students()

    def init_teacher_tab(self):
        # Teacher form
        ttk.Label(self.teacher_frame, text="Teacher Name:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.teacher_name = ttk.Entry(self.teacher_frame, width=30)
        self.teacher_name.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.teacher_frame, text="Email:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.teacher_email = ttk.Entry(self.teacher_frame, width=30)
        self.teacher_email.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.teacher_frame, text="Phone:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.teacher_phone = ttk.Entry(self.teacher_frame, width=30)
        self.teacher_phone.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self.teacher_frame, text="Specialization:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.teacher_specialization = ttk.Entry(self.teacher_frame, width=30)
        self.teacher_specialization.grid(row=3, column=1, padx=5, pady=5)

        ttk.Button(self.teacher_frame, text="Add Teacher", command=self.add_teacher).grid(row=4, column=0, columnspan=2,
                                                                                          pady=10)

        # Teacher list
        columns = ('ID', 'Name', 'Email', 'Phone', 'Specialization', 'Hire Date')
        self.teacher_tree = ttk.Treeview(self.teacher_frame, columns=columns, show='headings')
        for col in columns:
            self.teacher_tree.heading(col, text=col)
            self.teacher_tree.column(col, width=120)
        self.teacher_tree.grid(row=5, column=0, columnspan=2, padx=5, pady=5)

        # Buttons for teacher operations
        ttk.Button(self.teacher_frame, text="Refresh", command=self.refresh_teachers).grid(row=6, column=0, pady=5)
        ttk.Button(self.teacher_frame, text="Delete Selected", command=self.delete_teacher).grid(row=6, column=1,
                                                                                                 pady=5)

        # Load initial data
        self.refresh_teachers()

    def init_course_tab(self):
        # Course form
        ttk.Label(self.course_frame, text="Course Title:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.course_title = ttk.Entry(self.course_frame, width=30)
        self.course_title.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.course_frame, text="Description:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.course_description = ttk.Entry(self.course_frame, width=30)
        self.course_description.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.course_frame, text="Duration (weeks):").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.course_duration = ttk.Entry(self.course_frame, width=30)
        self.course_duration.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self.course_frame, text="Teacher:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.course_teacher = ttk.Combobox(self.course_frame, width=27, state='readonly')
        self.course_teacher.grid(row=3, column=1, padx=5, pady=5)
        self.populate_teacher_combobox()

        ttk.Button(self.course_frame, text="Add Course", command=self.add_course).grid(row=4, column=0, columnspan=2,
                                                                                       pady=10)

        # Course list
        columns = ('ID', 'Title', 'Description', 'Duration', 'Teacher')
        self.course_tree = ttk.Treeview(self.course_frame, columns=columns, show='headings')
        for col in columns:
            self.course_tree.heading(col, text=col)
            self.course_tree.column(col, width=120)
        self.course_tree.grid(row=5, column=0, columnspan=2, padx=5, pady=5)

        # Buttons for course operations
        ttk.Button(self.course_frame, text="Refresh", command=self.refresh_courses).grid(row=6, column=0, pady=5)
        ttk.Button(self.course_frame, text="Delete Selected", command=self.delete_course).grid(row=6, column=1, pady=5)
        ttk.Button(self.course_frame, text="Enroll Student", command=self.enroll_student).grid(row=7, column=0,
                                                                                               columnspan=2, pady=5)

        # Load initial data
        self.refresh_courses()

    def init_report_tab(self):
        # Report options
        ttk.Label(self.report_frame, text="Select Report Type:").grid(row=0, column=0, padx=5, pady=5)

        self.report_type = ttk.Combobox(self.report_frame, values=[
            "All Students",
            "All Teachers",
            "All Courses",
            "Students with Courses",
            "Teachers with Courses"
        ], state='readonly')
        self.report_type.grid(row=0, column=1, padx=5, pady=5)
        self.report_type.set("All Students")

        ttk.Button(self.report_frame, text="Generate Report", command=self.generate_report).grid(row=0, column=2,
                                                                                                 padx=5, pady=5)

        # Report display
        self.report_text = tk.Text(self.report_frame, height=25, width=100)
        self.report_text.grid(row=1, column=0, columnspan=3, padx=5, pady=5)

        # Generate initial report
        self.generate_report()

    def add_student(self):
        name = self.student_name.get()
        email = self.student_email.get()
        phone = self.student_phone.get()

        if not name or not email:
            messagebox.showerror("Error", "Name and Email are required!")
            return

        try:
            student = Student(name, email, phone)
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO students (name, email, phone, registration_date) VALUES (?, ?, ?, ?)",
                (student.name, student.email, student.phone, student.registration_date)
            )
            self.db.conn.commit()
            messagebox.showinfo("Success", "Student added successfully!")
            self.refresh_students()
            self.clear_student_form()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Email already exists!")

    def add_teacher(self):
        name = self.teacher_name.get()
        email = self.teacher_email.get()
        phone = self.teacher_phone.get()
        specialization = self.teacher_specialization.get()

        if not name or not email:
            messagebox.showerror("Error", "Name and Email are required!")
            return

        try:
            teacher = Teacher(name, email, phone, specialization)
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO teachers (name, email, phone, specialization, hire_date) VALUES (?, ?, ?, ?, ?)",
                (teacher.name, teacher.email, teacher.phone, teacher.specialization, teacher.hire_date)
            )
            self.db.conn.commit()
            messagebox.showinfo("Success", "Teacher added successfully!")
            self.refresh_teachers()
            self.clear_teacher_form()
            self.populate_teacher_combobox()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Email already exists!")

    def add_course(self):
        title = self.course_title.get()
        description = self.course_description.get()
        duration = self.course_duration.get()
        teacher_name = self.course_teacher.get()

        if not title or not duration:
            messagebox.showerror("Error", "Title and Duration are required!")
            return

        try:
            duration_weeks = int(duration)
        except ValueError:
            messagebox.showerror("Error", "Duration must be a number!")
            return

        teacher_id = None
        if teacher_name:
            # Get teacher ID from name
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT id FROM teachers WHERE name=?", (teacher_name,))
            result = cursor.fetchone()
            if result:
                teacher_id = result[0]

        course = Course(title, description, duration_weeks, teacher_id)
        cursor = self.db.conn.cursor()
        cursor.execute(
            "INSERT INTO courses (title, description, duration_weeks, teacher_id) VALUES (?, ?, ?, ?)",
            (course.title, course.description, course.duration_weeks, course.teacher_id)
        )
        self.db.conn.commit()
        messagebox.showinfo("Success", "Course added successfully!")
        self.refresh_courses()
        self.clear_course_form()

    def enroll_student(self):
        # Get selected course
        selected_course = self.course_tree.focus()
        if not selected_course:
            messagebox.showerror("Error", "Please select a course first!")
            return

        course_id = self.course_tree.item(selected_course)['values'][0]

        # Get all students
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT id, name FROM students")
        students = cursor.fetchall()

        if not students:
            messagebox.showerror("Error", "No students available!")
            return

        # Create dialog for student selection
        dialog = tk.Toplevel(self.root)
        dialog.title("Enroll Student")
        dialog.geometry("300x200")

        ttk.Label(dialog, text="Select Student:").pack(pady=10)

        student_var = tk.StringVar()
        student_combo = ttk.Combobox(dialog, textvariable=student_var, state='readonly')
        student_combo['values'] = [f"{s[0]} - {s[1]}" for s in students]
        student_combo.pack(pady=10)

        def enroll():
            student_id = student_combo.get().split(' - ')[0]
            try:
                cursor.execute(
                    "INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES (?, ?, ?)",
                    (student_id, course_id, datetime.now().strftime("%Y-%m-%d"))
                )
                self.db.conn.commit()
                messagebox.showinfo("Success", "Student enrolled successfully!")
                dialog.destroy()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Student is already enrolled in this course!")

        ttk.Button(dialog, text="Enroll", command=enroll).pack(pady=10)

    def refresh_students(self):
        # Clear existing data
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)

        # Fetch and display students
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM students")
        for row in cursor.fetchall():
            self.student_tree.insert('', 'end', values=row)

    def refresh_teachers(self):
        # Clear existing data
        for item in self.teacher_tree.get_children():
            self.teacher_tree.delete(item)

        # Fetch and display teachers
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT * FROM teachers")
        for row in cursor.fetchall():
            self.teacher_tree.insert('', 'end', values=row)

    def refresh_courses(self):
        # Clear existing data
        for item in self.course_tree.get_children():
            self.course_tree.delete(item)

        # Fetch and display courses with teacher names
        cursor = self.db.conn.cursor()
        cursor.execute('''
            SELECT c.id, c.title, c.description, c.duration_weeks, t.name 
            FROM courses c 
            LEFT JOIN teachers t ON c.teacher_id = t.id
        ''')
        for row in cursor.fetchall():
            self.course_tree.insert('', 'end', values=row)

    def delete_student(self):
        selected = self.student_tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select a student to delete!")
            return

        student_id = self.student_tree.item(selected)['values'][0]
        student_name = self.student_tree.item(selected)['values'][1]

        if messagebox.askyesno("Confirm", f"Are you sure you want to delete {student_name}?"):
            cursor = self.db.conn.cursor()
            # First delete enrollments
            cursor.execute("DELETE FROM enrollments WHERE student_id=?", (student_id,))
            # Then delete student
            cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
            self.db.conn.commit()
            self.refresh_students()

    def delete_teacher(self):
        selected = self.teacher_tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select a teacher to delete!")
            return

        teacher_id = self.teacher_tree.item(selected)['values'][0]
        teacher_name = self.teacher_tree.item(selected)['values'][1]

        if messagebox.askyesno("Confirm", f"Are you sure you want to delete {teacher_name}?"):
            cursor = self.db.conn.cursor()
            # First remove teacher from courses
            cursor.execute("UPDATE courses SET teacher_id=NULL WHERE teacher_id=?", (teacher_id,))
            # Then delete teacher
            cursor.execute("DELETE FROM teachers WHERE id=?", (teacher_id,))
            self.db.conn.commit()
            self.refresh_teachers()
            self.refresh_courses()
            self.populate_teacher_combobox()

    def delete_course(self):
        selected = self.course_tree.focus()
        if not selected:
            messagebox.showerror("Error", "Please select a course to delete!")
            return

        course_id = self.course_tree.item(selected)['values'][0]
        course_title = self.course_tree.item(selected)['values'][1]

        if messagebox.askyesno("Confirm", f"Are you sure you want to delete {course_title}?"):
            cursor = self.db.conn.cursor()
            # First delete enrollments
            cursor.execute("DELETE FROM enrollments WHERE course_id=?", (course_id,))
            # Then delete course
            cursor.execute("DELETE FROM courses WHERE id=?", (course_id,))
            self.db.conn.commit()
            self.refresh_courses()

    def populate_teacher_combobox(self):
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT name FROM teachers")
        teachers = [row[0] for row in cursor.fetchall()]
        self.course_teacher['values'] = teachers

    def generate_report(self):
        report_type = self.report_type.get()
        cursor = self.db.conn.cursor()
        self.report_text.delete(1.0, tk.END)

        if report_type == "All Students":
            cursor.execute("SELECT * FROM students")
            students = cursor.fetchall()
            self.report_text.insert(tk.END, "ALL STUDENTS\n")
            self.report_text.insert(tk.END, "=" * 50 + "\n")
            for student in students:
                self.report_text.insert(tk.END,
                                        f"ID: {student[0]}, Name: {student[1]}, Email: {student[2]}, Phone: {student[3]}, Registered: {student[4]}\n")

        elif report_type == "All Teachers":
            cursor.execute("SELECT * FROM teachers")
            teachers = cursor.fetchall()
            self.report_text.insert(tk.END, "ALL TEACHERS\n")
            self.report_text.insert(tk.END, "=" * 50 + "\n")
            for teacher in teachers:
                self.report_text.insert(tk.END,
                                        f"ID: {teacher[0]}, Name: {teacher[1]}, Email: {teacher[2]}, Phone: {teacher[3]}, Specialization: {teacher[4]}, Hired: {teacher[5]}\n")

        elif report_type == "All Courses":
            cursor.execute('''
                SELECT c.id, c.title, c.description, c.duration_weeks, t.name 
                FROM courses c 
                LEFT JOIN teachers t ON c.teacher_id = t.id
            ''')
            courses = cursor.fetchall()
            self.report_text.insert(tk.END, "ALL COURSES\n")
            self.report_text.insert(tk.END, "=" * 50 + "\n")
            for course in courses:
                self.report_text.insert(tk.END,
                                        f"ID: {course[0]}, Title: {course[1]}, Description: {course[2]}, Duration: {course[3]} weeks, Teacher: {course[4] or 'Not assigned'}\n")

        elif report_type == "Students with Courses":
            cursor.execute('''
                SELECT s.name, c.title, t.name, e.enrollment_date
                FROM students s
                JOIN enrollments e ON s.id = e.student_id
                JOIN courses c ON e.course_id = c.id
                LEFT JOIN teachers t ON c.teacher_id = t.id
                ORDER BY s.name
            ''')
            enrollments = cursor.fetchall()
            self.report_text.insert(tk.END, "STUDENTS WITH COURSES\n")
            self.report_text.insert(tk.END, "=" * 50 + "\n")
            for enrollment in enrollments:
                self.report_text.insert(tk.END,
                                        f"Student: {enrollment[0]}, Course: {enrollment[1]}, Teacher: {enrollment[2] or 'Not assigned'}, Enrolled: {enrollment[3]}\n")

        elif report_type == "Teachers with Courses":
            cursor.execute('''
                SELECT t.name, c.title, COUNT(e.student_id) as student_count
                FROM teachers t
                JOIN courses c ON t.id = c.teacher_id
                LEFT JOIN enrollments e ON c.id = e.course_id
                GROUP BY t.name, c.title
                ORDER BY t.name
            ''')
            assignments = cursor.fetchall()
            self.report_text.insert(tk.END, "TEACHERS WITH COURSES\n")
            self.report_text.insert(tk.END, "=" * 50 + "\n")
            for assignment in assignments:
                self.report_text.insert(tk.END,
                                        f"Teacher: {assignment[0]}, Course: {assignment[1]}, Students: {assignment[2]}\n")

    def clear_student_form(self):
        self.student_name.delete(0, tk.END)
        self.student_email.delete(0, tk.END)
        self.student_phone.delete(0, tk.END)

    def clear_teacher_form(self):
        self.teacher_name.delete(0, tk.END)
        self.teacher_email.delete(0, tk.END)
        self.teacher_phone.delete(0, tk.END)
        self.teacher_specialization.delete(0, tk.END)

    def clear_course_form(self):
        self.course_title.delete(0, tk.END)
        self.course_description.delete(0, tk.END)
        self.course_duration.delete(0, tk.END)
        self.course_teacher.set('')


# Main function
if __name__ == "__main__":
    root = tk.Tk()
    app = IMSApp(root)
    root.mainloop()