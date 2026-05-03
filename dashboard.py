import customtkinter as ctk

class Dashboard(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Main Dashboard")
        self.geometry("600x400")
        ctk.CTkLabel(self, text="Welcome to the Dashboard", font=("Arial", 24)).pack(pady=20)

if __name__ == "__main__":
    app = Dashboard()
    app.mainloop()