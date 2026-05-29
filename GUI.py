import threading
import customtkinter as ctk
from openai import OpenAI
import Speech_to_Text
import Text_to_Speech
from dotenv import load_dotenv
import os

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = "openrouter/owl-alpha"

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

chat_history = [
    {"role": "system", "content": "You are a helpful, concise AI assistant."}
]

# --- UI Setup ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

BG_COLOR = "#18230F"
CARD_COLOR = "#1E2B17"
ACCENT = "#255F38"
TEXT_COLOR = "#FFFFFF"
MUTED = "#7A8A75"

root = ctk.CTk()
root.title("THE GOAT")
root.geometry("1000x600")
root.minsize(800, 500)
root.configure(fg_color=BG_COLOR)

root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(1, weight=1)

# recording state
is_recording = False

def clear_chat():
    global chat_history
    chat_history = [{"role": "system", "content": "You are a helpful, concise AI assistant."}]
    for widget in chat_frame.winfo_children():
        widget.destroy()

# Header
header_frame = ctk.CTkFrame(root, fg_color="transparent")
header_frame.grid(row=0, column=0, pady=(25, 10), sticky="ew")
header_frame.grid_columnconfigure(0, weight=1, uniform="header")
header_frame.grid_columnconfigure(1, weight=0)
header_frame.grid_columnconfigure(2, weight=1, uniform="header")

title_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
title_frame.grid(row=0, column=1)

title = ctk.CTkLabel(title_frame, text="AI Assistant", font=("Segoe UI", 42, "bold"), text_color=ACCENT)
title.pack()
subtitle = ctk.CTkLabel(title_frame, text="Powered by Artificial Intelligence", font=("Segoe UI", 13), text_color=MUTED)
subtitle.pack(pady=(0, 5))

new_chat_btn = ctk.CTkButton(header_frame, text="New Chat", width=105, height=35, corner_radius=20,
                             font=("Segoe UI", 14, "bold"), fg_color=CARD_COLOR, hover_color="#22331C",
                             border_width=1, border_color="#2E5E4E", text_color=TEXT_COLOR, command=clear_chat)
new_chat_btn.grid(row=0, column=2, sticky="e", padx=(0, 40))

# Chat Area
chat_frame = ctk.CTkScrollableFrame(root, fg_color=CARD_COLOR, corner_radius=25, border_width=1, border_color="#22331C")
chat_frame.grid(row=1, column=0, padx=40, pady=(10, 15), sticky="nsew")

def add_message(sender, text):
    msg_container = ctk.CTkFrame(chat_frame, fg_color="transparent")
    msg_container.pack(fill="x", padx=10, pady=10)

    prefix_color = ACCENT if sender == "You" else ACCENT
    lbl_prefix = ctk.CTkLabel(msg_container, text=f"{sender}: ", font=("Segoe UI", 15, "bold"), text_color=prefix_color)
    lbl_prefix.pack(side="left", anchor="nw")

    lbl_msg = ctk.CTkLabel(msg_container, text=text, font=("Segoe UI", 15), text_color=TEXT_COLOR, justify="left", wraplength=700)
    lbl_msg.pack(side="left", anchor="nw", fill="x", expand=True, padx=(5, 10))

    if sender == "AI":
        speak_btn = ctk.CTkButton(msg_container, text="🔊", width=50, height=50, fg_color="#1E2B17", hover_color="#1E2B17",
                                  command=lambda t=text: threading.Thread(target=Text_to_Speech.Text_to_Speech, args=(t,), daemon=True).start())
        speak_btn.pack(side="right", anchor="ne")

    chat_frame._parent_canvas.yview_moveto(1.0)

# Typing indicator
_typing_widget = None

def show_typing():
    global _typing_widget
    _typing_widget = ctk.CTkFrame(chat_frame, fg_color="transparent")
    _typing_widget.pack(fill="x", padx=10, pady=4)
    ctk.CTkLabel(_typing_widget, text="AI: typing...", font=("Segoe UI", 14, "italic"), text_color=MUTED).pack(side="left")
    chat_frame._parent_canvas.yview_moveto(1.0)

def hide_typing():
    global _typing_widget
    if _typing_widget:
        _typing_widget.destroy()
        _typing_widget = None

# AI Logic
def fetch_ai_response(user_text):
    chat_history.append({"role": "user", "content": user_text})
    root.after(0, show_typing)

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=chat_history
        )
        ai_text = response.choices[0].message.content
        chat_history.append({"role": "assistant", "content": ai_text})
        root.after(0, hide_typing)
        root.after(0, add_message, "AI", ai_text)
    except Exception as e:
        root.after(0, hide_typing)
        root.after(0, add_message, "AI", f"[Error connecting to AI: {e}]")

    root.after(0, _reset_buttons)

def send_message(event=None):
    message = entry.get().strip()
    if not message:
        return
    entry.delete(0, "end")
    add_message("You", message)
    send_btn.configure(state="disabled")
    record_btn.configure(state="disabled")
    threading.Thread(target=fetch_ai_response, args=(message,), daemon=True).start()

# ── Ask button — fixed toggle ──────────────────────────────────────────────
def _reset_buttons():
    global is_recording
    is_recording = False
    send_btn.configure(state="normal")
    record_btn.configure(text="Ask", fg_color=CARD_COLOR, border_color="#2E5E4E", state="normal")

def _recording_thread():
    # Step 1 — show "Asking..." while mic is open (clickable so user can cancel)
    root.after(0, lambda: record_btn.configure(
        text="Asking...", fg_color="#1A4A2E", border_color="#2E5E4E", state="normal"
    ))

    user_input = Speech_to_Text.Speech_to_Text()

    # If user cancelled while mic was open → just reset
    if not is_recording:
        root.after(0, _reset_buttons)
        return

    if user_input:
        # Step 2 — got audio, now waiting for AI → lock button
        root.after(0, lambda: record_btn.configure(
            text="Asking...", fg_color="#1A4A2E", border_color="#2E5E4E", state="disabled"
        ))
        root.after(0, send_btn.configure, {"state": "disabled"})
        root.after(0, add_message, "You", user_input)
        fetch_ai_response(user_input)   # _reset_buttons called inside when done
    else:
        root.after(0, add_message, "AI", "⚠ Could not understand audio. Try again.")
        root.after(0, _reset_buttons)

def toggle_ask():
    global is_recording
    if not is_recording:
        # Start recording
        is_recording = True
        threading.Thread(target=_recording_thread, daemon=True).start()
    else:
        # Cancel
        is_recording = False
        _reset_buttons()

# Input Area
input_frame = ctk.CTkFrame(root, fg_color=CARD_COLOR, corner_radius=30, border_width=1, border_color="#22331C")
input_frame.grid(row=2, column=0, padx=40, pady=(0, 25), sticky="ew")

entry = ctk.CTkEntry(input_frame, placeholder_text="Message AI Assistant...", font=("Segoe UI", 15), height=40,
                     corner_radius=25, border_width=1, border_color="#2E5E4E", fg_color="#24321D")
entry.pack(side="left", fill="both", expand=True, padx=(8, 5), pady=7)

record_btn = ctk.CTkButton(input_frame, text="Ask", width=90, height=40, corner_radius=20,
                           font=("Segoe UI", 14, "bold"), fg_color=CARD_COLOR, hover_color="#22331C",
                           border_width=1, border_color="#2E5E4E", text_color=TEXT_COLOR, command=toggle_ask)
record_btn.pack(side="left", padx=(0, 8), pady=5)

send_btn = ctk.CTkButton(input_frame, text="Send", width=80, height=40, corner_radius=20,
                         font=("Segoe UI", 14, "bold"), fg_color=CARD_COLOR, hover_color="#22331C",
                         border_width=1, border_color="#2E5E4E", text_color=TEXT_COLOR, command=send_message)
send_btn.pack(side="right", padx=(0, 8), pady=5)

entry.bind("<Return>", lambda event: send_message())

root.mainloop()