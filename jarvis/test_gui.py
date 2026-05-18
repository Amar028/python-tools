import tkinter as tk

root = tk.Tk()
root.title("JARVIS")
root.geometry("100x60+1000+30")
root.attributes('-topmost', True)
root.configure(bg='#1a1a2e')

label = tk.Label(root, text="🤖", font=('Segoe UI', 24), bg='#1a1a2e', fg='#00ff88')
label.pack(expand=True)

print("Window should appear at top-right")
root.mainloop()