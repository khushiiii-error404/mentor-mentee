"""
main.py - Mentor-Mentee Management System (Tkinter + MySQL)
Run:  python main.py
"""
import tkinter as tk
from tkinter import ttk
from db import get_connection

# ---------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------
BG       = "#0F1117"
SURFACE  = "#1A1D27"
SURFACE2 = "#22263A"
ACCENT   = "#6C63FF"
ACCENT2  = "#A89CFF"
TEXT     = "#E8E9F3"
SUBTEXT  = "#9194A8"
SUCCESS  = "#4CAF82"
ERROR    = "#F25C5C"
WARN     = "#F5A623"
FONT_BODY = ("Segoe UI", 10)
FONT_TINY = ("Segoe UI", 8)

# ---------------------------------------------------------------
# Global style bootstrap
# ---------------------------------------------------------------
def apply_global_style():
    style = ttk.Style()
    style.theme_use("clam")

    style.configure("TNotebook",
                    background=SURFACE, borderwidth=0, tabmargins=[2, 4, 0, 0])
    style.configure("TNotebook.Tab",
                    background=SURFACE2, foreground=SUBTEXT,
                    font=FONT_BODY, padding=[14, 6], borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", BG), ("active", SURFACE)],
              foreground=[("selected", ACCENT2), ("active", TEXT)])

    style.configure("Treeview",
                    background=SURFACE2, foreground=TEXT,
                    fieldbackground=SURFACE2, rowheight=26,
                    borderwidth=0, font=FONT_BODY)
    style.configure("Treeview.Heading",
                    background=SURFACE, foreground=ACCENT2,
                    font=("Segoe UI", 9, "bold"), relief="flat")
    style.map("Treeview",
              background=[("selected", ACCENT), ("!selected", SURFACE2)],
              foreground=[("selected", "#FFFFFF"), ("!selected", TEXT)])

    style.configure("TCombobox",
                    fieldbackground=SURFACE2, background=SURFACE2,
                    foreground=TEXT, arrowcolor=ACCENT2,
                    selectbackground=ACCENT, selectforeground=TEXT,
                    font=FONT_BODY, borderwidth=1, relief="flat")
    style.map("TCombobox",
              fieldbackground=[("readonly", SURFACE2)],
              foreground=[("readonly", TEXT)])

    style.configure("Vertical.TScrollbar",
                    background=SURFACE2, troughcolor=SURFACE,
                    arrowcolor=SUBTEXT, borderwidth=0)

# ---------------------------------------------------------------
# Custom styled dialog
# ---------------------------------------------------------------
def show_dialog(parent, kind, title, message):
    accent_color = {"info": SUCCESS, "warning": WARN, "error": ERROR}.get(kind, ACCENT)
    icon         = {"info": "✓",     "warning": "⚠",  "error": "✕"  }.get(kind, "i")

    dlg = tk.Toplevel(parent)
    dlg.title(title)
    dlg.configure(bg=SURFACE)
    dlg.resizable(False, False)
    dlg.grab_set()

    parent.update_idletasks()
    px = parent.winfo_rootx() + parent.winfo_width()  // 2
    py = parent.winfo_rooty() + parent.winfo_height() // 2
    dlg.geometry(f"340x160+{px - 170}+{py - 80}")

    tk.Frame(dlg, bg=accent_color, height=4).pack(fill="x")

    body = tk.Frame(dlg, bg=SURFACE, padx=24, pady=18)
    body.pack(fill="both", expand=True)

    top = tk.Frame(body, bg=SURFACE)
    top.pack(fill="x", pady=(0, 10))
    tk.Label(top, text=icon, font=("Segoe UI", 18, "bold"),
             fg=accent_color, bg=SURFACE).pack(side="left", padx=(0, 10))
    tk.Label(top, text=title, font=("Segoe UI", 12, "bold"),
             fg=TEXT, bg=SURFACE).pack(side="left")

    tk.Label(body, text=message, font=FONT_BODY, fg=SUBTEXT,
             bg=SURFACE, wraplength=280, justify="left").pack(anchor="w")

    btn_frame = tk.Frame(body, bg=SURFACE)
    btn_frame.pack(fill="x", pady=(16, 0))
    btn = tk.Button(btn_frame, text="OK", command=dlg.destroy,
                    bg=accent_color, fg="#FFFFFF",
                    activebackground=ACCENT, activeforeground="#FFFFFF",
                    relief="flat", bd=0, cursor="hand2",
                    font=("Segoe UI", 10, "bold"), padx=24, pady=5)
    btn.pack(side="right")
    btn.bind("<Enter>", lambda e: btn.config(bg=ACCENT))
    btn.bind("<Leave>", lambda e: btn.config(bg=accent_color))

    dlg.bind("<Return>", lambda e: dlg.destroy())
    dlg.bind("<Escape>", lambda e: dlg.destroy())
    parent.wait_window(dlg)

def msginfo(p, t, m):  show_dialog(p, "info",    t, m)
def msgwarn(p, t, m):  show_dialog(p, "warning", t, m)
def msgerror(p, t, m): show_dialog(p, "error",   t, m)

# ---------------------------------------------------------------
# Reusable styled widgets
# ---------------------------------------------------------------
def styled_entry(parent, **kw):
    return tk.Entry(parent,
                    bg=SURFACE2, fg=TEXT, insertbackground=ACCENT2,
                    relief="flat", bd=0, highlightthickness=1,
                    highlightbackground=SURFACE2, highlightcolor=ACCENT,
                    font=FONT_BODY, **kw)

def styled_button(parent, text, command, accent=True, **kw):
    bg    = ACCENT    if accent else SURFACE2
    fg    = "#FFFFFF" if accent else TEXT
    hover = ACCENT2   if accent else SURFACE
    b = tk.Button(parent, text=text, command=command,
                  bg=bg, fg=fg, activebackground=hover,
                  activeforeground="#FFFFFF" if accent else TEXT,
                  relief="flat", bd=0, cursor="hand2",
                  font=("Segoe UI", 10, "bold"),
                  padx=16, pady=6, **kw)
    b.bind("<Enter>", lambda e: b.config(bg=hover))
    b.bind("<Leave>", lambda e: b.config(bg=bg))
    return b

def section_label(parent, text, bg=BG):
    f = tk.Frame(parent, bg=bg)
    tk.Label(f, text=text, font=("Segoe UI", 11, "bold"),
             fg=ACCENT2, bg=bg).pack(side="left")
    tk.Frame(f, height=1, bg=ACCENT).pack(side="left", fill="x", expand=True, padx=(8, 0))
    return f

# ---------------------------------------------------------------
# Query helper
# ---------------------------------------------------------------
def run_query(parent, query, params=(), fetch=False, proc=None, proc_args=()):
    conn = get_connection()
    if not conn:
        return None
    cur = conn.cursor()
    try:
        if proc:
            cur.callproc(proc, proc_args)
            return [r.fetchall() for r in cur.stored_results()]
        cur.execute(query, params)
        if fetch:
            return cur.fetchall()
        conn.commit()
        return True
    except Exception as e:
        msgerror(parent, "Query Error", str(e))
        return None
    finally:
        cur.close()
        conn.close()


# ===============================================================
# LOGIN WINDOW
# ===============================================================
class LoginWindow:
    def __init__(self, root):
        self.root = root
        root.title("Mentor-Mentee Management System")
        root.geometry("420x300")
        root.configure(bg=BG)

        tk.Frame(root, bg=ACCENT, height=4).pack(fill="x", side="top")

        # outer frame just sets the dark bg; doesn't expand inputs
        outer = tk.Frame(root, bg=BG)
        outer.pack(expand=True, fill="both")

        # fixed-width card, centered
        card = tk.Frame(outer, bg=SURFACE, padx=36, pady=28)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="Mentor-Mentee\nManagement System",
                 font=("Segoe UI", 15, "bold"), fg=ACCENT2, bg=SURFACE).pack(pady=(0, 16))

        tk.Label(card, text="LOGIN AS", font=("Segoe UI", 8, "bold"),
                 fg=SUBTEXT, bg=SURFACE).pack(anchor="w")
        self.role = ttk.Combobox(card, values=["Mentor", "Student"],
                                 state="readonly", width=28)
        self.role.current(0)
        self.role.pack(pady=(2, 10), ipady=3, anchor="w")

        tk.Label(card, text="USER ID", font=("Segoe UI", 8, "bold"),
                 fg=SUBTEXT, bg=SURFACE).pack(anchor="w")
        self.uid = styled_entry(card, width=30)
        self.uid.pack(pady=(2, 16), ipady=4, anchor="w")
        self.uid.bind("<Return>", lambda e: self.login())

        # button is NOT fill="x" — stays its natural width
        styled_button(card, "Login", self.login).pack(anchor="w", ipady=2)

        tk.Label(card, text="Mentor ID e.g. 1   |   Student ID e.g. 1",
                 font=FONT_TINY, fg=SUBTEXT, bg=SURFACE).pack(pady=(10, 0))

    def login(self):
        role = self.role.get()
        uid  = self.uid.get().strip()
        if role == "Mentor":
            res = run_query(self.root,
                            "SELECT Mentor_ID, Mentor_Name FROM Mentors WHERE Mentor_ID=%s",
                            (uid,), fetch=True)
            if res:
                self.open_panel(MentorPanel, res[0][0], res[0][1])
            else:
                msgerror(self.root, "Login Failed", "Mentor ID not found.")
        else:
            res = run_query(self.root,
                            "SELECT Student_ID, Name FROM Students WHERE Student_ID=%s",
                            (uid,), fetch=True)
            if res:
                self.open_panel(StudentPanel, res[0][0], res[0][1])
            else:
                msgerror(self.root, "Login Failed", "Student ID not found.")

    def open_panel(self, panel_cls, *args):
        win = tk.Toplevel(self.root)
        win.configure(bg=BG)
        panel_cls(win, *args)


# ===============================================================
# MENTOR PANEL
# ===============================================================
class MentorPanel:
    def __init__(self, root, mentor_id, mentor_name):
        self.root      = root
        self.mentor_id = mentor_id
        root.title(f"Mentor Panel - {mentor_name}")
        root.geometry("800x580")
        root.configure(bg=BG)

        # ---- header ----
        header = tk.Frame(root, bg=SURFACE)
        header.pack(fill="x")
        tk.Frame(header, bg=ACCENT, width=4).pack(side="left", fill="y")
        # name in ACCENT2 so it's clearly visible
        tk.Label(header, text=f"  {mentor_name}",
                 font=("Segoe UI", 13, "bold"), fg=ACCENT2, bg=SURFACE, pady=12).pack(side="left")
        tk.Label(header, text=" — Mentor Dashboard",
                 font=("Segoe UI", 10), fg=SUBTEXT, bg=SURFACE).pack(side="left")

        nb = ttk.Notebook(root)
        nb.pack(fill="both", expand=True, padx=10, pady=8)

        def make_tab(name):
            f = tk.Frame(nb, bg=BG, padx=14, pady=12)
            nb.add(f, text=f"  {name}  ")
            return f

        self.tab_students = make_tab("My Students")
        self.tab_att      = make_tab("Attendance")
        self.tab_fb       = make_tab("Feedback")
        self.tab_meet     = make_tab("Meetings")
        self.tab_manage   = make_tab("Manage")

        self.build_students()
        self.build_attendance()
        self.build_feedback()
        self.build_meetings()
        self.build_manage()

    # ---- shared helpers ----
    def my_students(self):
        return run_query(self.root,
                         "SELECT Student_ID, Name FROM Students WHERE Mentor_ID=%s",
                         (self.mentor_id,), fetch=True) or []

    def student_combo_values(self):
        self.smap = {f"{s[0]} - {s[1]}": s[0] for s in self.my_students()}
        return list(self.smap.keys())

    def refresh_student_combos(self):
        vals = self.student_combo_values()
        for cb in (self.att_student, self.fb_student, self.mt_student):
            cb["values"] = vals

    def _form_row(self, parent, row, lbl_text, widget):
        tk.Label(parent, text=lbl_text, font=FONT_BODY, fg=SUBTEXT, bg=BG,
                 anchor="e", width=20).grid(row=row, column=0, padx=(0, 10), pady=5, sticky="e")
        widget.grid(row=row, column=1, padx=0, pady=5, sticky="w")

    # ---- My Students ----
    def build_students(self):
        f = self.tab_students

        section_label(f, "Enrolled Students").pack(fill="x", pady=(0, 8))

        # Pack button at bottom FIRST so treeview gets all remaining space
        styled_button(f, "↺  Refresh", self.load_my_students, accent=False).pack(
            anchor="w", pady=6, side="bottom")

        cols   = ("ID", "Name", "USN", "Sem", "Att%")
        widths = (60, 200, 150, 60, 80)
        self.stu_tree = ttk.Treeview(f, columns=cols, show="headings")
        for c, w in zip(cols, widths):
            self.stu_tree.heading(c, text=c)
            self.stu_tree.column(c, width=w, anchor="center", stretch=True)

        sb = ttk.Scrollbar(f, orient="vertical", command=self.stu_tree.yview)
        self.stu_tree.configure(yscrollcommand=sb.set)

        # scrollbar right, treeview fills the rest
        sb.pack(side="right", fill="y")
        self.stu_tree.pack(side="left", fill="both", expand=True)

        self.load_my_students()

    def load_my_students(self):
        self.stu_tree.delete(*self.stu_tree.get_children())
        rows = run_query(self.root,
                         "SELECT Student_ID, Name, USN, Semester, Attendance_Percentage "
                         "FROM Students WHERE Mentor_ID=%s",
                         (self.mentor_id,), fetch=True) or []
        for r in rows:
            self.stu_tree.insert("", tk.END, values=r)

    # ---- Attendance ----
    def build_attendance(self):
        f = self.tab_att
        section_label(f, "Record Attendance").pack(fill="x", pady=(0, 10))

        form = tk.Frame(f, bg=BG)
        form.pack(anchor="w")

        self.att_student = ttk.Combobox(form, width=28, state="readonly",
                                        values=self.student_combo_values())
        self._form_row(form, 0, "Student", self.att_student)

        self.att_subject = styled_entry(form, width=30)
        self._form_row(form, 1, "Subject", self.att_subject)

        self.att_cond = styled_entry(form, width=30)
        self._form_row(form, 2, "Classes Conducted", self.att_cond)

        self.att_attd = styled_entry(form, width=30)
        self._form_row(form, 3, "Classes Attended", self.att_attd)

        btn_row = tk.Frame(f, bg=BG)
        btn_row.pack(anchor="w", pady=8)
        styled_button(btn_row, "Add Attendance", self.add_attendance).pack(side="left", padx=(0, 8))
        styled_button(btn_row, "Show Students Below 75%", self.show_low, accent=False).pack(side="left")

        section_label(f, "Low Attendance").pack(fill="x", pady=(10, 6))
        self.att_tree = ttk.Treeview(f, columns=("Name", "USN", "Att%"), show="headings", height=8)
        for c, w in zip(("Name", "USN", "Att%"), (200, 160, 80)):
            self.att_tree.heading(c, text=c)
            self.att_tree.column(c, width=w, anchor="center", stretch=True)
        self.att_tree.pack(fill="x")

    def add_attendance(self):
        sel = self.att_student.get()
        if not sel:
            msgwarn(self.root, "Missing", "Select a student.")
            return
        try:
            cond = int(self.att_cond.get())
            attd = int(self.att_attd.get())
        except ValueError:
            msgwarn(self.root, "Invalid", "Classes must be numbers.")
            return
        ok = run_query(self.root,
                       "INSERT INTO Attendance (Student_ID, Subject, Classes_Conducted, Classes_Attended) "
                       "VALUES (%s,%s,%s,%s)",
                       (self.smap[sel], self.att_subject.get().strip(), cond, attd))
        if ok:
            msginfo(self.root, "Success", "Attendance added (percentage auto-updated by trigger).")
            self.att_subject.delete(0, tk.END)
            self.att_cond.delete(0, tk.END)
            self.att_attd.delete(0, tk.END)
            self.load_my_students()

    def show_low(self):
        self.att_tree.delete(*self.att_tree.get_children())
        rows = run_query(self.root,
                         "SELECT Name, USN, Attendance_Percentage FROM Students "
                         "WHERE Mentor_ID=%s AND Attendance_Percentage < 75",
                         (self.mentor_id,), fetch=True) or []
        for r in rows:
            self.att_tree.insert("", tk.END, values=r)
        if not rows:
            msginfo(self.root, "Info", "No students below 75%.")

    # ---- Feedback ----
    def build_feedback(self):
        f = self.tab_fb
        section_label(f, "Add Feedback").pack(fill="x", pady=(0, 10))

        form = tk.Frame(f, bg=BG)
        form.pack(anchor="w")

        self.fb_student = ttk.Combobox(form, width=28, state="readonly",
                                       values=self.student_combo_values())
        self._form_row(form, 0, "Student", self.fb_student)

        self.fb_remarks = styled_entry(form, width=40)
        self._form_row(form, 1, "Remarks", self.fb_remarks)

        self.fb_status = ttk.Combobox(form, width=28, state="readonly",
                                      values=["Excellent", "Good", "Average", "Poor"])
        self._form_row(form, 2, "Performance", self.fb_status)

        styled_button(f, "Add Feedback", self.add_feedback).pack(anchor="w", pady=10)

    def add_feedback(self):
        sel = self.fb_student.get()
        if not sel or not self.fb_status.get():
            msgwarn(self.root, "Missing", "Select student and performance.")
            return
        ok = run_query(self.root,
                       "INSERT INTO Feedback (Mentor_ID, Student_ID, Remarks, Performance_Status) "
                       "VALUES (%s,%s,%s,%s)",
                       (self.mentor_id, self.smap[sel],
                        self.fb_remarks.get().strip(), self.fb_status.get()))
        if ok:
            msginfo(self.root, "Success", "Feedback added.")
            self.fb_remarks.delete(0, tk.END)

    # ---- Meetings ----
    def build_meetings(self):
        f = self.tab_meet
        section_label(f, "Schedule Meeting").pack(fill="x", pady=(0, 10))

        form = tk.Frame(f, bg=BG)
        form.pack(anchor="w")

        self.mt_student = ttk.Combobox(form, width=28, state="readonly",
                                       values=self.student_combo_values())
        self._form_row(form, 0, "Student", self.mt_student)

        self.mt_date = styled_entry(form, width=30)
        self._form_row(form, 1, "Date (YYYY-MM-DD)", self.mt_date)

        self.mt_topic = styled_entry(form, width=40)
        self._form_row(form, 2, "Topic", self.mt_topic)

        styled_button(f, "Add Meeting", self.add_meeting).pack(anchor="w", pady=10)

    def add_meeting(self):
        sel = self.mt_student.get()
        if not sel:
            msgwarn(self.root, "Missing", "Select a student.")
            return
        ok = run_query(self.root,
                       "INSERT INTO Meetings (Mentor_ID, Student_ID, Meeting_Date, Discussion_Topic) "
                       "VALUES (%s,%s,%s,%s)",
                       (self.mentor_id, self.smap[sel],
                        self.mt_date.get().strip(), self.mt_topic.get().strip()))
        if ok:
            msginfo(self.root, "Success", "Meeting added.")
            self.mt_date.delete(0, tk.END)
            self.mt_topic.delete(0, tk.END)

    # ---- Manage ----
    def build_manage(self):
        f = self.tab_manage

        # panels use fill="y" only — they won't stretch horizontally beyond their content
        left  = tk.Frame(f, bg=SURFACE, padx=20, pady=16)
        right = tk.Frame(f, bg=SURFACE, padx=20, pady=16)
        left.pack(side="left", fill="y", padx=(0, 8))
        right.pack(side="left", fill="y")

        # Add Mentor
        tk.Label(left, text="Add Mentor", font=("Segoe UI", 11, "bold"),
                 fg=ACCENT2, bg=SURFACE).grid(row=0, column=0, columnspan=2, pady=(0, 8), sticky="w")
        self.m_entries = {}
        for i, lab in enumerate(["Name", "Department", "Email", "Phone"]):
            tk.Label(left, text=lab, font=FONT_BODY, fg=SUBTEXT, bg=SURFACE,
                     anchor="e", width=12).grid(row=i+1, column=0, padx=(0, 8), pady=4, sticky="e")
            e = styled_entry(left, width=24)
            e.grid(row=i+1, column=1, pady=4, ipady=4)
            self.m_entries[lab] = e
        # sticky="w" — button does NOT stretch
        styled_button(left, "Add Mentor", self.add_mentor).grid(row=5, column=1, pady=8, sticky="w")

        # Add Student
        tk.Label(right, text="Add Student", font=("Segoe UI", 11, "bold"),
                 fg=ACCENT2, bg=SURFACE).grid(row=0, column=0, columnspan=2, pady=(0, 8), sticky="w")
        self.s_entries = {}
        for i, lab in enumerate(["Name", "USN", "Department", "Semester"]):
            tk.Label(right, text=lab, font=FONT_BODY, fg=SUBTEXT, bg=SURFACE,
                     anchor="e", width=12).grid(row=i+1, column=0, padx=(0, 8), pady=4, sticky="e")
            e = styled_entry(right, width=24)
            e.grid(row=i+1, column=1, pady=4, ipady=4)
            self.s_entries[lab] = e

        tk.Label(right, text="Mentor", font=FONT_BODY, fg=SUBTEXT, bg=SURFACE,
                 anchor="e", width=12).grid(row=5, column=0, padx=(0, 8), pady=4, sticky="e")
        self.s_mentor = ttk.Combobox(right, width=22, state="readonly")
        self.s_mentor.grid(row=5, column=1, pady=4)
        # sticky="w" — button does NOT stretch
        styled_button(right, "Add Student", self.add_student).grid(row=6, column=1, pady=8, sticky="w")

        self.refresh_mentor_combo()

    def refresh_mentor_combo(self):
        rows = run_query(self.root, "SELECT Mentor_ID, Mentor_Name FROM Mentors", fetch=True) or []
        self.mentor_map = {f"{r[0]} - {r[1]}": r[0] for r in rows}
        self.s_mentor["values"] = list(self.mentor_map.keys())

    def add_mentor(self):
        v = {k: e.get().strip() for k, e in self.m_entries.items()}
        if not all(v.values()):
            msgwarn(self.root, "Missing", "Fill all mentor fields.")
            return
        ok = run_query(self.root,
                       "INSERT INTO Mentors (Mentor_Name, Department, Email, Phone) "
                       "VALUES (%s,%s,%s,%s)",
                       (v["Name"], v["Department"], v["Email"], v["Phone"]))
        if ok:
            msginfo(self.root, "Success", "Mentor added.")
            for e in self.m_entries.values():
                e.delete(0, tk.END)
            self.refresh_mentor_combo()

    def add_student(self):
        v = {k: e.get().strip() for k, e in self.s_entries.items()}
        mentor = self.s_mentor.get()
        if not all(v.values()) or not mentor:
            msgwarn(self.root, "Missing", "Fill all student fields and pick a mentor.")
            return
        ok = run_query(self.root,
                       "INSERT INTO Students (Name, USN, Department, Semester, Mentor_ID) "
                       "VALUES (%s,%s,%s,%s,%s)",
                       (v["Name"], v["USN"], v["Department"], v["Semester"],
                        self.mentor_map[mentor]))
        if ok:
            msginfo(self.root, "Success", "Student added.")
            for e in self.s_entries.values():
                e.delete(0, tk.END)
            self.load_my_students()
            self.refresh_student_combos()


# ===============================================================
# STUDENT PANEL
# ===============================================================
class StudentPanel:
    def __init__(self, root, student_id, name):
        self.root = root
        self.sid  = student_id
        root.title(f"Student Panel - {name}")
        root.geometry("700x600")
        root.configure(bg=BG)

        header = tk.Frame(root, bg=SURFACE)
        header.pack(fill="x")
        tk.Frame(header, bg=SUCCESS, width=4).pack(side="left", fill="y")
        # name in ACCENT2 so it's clearly visible
        tk.Label(header, text=f"  {name}",
                 font=("Segoe UI", 13, "bold"), fg=ACCENT2, bg=SURFACE, pady=12).pack(side="left")
        tk.Label(header, text=" — Student Dashboard",
                 font=("Segoe UI", 10), fg=SUBTEXT, bg=SURFACE).pack(side="left")

        results = run_query(root, None, proc="GenerateStudentReport", proc_args=(self.sid,))
        if not results:
            tk.Label(root, text="No data found.", fg=SUBTEXT, bg=BG, font=FONT_BODY).pack(pady=40)
            return

        info, attendance, feedback, meetings = (results + [[], [], [], []])[:4]

        content = tk.Frame(root, bg=BG)
        content.pack(fill="both", expand=True, padx=14, pady=10)

        tk.Label(content, text="My Profile", font=("Segoe UI", 12, "bold"),
                 fg=ACCENT2, bg=BG).pack(pady=4, anchor="w")
        if info:
            n, usn, att, mentor = info[0]
            card = tk.Frame(content, bg=SURFACE, padx=16, pady=12)
            card.pack(fill="x", pady=(0, 8))
            tk.Label(card, text=f"Name: {n}    USN: {usn}\n"
                                f"Overall Attendance: {att}%    Mentor: {mentor}",
                     font=FONT_BODY, fg=TEXT, bg=SURFACE).pack(anchor="w")

        self.table(content, "Attendance", ("Subject", "Conducted", "Attended", "Pct"), attendance)
        self.table(content, "Feedback",   ("Remarks", "Performance"),                  feedback)
        self.table(content, "Meetings",   ("Date", "Topic"),                            meetings)

    def table(self, parent, title, cols, data):
        section_label(parent, title).pack(fill="x", pady=(8, 4))
        tree = ttk.Treeview(parent, columns=cols, show="headings", height=5)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=150, anchor="center", stretch=True)
        for row in data:
            tree.insert("", tk.END, values=row)
        tree.pack(padx=10, pady=4, fill="x")


# ===============================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.configure(bg=BG)
    apply_global_style()
    LoginWindow(root)
    root.mainloop()