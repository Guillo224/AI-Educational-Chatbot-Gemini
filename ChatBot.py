#====================================
# ChatBot.py
# Main program
#====================================

import tkinter as tk
from tkinter import scrolledtext
import threading # To avoid freeze or delay in the chatbot
import google.generativeai as genai
import os
from dotenv import load_dotenv
from ChatbotManager import ChatManager # Importing the ChatManager class
import warnings
warnings.filterwarnings("ignore")

# CHATBOT SETUP

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY") # API Key
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.0-flash") # AI Model
session = model.start_chat()

# COLOR THEMES (background)
# Constant variable for the colors

COLOR_THEMES = {"dark": "#1e1e1e", "light": "#f5f5f5"} # Black & White

# Main application using tkinter frames

# Function to define the menu screen
def build_menu_screen(root, state, switch_to_chat, switch_theme):

    color_theme = COLOR_THEMES[state["theme"]]

    menu_frame = tk.Frame(root, bg=color_theme)
    menu_frame.pack(fill=tk.BOTH, expand=True)

    # Chatbot Title
    title = tk.Label(
        menu_frame,
        text="AI CHATBOT ASSISTANT",
        font=("Times New Roman", 32, "bold"),
        bg=color_theme,
        fg="#18A0FB"
    )
    title.pack(pady=60)

    # Adding image to the menu screen

    menu_image = tk.PhotoImage(file = "img.png")
    menu_frame.menu_image = menu_image

    label_image = tk.Label(menu_frame, image=menu_image, bg=color_theme)
    label_image.pack(pady=(0, 40))

    # Button to start the chatbot and its configuration

    start_button = tk.Button(
        menu_frame,
        text="Start Chat",
        font=("Segoe UI", 16),
        bg="#1776ad",
        fg="white",
        relief="flat",
        width=12,
        command=lambda: switch_to_chat(menu_frame)
    )
    start_button.pack(pady=15)

    # Button to switch background colors

    theme_button = tk.Button(
        menu_frame,
        text="Switch Theme",
        font=("Segoe UI", 12),
        bg="#050505",
        fg="white",
        relief="flat",
        width=12,
        command=switch_theme
    )
    theme_button.pack(pady=15)

    return menu_frame

# Function to build the chatbot screen

def build_chat_screen(root, state, switch_to_menu):

    color_theme = COLOR_THEMES[state["theme"]]

    chat_frame = tk.Frame(root, bg=color_theme)
    chat_frame.pack(fill=tk.BOTH, expand=True)

    # Chatbot header
    header = tk.Frame(chat_frame, bg=color_theme)
    header.pack(fill=tk.X, pady=10)

    # Chatbot prompt title

    title = tk.Label(
        header,
        text="💬 Hello! How can I help you today?",
        font=("Segoe UI", 16, "bold"),
        bg=color_theme,
        fg="#6309bd"
    )
    title.pack(side=tk.LEFT, padx=10)

    # Button to return menu screen

    back_button = tk.Button(
        header,
        text="Back",
        bg="#333333",
        fg="white",
        relief="flat",
        command=lambda: switch_to_menu(chat_frame)
    )
    back_button.pack(side=tk.RIGHT, padx=10)

    chat_box = scrolledtext.ScrolledText(
        chat_frame,
        wrap=tk.WORD,
        bg=color_theme,
        fg="white",
        font=("Segoe UI", 11),
        relief="flat",
        width=50,
        height=18
    )
    chat_box.pack(padx=15, pady=10, fill=tk.BOTH, expand=True)

    # To load the current chat history

    chat_box.config(state=tk.NORMAL)
    chat_box.insert(tk.END, state["handler"].get_current_history())
    chat_box.config(state=tk.DISABLED)

    chat_box.tag_config("user", foreground="#0e0ee6") # User text color
    chat_box.tag_config("bot", foreground="#18A0FB") # Chatbot response text color

    # Method for new chat

    def new_chat():
        chat_index = len(state["handler"].get_chat_list()) + 1
        new_name = f"Chat {chat_index}"

        state["handler"].new_chat(new_name)

        # To clear text area
        chat_box.config(state=tk.NORMAL)
        chat_box.delete(1.0, tk.END)
        chat_box.config(state=tk.DISABLED)

        # Reset the chatbot session

        state["chat_session"] = model.start_chat()
        print(f"New chat started: {new_name}")

        # Button to create a new empty chat

    new_chat_button = tk.Button(
        header,
        text="Clear Chat",
        font=("Segoe UI", 9),
        bg="#4c6ef5",
        fg="white",
        relief="flat",
        width=8,
        command=lambda: new_chat()
    )
    new_chat_button.pack(side=tk.RIGHT, padx=10)

    # Method use to save the current chat into txt file

    def save_current_chat():
        filename = state["handler"].current_chat + ".txt"
        state["handler"].save_current_chat(filename)
        print(f"Chat conversation saved to {filename}")

    save_button = tk.Button(
        header,
        text="Save Chat",
        bg="#eb630e",
        fg="white",
        relief="flat",
        command=lambda: save_current_chat()
    )
    save_button.pack(side=tk.RIGHT, padx=10)

    # Chatbot area
    # Here is where the information given is display

    input_frame = tk.Frame(chat_frame, bg=color_theme)
    input_frame.pack(fill=tk.X, padx=15, pady=10)

    entry_field = tk.Entry(
        input_frame,
        font=("Segoe UI", 12),
        bg="#2d2d2d",
        fg="white",
        relief="flat",
        insertbackground="white"
    )
    entry_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

    # Method that lets the user send a message

    def send_message(event=None):
        user_entry_text = entry_field.get().strip()
        if not user_entry_text:
            return None

        entry_field.delete(0, tk.END)

        # Updated chatbot history in memory

        state["handler"].add_user_message(user_entry_text)

        # Shows user given message

        chat_box.config(state=tk.NORMAL)
        chat_box.insert(tk.END, f"User: {user_entry_text}\n\n", "user")
        chat_box.config(state=tk.DISABLED)
        chat_box.yview(tk.END)

        # Method for the background thread for the chatbot assistant

        def bot_task(text_message):
            try:
                response = state["chat_session"].send_message(text_message)
                reply = response.text
            except Exception as e:
                reply = f"Error contacting the Chatbot: {e}"

            # Updated chatbot reply to the user

            state["handler"].add_bot_message(reply)

            # Shows chatbot response

            chat_box.config(state=tk.NORMAL)
            chat_box.insert(tk.END, f"Chatbot: {reply}\n\n", "bot")
            chat_box.config(state=tk.DISABLED)
            chat_box.yview(tk.END)

        # To avoid shutters between conversations

        threading.Thread(target=bot_task, args=(user_entry_text,)).start()

        return None

    entry_field.bind("<Return>", send_message)

    # Button to send message configuration

    send_button = tk.Button(
        input_frame,
        text="Send",
        font=("Segoe UI", 12),
        bg="#00bfa6",
        fg="white",
        relief="flat",
        command=send_message
    )
    send_button.pack(side=tk.RIGHT)

    return chat_frame

chat_handler = ChatManager() # Instance of the manager class

# Function to show the chatbot menu

def show_menu(root, state):

    # Clears every text in window

    for widget in root.winfo_children():
        widget.destroy()

    # Method that allows the user to go back to the chat

    def switch_to_chat(menu_frame):
        menu_frame.pack_forget()
        build_chat_screen(root, state, switch_to_menu)

    # Method that allows switching to the menu

    def switch_to_menu(chat_frame):
        chat_frame.pack_forget()
        show_menu(root, state)

    # Method to change background theme

    def switch_bg_theme():

        # Change background theme
        state["theme"] = "light" if state["theme"] == "dark" else "dark"
        show_menu(root, state)

    # To create a new chat conversation

    def create_chat():
        chat_index = len(state["handler"].get_chat_list()) + 1
        new_name = f"Chat {chat_index}"

        # Create new chat
        state["handler"].new_chat(new_name)

        # To show updated chat state
        show_menu(root, state)

    build_menu_screen(root, state, switch_to_chat, switch_bg_theme)

# Starts the app
try:
    root = tk.Tk() # Creates main window
    root.geometry("650x600") # Window size
    root.title("Chatbot AI Assistant") # Window title

    # App Icon
    image_icon = tk.PhotoImage(file="img_1.png")
    root.iconphoto(True, image_icon)

    # Dictionary of state for the current background color
    #  And Chatbot history
    state = {"theme": "light", "handler": chat_handler, "chat_session": session} # History starts empty
    show_menu(root, state)
    root.mainloop() # Runs the program

except Exception as e:
    import traceback
    traceback.print_exc()
    input("An error occurred. Press Enter to exit.")