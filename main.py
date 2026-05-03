import customtkinter as ctk
from tkinter import messagebox, ttk
import pandas as pd
import os
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

# --- Configuration & Styling ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
DB_FILE = "users_db.xlsx"

# --- 1. Pop-out Windows ---

class CreateAccountWindow(ctk.CTkToplevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Register New User")
        self.geometry("400x450")
        self.attributes("-topmost", True)

        ctk.CTkLabel(self, text="Create New Account", font=("Arial", 20, "bold")).pack(pady=20)

        self.new_user = ctk.CTkEntry(self, placeholder_text="Enter Username", width=250)
        self.new_user.pack(pady=10)

        self.new_pass = ctk.CTkEntry(self, placeholder_text="Enter Password", show="*", width=250)
        self.new_pass.pack(pady=10)

        self.confirm_pass = ctk.CTkEntry(self, placeholder_text="Confirm Password", show="*", width=250)
        self.confirm_pass.pack(pady=10)

        ctk.CTkButton(self, text="Register User", command=self.register_user).pack(pady=30)

    def register_user(self):
        user = self.new_user.get().strip()
        pwd = self.new_pass.get()
        confirm = self.confirm_pass.get()

        if not user or not pwd:
            messagebox.showwarning("Input Error", "Fields cannot be empty.")
            return

        if pwd != confirm:
            messagebox.showerror("Error", "Passwords do not match.")
            return

        try:
            df = pd.read_excel(DB_FILE)
        except:
            df = pd.DataFrame(columns=["Username", "Password", "Date Created", "Timestamp"])

        if user in df['Username'].values:
            messagebox.showerror("Error", "Username already exists.")
        else:
            now = datetime.now()
            new_data = pd.DataFrame([[
                user, 
                pwd, 
                now.strftime("%Y-%m-%d"), 
                now.strftime("%H:%M:%S")
            ]], columns=["Username", "Password", "Date Created", "Timestamp"])
            
            df = pd.concat([df, new_data], ignore_index=True)
            df.to_excel(DB_FILE, index=False)
            messagebox.showinfo("Success", f"Account for {user} created successfully!")
            self.destroy()

class ReportProblemWindow(ctk.CTkToplevel):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title("Report a Problem")
        self.geometry("400x450")
        self.attributes("-topmost", True)
        ctk.CTkLabel(self, text="Submit Issue", font=("Arial", 18, "bold")).pack(pady=15)
        self.email_entry = ctk.CTkEntry(self, placeholder_text="Your Email", width=300)
        self.email_entry.pack(pady=10)
        self.problem_entry = ctk.CTkTextbox(self, width=300, height=150)
        self.problem_entry.pack(pady=10)
        ctk.CTkButton(self, text="Submit Report", command=self.send_report).pack(pady=20)

    def send_report(self):
        # Email functionality placeholder (requires App Password)
        messagebox.showinfo("Report", "Feature active. SMTP would send now.")
        self.destroy()

# --- 2. Dashboard Window ---

class Dashboard(ctk.CTk):
    def __init__(self, username):
        super().__init__()
        self.title("Device Inventory Dashboard")
        self.geometry("1000x600")

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        ctk.CTkLabel(self.sidebar, text="INVENTORY", font=("Arial", 20, "bold")).pack(pady=30)
        ctk.CTkButton(self.sidebar, text="Logout", fg_color="#911b1b", command=self.logout).pack(side="bottom", pady=20)

        # Content
        self.content = ctk.CTkFrame(self)
        self.content.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        ctk.CTkLabel(self.content, text=f"Welcome, {username}", font=("Arial", 24)).pack(anchor="w", pady=10)

        cols = ("ID", "Device", "Serial", "Status")
        self.tree = ttk.Treeview(self.content, columns=cols, show="headings")
        for col in cols: self.tree.heading(col, text=col)
        self.tree.pack(fill="both", expand=True)
        self.tree.insert("", "end", values=("101", "Workstation PC", "SN-8821", "Active"))

    def logout(self):
        self.destroy()
        App().mainloop()

# --- 3. Main Login Application ---

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Inventory System Login")
        self.geometry("500x700")
        self.initialize_db()

        # Login UI
        self.frame = ctk.CTkFrame(self)
        self.frame.pack(pady=40, padx=40, fill="both", expand=True)

        ctk.CTkLabel(self.frame, text="System Login", font=("Arial", 24, "bold")).pack(pady=20)
        self.u_entry = ctk.CTkEntry(self.frame, placeholder_text="Username", width=280)
        self.u_entry.pack(pady=10)
        self.p_entry = ctk.CTkEntry(self.frame, placeholder_text="Password", show="*", width=280)
        self.p_entry.pack(pady=10)
        
        ctk.CTkButton(self.frame, text="Login", command=self.login, width=280).pack(pady=15)
        
        # --- Create Account Button ---
        ctk.CTkButton(self.frame, text="Create New Account", 
                     fg_color="transparent", border_width=2, 
                     command=self.open_create_acc, width=280).pack(pady=10)

        self.mode_switch = ctk.CTkSwitch(self.frame, text="Dark Mode", command=self.toggle_mode)
        self.mode_switch.select() 
        self.mode_switch.pack(pady=20)

        # Footer
        self.footer = ctk.CTkFrame(self, fg_color="transparent")
        self.footer.pack(side="bottom", fill="x", padx=20, pady=15)

        self.p_link = ctk.CTkLabel(self.footer, text="Privacy Policy", font=("Arial", 11, "underline"), cursor="hand2")
        self.p_link.pack(side="left")
        self.p_link.bind("<Button-1>", lambda e: messagebox.showinfo("Privacy", "Stored locally in Excel."))

        self.c_link = ctk.CTkLabel(self.footer, text="Contact Us", font=("Arial", 11, "underline"), cursor="hand2")
        self.c_link.place(relx=0.5, rely=0.5, anchor="center")
        self.c_link.bind("<Button-1>", lambda e: messagebox.showinfo("Contact", "support@example.com"))

        self.r_link = ctk.CTkLabel(self.footer, text="Report a Problem", font=("Arial", 11, "underline"), cursor="hand2")
        self.r_link.pack(side="right")
        self.r_link.bind("<Button-1>", lambda e: ReportProblemWindow(self))

    def toggle_mode(self):
        mode = "dark" if self.mode_switch.get() == 1 else "light"
        ctk.set_appearance_mode(mode)
        self.mode_switch.configure(text=f"{mode.capitalize()} Mode")

    def initialize_db(self):
        if not os.path.exists(DB_FILE):
            pd.DataFrame(columns=["Username", "Password", "Date Created", "Timestamp"]).to_excel(DB_FILE, index=False)

    def open_create_acc(self):
        CreateAccountWindow(self)

    def login(self):
        u, p = self.u_entry.get(), self.p_entry.get()
        try:
            df = pd.read_excel(DB_FILE)
            if not df[(df['Username'] == u) & (df['Password'].astype(str) == str(p))].empty:
                messagebox.showinfo("Welcome", "Login Successful")
                self.destroy()
                Dashboard(u).mainloop()
            else:
                messagebox.showerror("Error", "Invalid Username or Password")
        except Exception as e:
            messagebox.showerror("DB Error", str(e))

if __name__ == "__main__":
    app = App()
    app.mainloop()