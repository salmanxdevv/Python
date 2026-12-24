import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

con = sqlite3.connect("courier.db")
cur = con.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS parcels(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tracking_id TEXT, sender TEXT, receiver TEXT, phone TEXT,
    city TEXT, address TEXT, weight REAL, price REAL,
    status TEXT, date TEXT
)""")
con.commit()

def generate_tracking_id():
    cur.execute("SELECT COUNT(*) FROM parcels")
    count = cur.fetchone()[0] + 1001
    return "CTS" + str(count)

def add_parcel():
    if sender_var.get()=="" or receiver_var.get()=="" or phone_var.get()=="" or city_var.get()=="" or weight_var.get()=="":
        messagebox.showerror("Error", "Please fill all fields")
        return
    try:
        weight = float(weight_var.get())
    except:
        messagebox.showerror("Error", "Weight must be a number")
        return
    price = 200 + (weight * 100)   # Base Rs.200 + Rs.100 per kg
    tracking_id = generate_tracking_id()
    cur.execute("""INSERT INTO parcels(tracking_id,sender,receiver,phone,city,address,weight,price,status,date)
                   VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (tracking_id, sender_var.get(), receiver_var.get(), phone_var.get(),
                 city_var.get(), address_var.get(), weight, price,
                 status_var.get(), str(datetime.now().date())))
    con.commit()
    messagebox.showinfo("Parcel Booked", f"Tracking ID: {tracking_id}\nTotal Charges: Rs. {price}")
    clear(); show_data()

def show_data(search=""):
    for row in tree.get_children():
        tree.delete(row)
    if search:
        cur.execute("SELECT * FROM parcels WHERE tracking_id LIKE ? OR receiver LIKE ? OR phone LIKE ?",
                    ('%'+search+'%', '%'+search+'%', '%'+search+'%'))
    else:
        cur.execute("SELECT * FROM parcels")
    for r in cur.fetchall():
        if r[9] == "Delivered":
            tag = "delivered"
        elif r[9] == "Returned":
            tag = "returned"
        elif r[9] == "Out for Delivery":
            tag = "out"
        elif r[9] == "In Transit":
            tag = "transit"
        else:
            tag = ""
        tree.insert("", "end", values=(r[0],r[1],r[2],r[3],r[4],r[5],r[7],r[8],r[9],r[10]), tags=(tag,))

def select_row(event):
    selected = tree.focus()
    if not selected:
        return
    v = tree.item(selected, "values")
    id_var.set(v[0]); tracking_var.set(v[1]); sender_var.set(v[2])
    receiver_var.set(v[3]); phone_var.set(v[4]); city_var.set(v[5])
    weight_var.set(v[6]); status_var.set(v[8])

def update_status():
    if id_var.get() == "":
        messagebox.showerror("Error", "Please select a parcel first")
        return
    cur.execute("UPDATE parcels SET status=? WHERE id=?", (status_var.get(), id_var.get()))
    con.commit()
    messagebox.showinfo("Success", f"Status Updated: {status_var.get()}")
    clear(); show_data()

def update_parcel():
    if id_var.get() == "":
        messagebox.showerror("Error", "Please select a parcel first")
        return
    try:
        weight = float(weight_var.get())
    except:
        messagebox.showerror("Error", "Weight must be a number")
        return
    price = 200 + (weight * 100)
    cur.execute("""UPDATE parcels SET sender=?,receiver=?,phone=?,city=?,weight=?,price=?,status=? WHERE id=?""",
                (sender_var.get(), receiver_var.get(), phone_var.get(), city_var.get(),
                 weight, price, status_var.get(), id_var.get()))
    con.commit()
    messagebox.showinfo("Success", "Parcel Updated")
    clear(); show_data()

def delete_parcel():
    if id_var.get() == "":
        messagebox.showerror("Error", "Please select a parcel first")
        return
    if messagebox.askyesno("Confirm", "Delete this parcel?"):
        cur.execute("DELETE FROM parcels WHERE id=?", (id_var.get(),))
        con.commit()
        messagebox.showinfo("Success", "Parcel Deleted")
        clear(); show_data()

def track_parcel():
    if search_var.get() == "":
        messagebox.showerror("Error", "Enter Tracking ID")
        return
    cur.execute("SELECT * FROM parcels WHERE tracking_id=?", (search_var.get().upper(),))
    r = cur.fetchone()
    if r:
        messagebox.showinfo("Tracking Result",
            f"Tracking ID: {r[1]}\nSender: {r[2]}\nReceiver: {r[3]}\nCity: {r[5]}\nStatus: {r[9]}\nBooked Date: {r[10]}")
        show_data(search_var.get())
    else:
        messagebox.showerror("Not Found", "No parcel found with this Tracking ID")

def clear():
    id_var.set(""); tracking_var.set(""); sender_var.set(""); receiver_var.set("")
    phone_var.set(""); city_var.set(""); address_var.set(""); weight_var.set("")
    status_var.set("Booked")

def check_login():
    if user_var.get() == "admin" and pass_var.get() == "admin":
        login_win.destroy()
        main_window()
    else:
        messagebox.showerror("Error", "Wrong Username or Password")

def main_window():
    global tree, id_var, tracking_var, sender_var, receiver_var, phone_var
    global city_var, address_var, weight_var, status_var, search_var
    root = tk.Tk()
    root.title("Courier Tracking System")
    root.geometry("1150x650")
    root.configure(bg="#e3f2fd")
    tk.Label(root, text="COURIER TRACKING SYSTEM", font=("Arial",18,"bold"),
             bg="#1565c0", fg="white").pack(fill="x", pady=5)

    id_var=tk.StringVar(); tracking_var=tk.StringVar(); sender_var=tk.StringVar()
    receiver_var=tk.StringVar(); phone_var=tk.StringVar(); city_var=tk.StringVar()
    address_var=tk.StringVar(); weight_var=tk.StringVar()
    status_var=tk.StringVar(value="Booked"); search_var=tk.StringVar()

    frame = tk.Frame(root, bg="#e3f2fd"); frame.pack(pady=10)
    labels = ["Sender Name","Receiver Name","Receiver Phone","City","Address","Weight (kg)"]
    vars_list = [sender_var, receiver_var, phone_var, city_var, address_var, weight_var]
    for i, (lab, var) in enumerate(zip(labels, vars_list)):
        tk.Label(frame, text=lab, bg="#e3f2fd", font=("Arial",10,"bold")).grid(row=i, column=0, padx=5, pady=4, sticky="w")
        tk.Entry(frame, textvariable=var, width=32).grid(row=i, column=1, padx=5, pady=4)

    tk.Label(frame, text="Status", bg="#e3f2fd", font=("Arial",10,"bold")).grid(row=6, column=0, padx=5, pady=4, sticky="w")
    ttk.Combobox(frame, textvariable=status_var, width=30, state="readonly",
                 values=["Booked","In Transit","Out for Delivery","Delivered","Returned"]).grid(row=6, column=1, padx=5, pady=4)

    btn_frame = tk.Frame(root, bg="#e3f2fd"); btn_frame.pack(pady=5)
    tk.Button(btn_frame, text="Book Parcel", width=14, bg="#1565c0", fg="white", command=add_parcel).grid(row=0,column=0,padx=5)
    tk.Button(btn_frame, text="Update", width=12, bg="#2e7d32", fg="white", command=update_parcel).grid(row=0,column=1,padx=5)
    tk.Button(btn_frame, text="Update Status", width=14, bg="#ef6c00", fg="white", command=update_status).grid(row=0,column=2,padx=5)
    tk.Button(btn_frame, text="Delete", width=12, bg="#c62828", fg="white", command=delete_parcel).grid(row=0,column=3,padx=5)
    tk.Button(btn_frame, text="Clear", width=12, command=clear).grid(row=0,column=4,padx=5)

    search_frame = tk.Frame(root, bg="#e3f2fd"); search_frame.pack(pady=10)
    tk.Label(search_frame, text="Tracking ID / Name / Phone:", bg="#e3f2fd", font=("Arial",10,"bold")).pack(side="left", padx=5)
    tk.Entry(search_frame, textvariable=search_var, width=28).pack(side="left", padx=5)
    tk.Button(search_frame, text="Track Parcel", bg="#1565c0", fg="white", command=track_parcel).pack(side="left", padx=5)
    tk.Button(search_frame, text="Search", command=lambda: show_data(search_var.get())).pack(side="left", padx=5)
    tk.Button(search_frame, text="Show All", command=lambda: show_data()).pack(side="left", padx=5)

    cols = ("ID","Tracking ID","Sender","Receiver","Phone","City","Weight","Price","Status","Date")
    tree = ttk.Treeview(root, columns=cols, show="headings", height=12)
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=110)
    tree.pack(fill="both", expand=True, padx=10, pady=10)
    tree.bind("<ButtonRelease-1>", select_row)
    tree.tag_configure("delivered", background="#c8e6c9")
    tree.tag_configure("returned", background="#ffcdd2")
    tree.tag_configure("out", background="#fff9c4")
    tree.tag_configure("transit", background="#bbdefb")
    show_data()
    root.mainloop()

if __name__ == "__main__":
    login_win = tk.Tk()
    login_win.title("Login")
    login_win.geometry("350x250")
    user_var = tk.StringVar(); pass_var = tk.StringVar()
    tk.Label(login_win, text="Courier Login", font=("Arial",16,"bold")).pack(pady=15)
    tk.Label(login_win, text="Username").pack()
    tk.Entry(login_win, textvariable=user_var).pack()
    tk.Label(login_win, text="Password").pack()
    tk.Entry(login_win, textvariable=pass_var, show="*").pack()
    tk.Button(login_win, text="Login", width=15, bg="#1565c0", fg="white", command=check_login).pack(pady=15)
    login_win.mainloop()
