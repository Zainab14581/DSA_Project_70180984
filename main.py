import customtkinter as ctk
from tkinter import messagebox

# =====================================================
# 1. APPLICATION CONFIGURATION
# =====================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Smart University Helpdesk")
app.geometry("1200x750")
app.minsize(1000, 650)

# Colors
BLUE = "#2563EB"
DARK_BLUE = "#1E3A8A"
WHITE = "#FFFFFF"
BG = "#F1F5F9"
TEXT = "#1E293B"
GRAY = "#64748B"
GREEN = "#059669"
RED = "#DC2626"
ORANGE = "#D97706"
PURPLE = "#7C3AED"

# Lists used in more than one place (change them here only once)
DEPARTMENTS = [
    "Computer Science",
    "Software Engineering",
    "Information Technology",
    "Electrical Engineering",
    "Business Administration",
]

SERVICES = [
    "IT Support",
    "Fee Department",
    "Examination Office",
    "Admission Office",
    "General Inquiry",
]

PLACEHOLDER = "Describe your problem here..."

# Color of each request status
STATUS_COLORS = {
    "Waiting": ORANGE,
    "In Service": BLUE,
    "Completed": GREEN,
}


# =====================================================
# 2. DATA STRUCTURE 1: HASH TABLE
#    Used for student registration and searching
# =====================================================

class HashTable:

    def __init__(self, size=50):
        self.size = size
        self.table = [[] for _ in range(size)]  # each bucket is a list
        self.count = 0

    def hash_function(self, student_id):
        # Turn the ID into a bucket number
        return sum(ord(char) for char in student_id) % self.size

    def insert(self, student):
        index = self.hash_function(student["id"])

        # Do not allow duplicate IDs
        for existing in self.table[index]:
            if existing["id"] == student["id"]:
                return False

        self.table[index].append(student)
        self.count += 1
        return True

    def search(self, student_id):
        index = self.hash_function(student_id)

        for student in self.table[index]:
            if student["id"] == student_id:
                return student

        return None

    def delete(self, student_id):
        index = self.hash_function(student_id)

        for student in self.table[index]:
            if student["id"] == student_id:
                self.table[index].remove(student)
                self.count -= 1
                return True

        return False

    def get_all(self):
        result = []

        for bucket in self.table:
            for student in bucket:
                result.append(student)

        return result


# =====================================================
# 3. DATA STRUCTURE 2: QUEUE USING LINKED LIST
#    FIFO = First In, First Out
# =====================================================

class Node:

    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedQueue:

    def __init__(self):
        self.front = None
        self.rear = None
        self.size = 0

    def enqueue(self, data):
        new_node = Node(data)

        if self.rear is None:
            self.front = self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node

        self.size += 1

    def dequeue(self):
        if self.front is None:
            return None

        removed = self.front.data
        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self.size -= 1
        return removed

    def peek(self):
        if self.front is None:
            return None

        return self.front.data

    def is_empty(self):
        return self.front is None

    def get_all(self):
        result = []
        current = self.front

        while current is not None:
            result.append(current.data)
            current = current.next

        return result


# =====================================================
# 4. DATA STRUCTURE 3: LINKED LIST
#    Used for complete request history
# =====================================================

class HistoryList:

    def __init__(self):
        self.head = None
        self.tail = None
        self.count = 0

    def append(self, data):
        new_node = Node(data)

        if self.head is None:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self.count += 1

    def get_all(self):
        result = []
        current = self.head

        while current is not None:
            result.append(current.data)
            current = current.next

        return result


# =====================================================
# 5. CREATE DATA STRUCTURE OBJECTS
# =====================================================

students = HashTable()
waiting_queue = LinkedQueue()
request_history = HistoryList()

current_request = None   # the request being served right now
token_counter = 1        # used to create T001, T002, ...


def count_completed():
    """Count completed requests (used by Dashboard and Admin Panel)."""
    return sum(
        1 for r in request_history.get_all()
        if r["status"] == "Completed"
    )


# =====================================================
# 6. MAIN WINDOW LAYOUT
# =====================================================

app.configure(fg_color=BG)

sidebar = ctk.CTkFrame(
    app,
    width=235,
    corner_radius=0,
    fg_color=DARK_BLUE
)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = ctk.CTkFrame(
    app,
    corner_radius=0,
    fg_color=BG
)
content.pack(side="right", fill="both", expand=True)


# =====================================================
# 7. COMMON GUI FUNCTIONS
# =====================================================

def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


def page_heading(title, subtitle):
    ctk.CTkLabel(
        content,
        text=title,
        font=("Arial", 29, "bold"),
        text_color=TEXT
    ).pack(anchor="w", padx=30, pady=(25, 5))

    ctk.CTkLabel(
        content,
        text=subtitle,
        font=("Arial", 14),
        text_color=GRAY
    ).pack(anchor="w", padx=30, pady=(0, 20))


def make_card(parent, title, value, color=BLUE):
    card = ctk.CTkFrame(
        parent,
        fg_color=WHITE,
        corner_radius=12,
        height=115
    )
    card.pack_propagate(False)

    ctk.CTkLabel(
        card,
        text=title,
        font=("Arial", 13),
        text_color=GRAY
    ).pack(anchor="w", padx=18, pady=(18, 5))

    ctk.CTkLabel(
        card,
        text=str(value),
        font=("Arial", 28, "bold"),
        text_color=color
    ).pack(anchor="w", padx=18)

    return card


def make_section(parent, title):
    frame = ctk.CTkFrame(
        parent,
        fg_color=WHITE,
        corner_radius=12
    )
    frame.pack(fill="x", padx=30, pady=10)

    ctk.CTkLabel(
        frame,
        text=title,
        font=("Arial", 19, "bold"),
        text_color=TEXT
    ).pack(anchor="w", padx=18, pady=15)

    return frame


def is_valid_email(email):
    """Simple email check: no spaces, has @, and a dot after the @."""
    if " " in email or "@" not in email:
        return False

    name, domain = email.split("@", 1)
    return name != "" and "." in domain and not domain.endswith(".")


# =====================================================
# 8. STUDENT MANAGEMENT
# =====================================================

def show_students():

    clear_content()

    page_heading(
        "Student Management",
        "Register, search and manage university students."
    )

    # ---------- Registration form ----------

    form = make_section(content, "Register New Student")

    fields = ctk.CTkFrame(form, fg_color="transparent")
    fields.pack(fill="x", padx=15)
    fields.grid_columnconfigure((0, 1), weight=1)

    id_entry = ctk.CTkEntry(fields, placeholder_text="Student ID", height=40)
    id_entry.grid(row=0, column=0, padx=5, pady=6, sticky="ew")

    name_entry = ctk.CTkEntry(fields, placeholder_text="Student Name", height=40)
    name_entry.grid(row=0, column=1, padx=5, pady=6, sticky="ew")

    email_entry = ctk.CTkEntry(fields, placeholder_text="Email Address", height=40)
    email_entry.grid(row=1, column=0, padx=5, pady=6, sticky="ew")

    department = ctk.CTkOptionMenu(fields, values=DEPARTMENTS, height=40)
    department.grid(row=1, column=1, padx=5, pady=6, sticky="ew")

    def add_student():

        sid = id_entry.get().strip().upper()
        name = name_entry.get().strip()
        email = email_entry.get().strip()

        if not sid or not name or not email:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all fields."
            )
            return

        if not is_valid_email(email):
            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid email (example: ali@uni.edu)."
            )
            return

        student = {
            "id": sid,
            "name": name,
            "email": email,
            "department": department.get()
        }

        if students.insert(student):
            messagebox.showinfo("Success", "Student registered successfully!")

            id_entry.delete(0, "end")
            name_entry.delete(0, "end")
            email_entry.delete(0, "end")

            display_students()
        else:
            messagebox.showerror(
                "Duplicate ID",
                "This student ID already exists."
            )

    ctk.CTkButton(
        form,
        text="Add Student",
        command=add_student,
        height=38
    ).pack(anchor="w", padx=20, pady=15)

    # ---------- Student records ----------

    records = make_section(content, "Registered Students")

    search_row = ctk.CTkFrame(records, fg_color="transparent")
    search_row.pack(fill="x", padx=15)

    search_entry = ctk.CTkEntry(
        search_row,
        placeholder_text="Enter Student ID to search or delete",
        height=38
    )
    search_entry.pack(side="left", fill="x", expand=True, padx=5)

    count_label = ctk.CTkLabel(
        records,
        text="",
        font=("Arial", 12),
        text_color=GRAY
    )
    count_label.pack(anchor="w", padx=20)

    table = ctk.CTkScrollableFrame(records, height=220, fg_color="#F8FAFC")
    table.pack(fill="both", padx=15, pady=12)

    def display_students(data=None):

        for widget in table.winfo_children():
            widget.destroy()

        if data is None:
            data = students.get_all()

        count_label.configure(text=f"Showing {len(data)} student(s)")

        if not data:
            ctk.CTkLabel(
                table,
                text="No student records found.",
                text_color=GRAY
            ).pack(pady=15)
            return

        for student in data:

            row = ctk.CTkFrame(table, fg_color=WHITE, corner_radius=7)
            row.pack(fill="x", pady=4)

            details = (
                f'{student["id"]}  |  '
                f'{student["name"]}  |  '
                f'{student["email"]}  |  '
                f'{student["department"]}'
            )

            ctk.CTkLabel(
                row,
                text=details,
                font=("Arial", 12),
                text_color=TEXT
            ).pack(anchor="w", padx=10, pady=10)

    def search_student():

        sid = search_entry.get().strip().upper()

        if not sid:
            display_students()  # empty search = show everyone
            return

        result = students.search(sid)
        display_students([result] if result else [])

    def delete_student():

        sid = search_entry.get().strip().upper()

        if not sid:
            messagebox.showwarning("Missing ID", "Enter a student ID first.")
            return

        # Ask before deleting
        if not messagebox.askyesno("Confirm Delete", f"Delete student {sid}?"):
            return

        if students.delete(sid):
            messagebox.showinfo("Deleted", "Student deleted successfully.")
            search_entry.delete(0, "end")
            display_students()
        else:
            messagebox.showerror("Not Found", "Student ID does not exist.")

    # Pressing Enter in the search box also searches
    search_entry.bind("<Return>", lambda event: search_student())

    ctk.CTkButton(
        search_row,
        text="Search",
        width=85,
        command=search_student
    ).pack(side="left", padx=4)

    ctk.CTkButton(
        search_row,
        text="Delete",
        width=85,
        fg_color=RED,
        hover_color="#991B1B",
        command=delete_student
    ).pack(side="left", padx=4)

    display_students()


# =====================================================
# 9. SUBMIT SERVICE REQUEST
# =====================================================

def show_submit_request():

    clear_content()

    page_heading(
        "Submit Service Request",
        "Submit a problem or request to the university helpdesk."
    )

    form = make_section(content, "New Service Request")

    student_entry = ctk.CTkEntry(
        form,
        placeholder_text="Enter Registered Student ID",
        height=42
    )
    student_entry.pack(fill="x", padx=20, pady=8)

    service = ctk.CTkOptionMenu(form, values=SERVICES, height=42)
    service.pack(fill="x", padx=20, pady=8)

    description = ctk.CTkTextbox(form, height=110, corner_radius=8)
    description.pack(fill="x", padx=20, pady=8)
    description.insert("1.0", PLACEHOLDER)

    # Remove the placeholder text when the user clicks inside the box
    def clear_placeholder(event):
        if description.get("1.0", "end").strip() == PLACEHOLDER:
            description.delete("1.0", "end")

    description.bind("<FocusIn>", clear_placeholder)

    def submit_request():

        global token_counter

        sid = student_entry.get().strip().upper()
        problem = description.get("1.0", "end").strip()

        if not sid:
            messagebox.showwarning("Missing ID", "Please enter a student ID.")
            return

        student = students.search(sid)

        if not student:
            messagebox.showerror(
                "Student Not Found",
                "Please register the student first."
            )
            return

        if not problem or problem == PLACEHOLDER:
            messagebox.showwarning(
                "Missing Description",
                "Please describe your problem."
            )
            return

        request = {
            "token": f"T{token_counter:03d}",
            "student_id": sid,
            "student_name": student["name"],
            "service": service.get(),
            "description": problem,
            "status": "Waiting"
        }

        token_counter += 1

        # The same dictionary goes in both structures, so when its
        # status changes in the queue it also changes in the history.
        waiting_queue.enqueue(request)
        request_history.append(request)

        messagebox.showinfo(
            "Request Submitted",
            f"Your token number is {request['token']}.\n"
            f"Students ahead of you: {waiting_queue.size - 1}"
        )

        show_submit_request()  # reload a fresh empty form

    ctk.CTkButton(
        form,
        text="Submit Request & Generate Token",
        command=submit_request,
        height=45
    ).pack(padx=20, pady=20, fill="x")


# =====================================================
# 10. QUEUE MANAGEMENT
# =====================================================

def show_queue():

    clear_content()

    page_heading(
        "Queue Management",
        "Manage waiting students using First In, First Out."
    )

    # ---------- Currently serving ----------

    status_card = make_section(content, "Currently Serving")

    if current_request:
        serving_text = (
            f"Token: {current_request['token']}\n"
            f"Student: {current_request['student_name']}\n"
            f"Service: {current_request['service']}"
        )
    else:
        serving_text = "No student is currently being served."

    ctk.CTkLabel(
        status_card,
        text=serving_text,
        font=("Arial", 17, "bold"),
        text_color=BLUE
    ).pack(pady=10)

    # ---------- Buttons ----------

    buttons = ctk.CTkFrame(content, fg_color="transparent")
    buttons.pack(padx=30, pady=10, anchor="w")

    def call_next():

        global current_request

        if current_request is not None:
            messagebox.showwarning(
                "Current Request",
                "Complete the current request first."
            )
            return

        if waiting_queue.is_empty():
            messagebox.showinfo("Empty Queue", "There are no waiting requests.")
            return

        current_request = waiting_queue.dequeue()
        current_request["status"] = "In Service"

        messagebox.showinfo(
            "Next Student",
            f"Now serving {current_request['token']}."
        )

        show_queue()

    def complete_request():

        global current_request

        if current_request is None:
            messagebox.showwarning(
                "No Active Request",
                "There is no request being served."
            )
            return

        current_request["status"] = "Completed"
        completed_token = current_request["token"]
        current_request = None

        messagebox.showinfo("Completed", f"Request {completed_token} completed.")

        show_queue()

    ctk.CTkButton(
        buttons,
        text="Call Next Student",
        command=call_next,
        height=42,
        width=180
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        buttons,
        text="Complete Current",
        command=complete_request,
        height=42,
        width=180,
        fg_color=GREEN,
        hover_color="#047857"
    ).pack(side="left", padx=5)

    # ---------- Waiting queue ----------

    queue_section = make_section(content, "Waiting Queue")

    ctk.CTkLabel(
        queue_section,
        text=f"Students Waiting: {waiting_queue.size}",
        font=("Arial", 14, "bold"),
        text_color=ORANGE
    ).pack(anchor="w", padx=20, pady=5)

    # peek() lets us see who is next without removing them
    next_in_line = waiting_queue.peek()

    if next_in_line:
        ctk.CTkLabel(
            queue_section,
            text=f"Next in line: {next_in_line['token']} - {next_in_line['student_name']}",
            font=("Arial", 13),
            text_color=GRAY
        ).pack(anchor="w", padx=20)

    queue_table = ctk.CTkScrollableFrame(
        queue_section,
        height=220,
        fg_color="#F8FAFC"
    )
    queue_table.pack(fill="both", padx=15, pady=10)

    queued_requests = waiting_queue.get_all()

    if not queued_requests:
        ctk.CTkLabel(
            queue_table,
            text="No students are waiting.",
            text_color=GRAY
        ).pack(pady=15)

    for position, request in enumerate(queued_requests, start=1):

        text = (
            f"#{position}  |  "
            f"{request['token']}  |  "
            f"{request['student_name']}  |  "
            f"{request['service']}"
        )

        ctk.CTkLabel(
            queue_table,
            text=text,
            font=("Arial", 13),
            text_color=TEXT
        ).pack(anchor="w", padx=12, pady=8)


# =====================================================
# 11. REQUEST HISTORY
# =====================================================

def show_history():

    clear_content()

    page_heading(
        "Request History",
        "View all submitted service requests and their status."
    )

    section = make_section(content, "All Requests")

    table = ctk.CTkScrollableFrame(section, height=430, fg_color="#F8FAFC")
    table.pack(fill="both", padx=15, pady=10)

    records = request_history.get_all()

    if not records:
        ctk.CTkLabel(
            table,
            text="No requests have been submitted yet.",
            text_color=GRAY
        ).pack(pady=20)
        return

    for request in records:

        row = ctk.CTkFrame(table, fg_color=WHITE, corner_radius=8)
        row.pack(fill="x", pady=5)

        details = (
            f"Token: {request['token']}\n"
            f"Student: {request['student_name']} ({request['student_id']})\n"
            f"Service: {request['service']}\n"
            f"Description: {request['description']}"
        )

        ctk.CTkLabel(
            row,
            text=details,
            font=("Arial", 12),
            text_color=TEXT,
            justify="left",
            wraplength=650
        ).pack(side="left", anchor="w", padx=15, pady=12)

        # Colored status on the right side
        ctk.CTkLabel(
            row,
            text=request["status"],
            font=("Arial", 13, "bold"),
            text_color=STATUS_COLORS.get(request["status"], GRAY)
        ).pack(side="right", padx=20)


# =====================================================
# 12. ADMIN PANEL
# =====================================================

def show_admin():

    clear_content()

    page_heading("Admin Panel", "Monitor university helpdesk operations.")

    section = make_section(content, "System Statistics")

    statistics = [
        ("Total Students", students.count, BLUE),
        ("Total Requests", request_history.count, ORANGE),
        ("Waiting Requests", waiting_queue.size, RED),
        ("Completed Requests", count_completed(), GREEN),
    ]

    grid = ctk.CTkFrame(section, fg_color="transparent")
    grid.pack(fill="x", padx=15, pady=10)
    grid.grid_columnconfigure((0, 1), weight=1)

    for i, (title, value, color) in enumerate(statistics):

        card = make_card(grid, title, value, color)
        card.grid(row=i // 2, column=i % 2, padx=8, pady=8, sticky="ew")

    ctk.CTkButton(
        content,
        text="Refresh Statistics",
        command=show_admin,
        height=42,
        width=200
    ).pack(anchor="w", padx=35, pady=15)


# =====================================================
# 13. DASHBOARD
# =====================================================

def show_dashboard():

    clear_content()

    page_heading("Dashboard Overview", "Welcome to Smart University Helpdesk!")

    grid = ctk.CTkFrame(content, fg_color="transparent")
    grid.pack(fill="x", padx=25)
    grid.grid_columnconfigure((0, 1), weight=1)

    active = 1 if current_request is not None else 0

    card_data = [
        ("Registered Students", students.count, BLUE),
        ("Waiting Requests", waiting_queue.size, ORANGE),
        ("Resolved Requests", count_completed(), GREEN),
        ("Currently Serving", active, PURPLE),
    ]

    for i, (title, value, color) in enumerate(card_data):

        card = make_card(grid, title, value, color)
        card.grid(row=i // 2, column=i % 2, padx=10, pady=10, sticky="ew")

    ctk.CTkLabel(
        content,
        text="Quick Actions",
        font=("Arial", 21, "bold"),
        text_color=TEXT
    ).pack(anchor="w", padx=35, pady=(25, 12))

    actions = ctk.CTkFrame(content, fg_color="transparent")
    actions.pack(anchor="w", padx=30)

    # navigate() also highlights the matching sidebar button
    action_list = [
        ("Manage Students", "Student Management", show_students),
        ("Submit Request", "Submit Request", show_submit_request),
        ("View Queue", "Queue Management", show_queue),
    ]

    for title, page_name, function in action_list:

        ctk.CTkButton(
            actions,
            text=title,
            command=lambda n=page_name, f=function: navigate(n, f),
            height=45,
            width=175
        ).pack(side="left", padx=5)


# =====================================================
# 14. SIDEBAR NAVIGATION
# =====================================================

ctk.CTkLabel(
    sidebar,
    text="UNIVERSITY\nHELPDESK",
    font=("Arial", 23, "bold"),
    text_color=WHITE
).pack(pady=(35, 45))

ctk.CTkLabel(
    sidebar,
    text="MAIN MENU",
    font=("Arial", 12, "bold"),
    text_color="#BFDBFE"
).pack(anchor="w", padx=25, pady=(0, 15))

nav_buttons = {}  # page name -> button (so we can highlight the active one)


def navigate(page_name, function):
    """Open a page and highlight its sidebar button."""
    for name, button in nav_buttons.items():
        button.configure(fg_color=BLUE if name == page_name else "transparent")

    function()


navigation = [
    ("Dashboard", show_dashboard),
    ("Student Management", show_students),
    ("Submit Request", show_submit_request),
    ("Queue Management", show_queue),
    ("Request History", show_history),
    ("Admin Panel", show_admin),
]

for title, function in navigation:

    button = ctk.CTkButton(
        sidebar,
        text=title,
        command=lambda t=title, f=function: navigate(t, f),
        height=45,
        corner_radius=8,
        fg_color="transparent",
        hover_color=BLUE,
        text_color=WHITE,
        anchor="w",
        font=("Arial", 13)
    )
    button.pack(fill="x", padx=15, pady=5)

    nav_buttons[title] = button

ctk.CTkLabel(
    sidebar,
    text="University Helpdesk\nVersion 1.0",
    font=("Arial", 11),
    text_color="#BFDBFE"
).pack(side="bottom", pady=25)


# =====================================================
# 15. START APPLICATION
# =====================================================

navigate("Dashboard", show_dashboard)

app.mainloop()