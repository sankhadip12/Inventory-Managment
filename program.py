import customtkinter as ctk
import sqlite3
import csv
import matplotlib.pyplot as plt
from tkinter import ttk, filedialog, messagebox
from fpdf import FPDF

# ---------------- DATABASE ----------------

conn = sqlite3.connect("inventory.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS items(
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT,
quantity TEXT,
price TEXT
)
""")

conn.commit()

# ---------------- LOGIN ----------------

USERNAME = "admin"
PASSWORD = "1234"

# ---------------- TEAM WINDOW ----------------

def show_team():

    team = ctk.CTkToplevel()
    team.geometry("400x350")
    team.title("Project Team")

    ctk.CTkLabel(team,text="Project Team",font=("Arial",22)).pack(pady=20)

    members = [
        "Devansh Kumar Gupta - 699",
        "Sankhadip Das - 700",
        "Koustav Roy - 680",
        "Raveena - 695",
        "Sumappriyan - 734",
        "Isha - 735"
    ]

    for m in members:
        ctk.CTkLabel(team,text=m,font=("Arial",15)).pack(pady=5)

# ---------------- INVENTORY FUNCTIONS ----------------

def add_item():

    name=name_entry.get().strip()
    qty=qty_entry.get().strip()
    price=price_entry.get().strip()

    if name=="" or qty=="" or price=="":
        messagebox.showwarning("Warning","Fill all fields")
        return

    cur.execute("INSERT INTO items(name,quantity,price) VALUES(?,?,?)",(name,qty,price))
    conn.commit()

    display_items()
    update_dashboard()

def update_item():

    selected=table.focus()

    if not selected:
        return

    values=table.item(selected,"values")

    cur.execute("UPDATE items SET name=?,quantity=?,price=? WHERE name=?",
                (name_entry.get(),qty_entry.get(),price_entry.get(),values[0]))

    conn.commit()

    display_items()
    update_dashboard()

def delete_item():

    selected=table.focus()

    if not selected:
        return

    values=table.item(selected,"values")

    cur.execute("DELETE FROM items WHERE name=?",(values[0],))
    conn.commit()

    display_items()
    update_dashboard()

# ---------------- DISPLAY ITEMS ----------------

def display_items():

    for row in table.get_children():
        table.delete(row)

    cur.execute("SELECT name,quantity,price FROM items")
    rows=cur.fetchall()

    for r in rows:
        table.insert("", "end", values=r)

    check_low_stock()

# ---------------- SEARCH ----------------

def search_item():

    keyword=search_entry.get()

    for row in table.get_children():
        table.delete(row)

    cur.execute("SELECT name,quantity,price FROM items WHERE name LIKE ?",('%'+keyword+'%',))
    rows=cur.fetchall()

    for r in rows:
        table.insert("", "end", values=r)

# ---------------- CSV IMPORT ----------------

def import_csv():

    file=filedialog.askopenfilename(filetypes=[("CSV files","*.csv")])

    if not file:
        return

    with open(file) as f:

        reader=csv.DictReader(f)

        for row in reader:
            cur.execute("INSERT INTO items(name,quantity,price) VALUES(?,?,?)",
                        (row["name"],row["quantity"],row["price"]))

    conn.commit()

    display_items()
    update_dashboard()

# ---------------- CSV EXPORT ----------------

def export_csv():

    file=filedialog.asksaveasfilename(defaultextension=".csv")

    if not file:
        return

    cur.execute("SELECT name,quantity,price FROM items")
    rows=cur.fetchall()

    with open(file,"w",newline="") as f:

        writer=csv.writer(f)

        writer.writerow(["name","quantity","price"])

        for r in rows:
            writer.writerow(r)

    messagebox.showinfo("Success","CSV Exported")

# ---------------- PDF REPORT ----------------

def generate_pdf():

    cur.execute("SELECT name,quantity,price FROM items")
    rows=cur.fetchall()

    file_path=filedialog.asksaveasfilename(defaultextension=".pdf",
                                           filetypes=[("PDF files","*.pdf")])

    if not file_path:
        return

    pdf=FPDF()
    pdf.add_page()

    pdf.set_font("Arial",size=14)

    pdf.cell(200,10,"Inventory Report",ln=True,align="C")
    pdf.ln(10)

    for r in rows:
        pdf.cell(200,10,f"{r[0]} | Qty:{r[1]} | Price:{r[2]}",ln=True)

    pdf.output(file_path)

    messagebox.showinfo("Success","PDF saved successfully")

# ---------------- DASHBOARD ----------------

def update_dashboard():

    cur.execute("SELECT COUNT(*) FROM items")
    items=cur.fetchone()[0]

    cur.execute("SELECT SUM(CAST(quantity AS INTEGER)) FROM items")
    stock=cur.fetchone()[0]

    if stock is None:
        stock=0

    items_label.configure(text=f"Items: {items}")
    stock_label.configure(text=f"Stock: {stock}")

# ---------------- LOW STOCK ----------------

def check_low_stock():

    cur.execute("SELECT name FROM items WHERE CAST(quantity AS INTEGER)<5")
    low=cur.fetchall()

    if low:
        low_label.configure(text="Low Stock: "+",".join(i[0] for i in low))
    else:
        low_label.configure(text="Low Stock: None")

# ---------------- ADVANCED GRAPH ----------------

def show_graph():

    cur.execute("SELECT name,quantity FROM items")
    data=cur.fetchall()

    if not data:
        messagebox.showwarning("No Data","No items in inventory")
        return

    names=[]
    qty=[]

    for item in data:

        name=str(item[0])
        quantity=item[1]

        if quantity=="" or quantity is None:
            continue

        try:
            quantity=int(quantity)
        except:
            continue

        names.append(name)
        qty.append(quantity)

    if not names:
        messagebox.showwarning("Error","Invalid data")
        return

    plt.figure()
    plt.bar(names,qty)
    plt.xlabel("Items")
    plt.ylabel("Quantity")
    plt.title("Inventory Stock Levels")
    plt.show()

    plt.figure()
    plt.pie(qty,labels=names,autopct='%1.1f%%')
    plt.title("Inventory Distribution")
    plt.show()

# ---------------- LOGIN ----------------

def login():

    if user_entry.get()==USERNAME and pass_entry.get()==PASSWORD:
        login_window.destroy()
        main_app()
    else:
        messagebox.showerror("Error","Invalid Login")

# ---------------- MAIN APP ----------------

def main_app():

    global table,name_entry,qty_entry,price_entry
    global items_label,stock_label,low_label,search_entry

    app=ctk.CTk()
    app.geometry("1200x650")
    app.title("Inventory Management System")

    sidebar=ctk.CTkFrame(app,width=200)
    sidebar.pack(side="left",fill="y")

    ctk.CTkLabel(sidebar,text="Dashboard",font=("Arial",20)).pack(pady=20)

    ctk.CTkButton(sidebar,text="Import CSV",command=import_csv).pack(pady=10)
    ctk.CTkButton(sidebar,text="Export CSV",command=export_csv).pack(pady=10)
    ctk.CTkButton(sidebar,text="Generate PDF",command=generate_pdf).pack(pady=10)
    ctk.CTkButton(sidebar,text="Stock Graph",command=show_graph).pack(pady=10)
    ctk.CTkButton(sidebar,text="Project Team",command=show_team).pack(pady=10)

    top=ctk.CTkFrame(app)
    top.pack(pady=10)

    items_label=ctk.CTkLabel(top,text="Items:0",width=150)
    items_label.grid(row=0,column=0,padx=10)

    stock_label=ctk.CTkLabel(top,text="Stock:0",width=150)
    stock_label.grid(row=0,column=1,padx=10)

    low_label=ctk.CTkLabel(top,text="Low Stock:None",text_color="red")
    low_label.grid(row=1,column=0,columnspan=3)

    form=ctk.CTkFrame(app)
    form.pack(pady=10)

    name_entry=ctk.CTkEntry(form,placeholder_text="Item Name")
    name_entry.grid(row=0,column=0,padx=10)

    qty_entry=ctk.CTkEntry(form,placeholder_text="Quantity")
    qty_entry.grid(row=0,column=1,padx=10)

    price_entry=ctk.CTkEntry(form,placeholder_text="Price")
    price_entry.grid(row=0,column=2,padx=10)

    ctk.CTkButton(form,text="Add",command=add_item).grid(row=1,column=0,pady=10)
    ctk.CTkButton(form,text="Update",command=update_item).grid(row=1,column=1,pady=10)
    ctk.CTkButton(form,text="Delete",command=delete_item).grid(row=1,column=2,pady=10)

    search_frame=ctk.CTkFrame(app)
    search_frame.pack()

    search_entry=ctk.CTkEntry(search_frame,placeholder_text="Search Item")
    search_entry.grid(row=0,column=0,padx=10)

    ctk.CTkButton(search_frame,text="Search",command=search_item).grid(row=0,column=1)

    table=ttk.Treeview(app,columns=("Name","Quantity","Price"),show="headings")

    table.heading("Name",text="Item")
    table.heading("Quantity",text="Quantity")
    table.heading("Price",text="Price")

    table.pack(fill="both",expand=True,pady=20)

    display_items()
    update_dashboard()

    app.mainloop()

# ---------------- LOGIN WINDOW ----------------

login_window=ctk.CTk()
login_window.geometry("350x250")
login_window.title("Inventory Login")

ctk.CTkLabel(login_window,text="Inventory Login",font=("Arial",22)).pack(pady=20)

user_entry=ctk.CTkEntry(login_window,placeholder_text="Username")
user_entry.pack(pady=10)

pass_entry=ctk.CTkEntry(login_window,placeholder_text="Password",show="*")
pass_entry.pack(pady=10)

ctk.CTkButton(login_window,text="Login",command=login).pack(pady=20)

login_window.mainloop()
