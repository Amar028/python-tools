from jarvis import Jarvis

def main():
    jarvis = Jarvis()
    jarvis.greet()
    
    print("\n--- Commands ---")
    print("- type <text>  : Type text on screen")
    print("- open <app>  : Open application")
    print("- press <key> : Press keyboard key")
    print("- say <text>  : Just chat")
    print("- quit        : Exit")
    print("----------------\n")
    
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        
        if user_input.lower() in ['quit', 'exit', 'bye']:
            jarvis.speak("Goodbye! Have a great day.")
            break
        
        response = jarvis.chat(user_input)
        print(f"JARVIS: {response}")

if __name__ == "__main__":
    main()