#=====================
# ChatbotManager Class
#=====================

# Class to implement the previous conversations
# Within the sides of the chatbot interface

class ChatManager:

    def __init__(self):

        # Stores the chat name and their histories
        self.chats = { "Chat 1": ""}

        # Tracks the current chat
        self.current_chat = "Chat 1"

    def get_chat_list(self):

        # Returns the list of all the chatbot conversations
        return list(self.chats.keys())

    def new_chat(self, name):

        # Creates new chat for the user
        if name not in self.chats:
            self.chats[name] = ""
            self.current_chat = name

    def select_chat(self, name):

        # To switch to a different existing conversation

        if name in self.chats:
            self.current_chat = name

    # To add a message from the user to the current chat conversation

    def add_user_message(self, text):
        self.chats[self.current_chat] += f"User: {text}\n"

    # Add a chatbot message to current chat conversation

    def add_bot_message(self, text):
        self.chats[self.current_chat] += f"Chatbot: {text}\n\n"

    # Return the history of the current chat conversation

    def get_current_history(self):
        return self.chats[self.current_chat]

    # Clears current chat conversation

    def clear_current_chat(self):
        self.chats[self.current_chat] = ""

    # Saves the current chat conversation

    def save_current_chat(self, filename):
        with open(filename, "w", encoding="utf-8") as file:
            file.write(self.chats[self.current_chat])