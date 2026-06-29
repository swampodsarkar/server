import tkinter as tk
from tkinter import ttk, messagebox
import threading
from nesco import NescoPrepaid

class NescoUI:
    def __init__(self, root):
        self.root = root
        root.title("NESCO Prepaid Manager")
        root.geometry("750x500")
        root.configure(bg="#f5f5f5")

        style = ttk.Style()
        style.theme_use("clam")

        main_frame = ttk.Frame(root, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="NESCO Prepaid Account", font=("Segoe UI", 16, "bold")).pack(pady=5)

        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=10)

        ttk.Label(input_frame, text="Customer Number:", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)
        self.customer_entry = ttk.Entry(input_frame, width=20, font=("Segoe UI", 10))
        self.customer_entry.pack(side=tk.LEFT, padx=5)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        buttons = [
            ("Check Balance", self.get_balance),
            ("Customer Info", self.get_customer_info),
            ("Recharge History", self.get_recharge_history),
            ("Monthly Usage", self.get_monthly_consumption),
        ]

        for text, cmd in buttons:
            ttk.Button(btn_frame, text=text, command=cmd, width=18).pack(side=tk.LEFT, padx=3)

        self.output = tk.Text(main_frame, height=18, font=("Consolas", 9), bg="white", fg="#222", relief=tk.SUNKEN, borderwidth=2)
        self.output.pack(fill=tk.BOTH, expand=True, pady=10)

        scrollbar = ttk.Scrollbar(self.output, command=self.output.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output.config(yscrollcommand=scrollbar.set)

        self.customer_entry.bind("<Return>", lambda e: self.get_balance())

    def _get_client(self):
        num = self.customer_entry.get().strip()
        if not num or not num.isdigit():
            messagebox.showerror("Error", "Enter a valid numeric customer number")
            return None
        return NescoPrepaid(num)

    def _run(self, func, title):
        client = self._get_client()
        if not client: return
        self.output.delete(1.0, tk.END)
        self.output.insert(tk.END, f"Fetching {title}...\n")

        def task():
            try:
                result = func(client)
                self.root.after(0, lambda: self._display(result))
            except Exception as e:
                self.root.after(0, lambda: self._show_error(str(e)))

        threading.Thread(target=task, daemon=True).start()

    def _display(self, data):
        self.output.delete(1.0, tk.END)
        if isinstance(data, str):
            self.output.insert(tk.END, data)
        elif isinstance(data, tuple):
            rows, headers = data
            if not rows:
                self.output.insert(tk.END, "No data found.")
                return
            col_widths = [len(h) for h in headers]
            for row in rows:
                for i, cell in enumerate(row):
                    col_widths[i] = max(col_widths[i], len(str(cell)))
            sep = "  ".join(h.ljust(w) for h, w in zip(headers, col_widths))
            self.output.insert(tk.END, sep + "\n")
            self.output.insert(tk.END, "-" * len(sep) + "\n")
            for row in rows:
                line = "  ".join(str(c).ljust(w) for c, w in zip(row, col_widths))
                self.output.insert(tk.END, line + "\n")

    def _show_error(self, msg):
        self.output.delete(1.0, tk.END)
        self.output.insert(tk.END, f"Error: {msg}")

    def get_balance(self):
        self._run(lambda c: c.get_balance(), "balance")

    def get_customer_info(self):
        self._run(lambda c: c.get_customer_info(), "customer info")

    def get_recharge_history(self):
        self._run(lambda c: c.get_recharge_history(), "recharge history")

    def get_monthly_consumption(self):
        self._run(lambda c: c.get_monthly_consumption(), "monthly consumption")

if __name__ == "__main__":
    root = tk.Tk()
    NescoUI(root)
    root.mainloop()
