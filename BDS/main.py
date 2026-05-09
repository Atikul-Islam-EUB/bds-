import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv

# -------------------- Database Setup --------------------
def setup_database():
    conn = sqlite3.connect("blood_donor.db")
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS donors")
    cursor.execute("""
        CREATE TABLE donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            location TEXT NOT NULL,
            available INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# -------------------- Load CSV --------------------
def load_data_from_csv(file_path=None):
    if not file_path:
        file_path = filedialog.askopenfilename(title="Select CSV File", filetypes=[("CSV Files","*.csv")])
        if not file_path:
            return
    conn = sqlite3.connect("blood_donor.db")
    cursor = conn.cursor()
    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            cursor.execute("""
                INSERT INTO donors (name, blood_group, location, available)
                VALUES (?, ?, ?, ?)
            """, (row["Name"], row["Blood Group"].upper(), row["Location"], int(row["Available"])))
    conn.commit()
    conn.close()
    messagebox.showinfo("Success", "✅ Donor data preloaded successfully!")
# -------------------- Export Donors to CSV --------------------
def export_donors_to_csv():
    file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                             filetypes=[("CSV Files", "*.csv")],
                                             title="Save Donor List As")
    if file_path:
        conn = sqlite3.connect("blood_donor.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, blood_group, location, available FROM donors")
        donors = cursor.fetchall()
        conn.close()

        with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["ID", "Name", "Blood Group", "Location", "Available"])
            writer.writerows(donors)

        messagebox.showinfo("Exported", f"Donor list exported successfully to {file_path}")

# -------------------- Find Donor by Location --------------------
def find_donor_by_location(blood_group, location):
    conn = sqlite3.connect("blood_donor.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, blood_group, location
        FROM donors
        WHERE blood_group=? AND available=1 AND location LIKE ?
    """, (blood_group.upper(), f"%{location}%"))
    donors = cursor.fetchall()
    conn.close()
    return donors

# -------------------- Register Donor UI --------------------
def register_donor_ui():
    def submit():
        try:
            name = name_entry.get()
            group = group_entry.get().upper()
            location = location_entry.get()
            available = 1 if avail_var.get() else 0

            conn = sqlite3.connect("blood_donor.db")
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO donors (name, blood_group, location, available)
                VALUES (?, ?, ?, ?)
            """, (name, group, location, available))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", f"✅ Donor {name} registered successfully!")
            reg_win.destroy()
            show_all_donors_ui()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    reg_win = tk.Toplevel(root)
    reg_win.title("Register Donor")
    reg_win.geometry("350x250")

    tk.Label(reg_win, text="Name:").pack()
    name_entry = tk.Entry(reg_win)
    name_entry.pack()

    tk.Label(reg_win, text="Blood Group:").pack()
    group_entry = tk.Entry(reg_win)
    group_entry.pack()

    tk.Label(reg_win, text="Location:").pack()
    location_entry = tk.Entry(reg_win)
    location_entry.pack()

    avail_var = tk.IntVar()
    tk.Checkbutton(reg_win, text="Available", variable=avail_var).pack()
    tk.Button(reg_win, text="Register", command=submit).pack(pady=10)

# -------------------- Edit Donor UI --------------------
def edit_donor_ui(donor_id):
    conn = sqlite3.connect("blood_donor.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, blood_group, location, available
        FROM donors WHERE id=?
    """, (donor_id,))
    donor = cursor.fetchone()
    conn.close()

    if not donor:
        messagebox.showerror("Error", "Donor not found!")
        return

    def submit_edit():
        try:
            name = name_entry.get()
            group = group_entry.get().upper()
            location = location_entry.get()
            available = 1 if avail_var.get() else 0

            conn = sqlite3.connect("blood_donor.db")
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE donors
                SET name=?, blood_group=?, location=?, available=?
                WHERE id=?
            """, (name, group, location, available, donor_id))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", f"✅ Donor {name} updated successfully!")
            edit_win.destroy()
            show_all_donors_ui()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    edit_win = tk.Toplevel(root)
    edit_win.title("Edit Donor")
    edit_win.geometry("350x250")

    tk.Label(edit_win, text="Name:").pack()
    name_entry = tk.Entry(edit_win)
    name_entry.insert(0, donor[0])
    name_entry.pack()

    tk.Label(edit_win, text="Blood Group:").pack()
    group_entry = tk.Entry(edit_win)
    group_entry.insert(0, donor[1])
    group_entry.pack()

    tk.Label(edit_win, text="Location:").pack()
    location_entry = tk.Entry(edit_win)
    location_entry.insert(0, donor[2])
    location_entry.pack()

    avail_var = tk.IntVar(value=donor[3])
    tk.Checkbutton(edit_win, text="Available", variable=avail_var).pack()
    tk.Button(edit_win, text="Update", command=submit_edit).pack(pady=10)

# -------------------- Emergency Request UI --------------------
def emergency_request_ui():
    def submit_request():
        try:
            group = group_entry.get().upper()
            location = location_entry.get()
            nearest = find_donor_by_location(group, location)

            if nearest:
                result = "✅ Matching Donors Found:\n"
                for d in nearest:
                    result += f"- {d[0]} ({d[1]}) at {d[2]}\n"
                messagebox.showinfo("Donors Found", result)
            else:
                messagebox.showinfo("No Donors", "❌ No donors available right now.")
            request_win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    request_win = tk.Toplevel(root)
    request_win.title("Emergency Blood Request")
    request_win.geometry("350x200")

    tk.Label(request_win, text="Blood Group Needed:").pack()
    group_entry = tk.Entry(request_win)
    group_entry.pack()

    tk.Label(request_win, text="Your Location:").pack()
    location_entry = tk.Entry(request_win)
    location_entry.pack()

    tk.Button(request_win, text="Search Donors", command=submit_request).pack(pady=10)

# -------------------- Search Donors UI --------------------
def search_donors_ui():
    def search():
        query = search_entry.get().strip()
        if not query:
            messagebox.showwarning("Input needed", "Please enter a name, blood group, or location to search.")
            return
        conn = sqlite3.connect("blood_donor.db")
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, blood_group, location, available
            FROM donors
            WHERE name LIKE ? OR blood_group LIKE ? OR location LIKE ?
        """, (f"%{query}%", f"%{query.upper()}%", f"%{query}%"))
        results = cursor.fetchall()
        conn.close()

        for item in tree.get_children():
            tree.delete(item)
        for d in results:
            status = "Available" if d[4] == 1 else "Not Available"
            tree.insert("", tk.END, values=(d[0], d[1], d[2], d[3], status))

    search_win = tk.Toplevel(root)
    search_win.title("Search Donors")
    search_win.geometry("700x400")

    tk.Label(search_win, text="Enter Name, Blood Group or Location:").pack(pady=5)
    search_entry = tk.Entry(search_win, width=30)
    search_entry.pack(pady=5)

    tk.Button(search_win, text="Search", command=search).pack(pady=5)

    cols = ("ID", "Name", "Blood Group", "Location", "Status")
    tree = ttk.Treeview(search_win, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.pack(fill="both", expand=True)

    vsb = ttk.Scrollbar(search_win, orient="vertical", command=tree.yview)
    vsb.pack(side='right', fill='y')
    tree.configure(yscrollcommand=vsb.set)

    def on_double_click(event):
        item = tree.selection()
        if item:
            donor_id = tree.item(item[0])['values'][0]
            edit_donor_ui(donor_id)

    tree.bind("<Double-1>", on_double_click)

# -------------------- Show All Donors UI --------------------
def show_all_donors_ui():
    for widget in frame_table.winfo_children():
        widget.destroy()

    conn = sqlite3.connect("blood_donor.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, blood_group, location, available FROM donors")
    donors = cursor.fetchall()
    conn.close()

    cols = ("ID", "Name", "Blood Group", "Location", "Status")
    tree = ttk.Treeview(frame_table, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=120)
    tree.pack(fill="both", expand=True)

    vsb = ttk.Scrollbar(frame_table, orient="vertical", command=tree.yview)
    vsb.pack(side='right', fill='y')
    tree.configure(yscrollcommand=vsb.set)

    for d in donors:
        status = "Available" if d[4] == 1 else "Not Available"
        tree.insert("", tk.END, values=(d[0], d[1], d[2], d[3], status))

    def on_double_click(event):
        item = tree.selection()
        if item:
            donor_id = tree.item(item[0])['values'][0]
            edit_donor_ui(donor_id)

    tree.bind("<Double-1>", on_double_click)

# -------------------- Main GUI --------------------
root = tk.Tk()
root.title("AI-Powered Blood Donor Management System")
root.geometry("800x600")

tk.Label(root, text="Smart Blood Donor Management System", font=("Arial", 16, "bold")).pack(pady=10)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=5)

tk.Button(btn_frame, text="Register Donor", command=register_donor_ui).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="Emergency Blood Request", command=emergency_request_ui).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="Preload Donor CSV", command=load_data_from_csv).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="Show All Donors", command=show_all_donors_ui).grid(row=0, column=3, padx=5)
tk.Button(btn_frame, text="Search Donors", command=search_donors_ui).grid(row=0, column=4, padx=5)
tk.Button(btn_frame, text="Export Donors to CSV", command=export_donors_to_csv).grid(row=0, column=5, padx=5)

frame_table = tk.Frame(root)
frame_table.pack(fill="both", expand=True, padx=10, pady=10)

setup_database()
show_all_donors_ui()

root.mainloop()
