import ollama
import pyttsx3
import subprocess
import pyautogui
import time
import tkinter as tk
import threading

MODEL = "qwen2.5-coder:3b"

def speak(text):
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)
    engine.say(text)
    engine.runAndWait()

def chat(user_input):
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are JARVIS - witty, short replies. Can type text, open apps, press keys."},
            {"role": "user", "content": user_input}
        ]
    )
    return response['message']['content']

def process_actions(response):
    response_lower = response.lower()
    
    if "type " in response_lower:
        for line in response.split('\n'):
            if line.strip().startswith("type "):
                text = line.strip()[5:].strip('"').strip("'")
                pyautogui.write(text)
                time.sleep(0.2)
    
    if "open " in response_lower:
        words = response.split()
        for i, word in enumerate(words):
            if word.lower() == "open" and i + 1 < len(words):
                app = words[i + 1].strip('.,!?')
                subprocess.Popen(f"start {app}", shell=True)
                break
    
    if "press " in response_lower:
        for line in response.split('\n'):
            if line.strip().startswith("press "):
                key = line.strip()[6:].strip().lower()
                pyautogui.press(key)

def on_submit(entry, chat_area):
    text = entry.get().strip()
    if not text:
        return
    
    chat_area.config(state='normal')
    chat_area.insert(tk.END, f"You: {text}\n", 'user')
    entry.delete(0, tk.END)
    chat_area.see(tk.END)
    chat_area.config(state='disabled')
    
    def run():
        try:
            response = chat(text)
            process_actions(response)
            
            chat_area.config(state='normal')
            chat_area.insert(tk.END, f"JARVIS: {response}\n\n", 'jarvis')
            chat_area.see(tk.END)
            chat_area.config(state='disabled')
            
            speak(response)
        except Exception as e:
            chat_area.config(state='normal')
            chat_area.insert(tk.END, f"Error: {e}\n\n", 'error')
            chat_area.config(state='disabled')
    
    threading.Thread(target=run, daemon=True).start()

def close_window(root):
    root.destroy()
    exit()

def main():
    root = tk.Tk()
    root.title("JARVIS")
    root.geometry("400x400+100+100")
    root.attributes('-topmost', True)
    root.configure(bg='#1a1a2e')
    
    chat_area = tk.Text(
        root,
        font=('Segoe UI', 10),
        bg='#252540',
        fg='#ccc',
        wrap=tk.WORD,
        state='disabled'
    )
    chat_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    chat_area.tag_config('user', foreground='#00ff88')
    chat_area.tag_config('jarvis', foreground='#ff79c6')
    chat_area.tag_config('error', foreground='#ff4444')
    
    entry = tk.Entry(
        root,
        font=('Segoe UI', 12),
        bg='#252540',
        fg='#fff',
        insertbackground='#00ff88'
    )
    entry.pack(fill=tk.X, padx=10, pady=(0,10))
    entry.bind('<Return>', lambda e: on_submit(entry, chat_area))
    entry.focus_set()
    
    def on_close():
        root.destroy()
        exit()
    
    root.protocol("WM_DELETE_WINDOW", on_close)
    
    chat_area.config(state='normal')
    chat_area.insert(tk.END, "JARVIS: Hey! Click icon and type. Try 'open chrome'\n\n", 'jarvis')
    chat_area.config(state='disabled')
    
    root.mainloop()

if __name__ == "__main__":
    main()