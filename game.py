# game.py
# The main application GUI (Tkinter) - Duck Ending visual update (Fixed)

import tkinter as tk
import time
from tkinter import scrolledtext
from vm import VirtualMachine


class GameApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Ascension Exploit")
        self.geometry("600x600")
        
        self.vm = VirtualMachine()
        self.cowlimit = 0
        self.ducklimit = 0 # Added for duck easter egg count

        # Configure default colors
        self.default_bg = "#1a1a1a"
        self.default_text_bg = "#0f0f0f"
        self.default_text_fg = "#00ff41"
        self.default_entry_bg = "#2c2c2c"
        self.default_entry_highlight = "#333"

        self.configure(bg=self.default_bg)

        # Output console
        self.console_output = scrolledtext.ScrolledText(
            self,
            wrap=tk.WORD,
            bg=self.default_text_bg,
            fg=self.default_text_fg,
            font=("Courier", 11),
            insertbackground=self.default_text_fg, # Cursor color
            selectbackground="#008020",
            state="disabled", # Read-only
            borderwidth=0,
            highlightthickness=0
        )
        self.console_output.pack(expand=True, fill="both", padx=10, pady=(10, 5))

        # --- TAG CONFIGURATION FOR RED TEXT ---
        self.console_output.tag_configure("error", foreground="#FF4136")
        self.console_output.tag_configure("duck_red", foreground="#FF4136")

        # Input line
        self.input_frame = tk.Frame(self, bg=self.default_bg)
        self.input_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.prompt_label = tk.Label(
            self.input_frame,
            text=">",
            font=("Courier", 11, "bold"),
            fg=self.default_text_fg,
            bg=self.default_bg
        )
        self.prompt_label.pack(side=tk.LEFT)

        self.command_entry = tk.Entry(
            self.input_frame,
            bg=self.default_entry_bg,
            fg=self.default_text_fg,
            font=("Courier", 11),
            insertbackground=self.default_text_fg,
            borderwidth=0,
            highlightthickness=1,
            highlightcolor=self.default_text_fg,
            highlightbackground=self.default_entry_highlight
        )
        self.command_entry.pack(side=tk.LEFT, expand=True, fill="x", padx=5)
        self.command_entry.bind("<Return>", self.process_command)
        
        # Welcome message
        self.write_to_console("Crack The machine\nType 'read readme.txt' to begin.\n")

        # --- FOCUS FIX ---
        self.after(50, self.command_entry.focus_set)

    def write_to_console(self, message, tag=None):
        self.console_output.config(state="normal")
        
        start_index = self.console_output.index(tk.END)
        
        self.console_output.insert(tk.END, message + "\n")
        
        if tag:
            self.console_output.tag_add(tag, start_index, "end-1c")
            
        self.console_output.config(state="disabled")
        self.console_output.see(tk.END) # Auto-scroll

    def process_command(self, event=None):
        command = self.command_entry.get()
        if not command:
            return

        # Echo the command
        self.write_to_console(f"> {command}")
        self.command_entry.delete(0, tk.END)

        # Process in the VM
        response = self.vm.process_command(command)
        if response:
            self.write_to_console(response)
        
        # --- Level 11 logic (pre-exit) ---
        if self.vm.level == 11:
            self.write_to_console("\n[System Halted. Type exit to close.]")

        # --- Level 99 logic (post-exit) ---
        if self.vm.level == 99:
            self.command_entry.config(state="disabled")
            self.write_to_console("\n[System Halted. Close window to exit.]")

        # --- DUCK EASTER EGG ---
        if self.vm.level == 12:
            self.ducklimit += 1 # Increment duck counter
            
            # --- VISUAL CHANGES FOR DUCK ENDING ---
            self.configure(bg="#3a3a00") # Dim yellow background for main window
            self.input_frame.config(bg="#3a3a00")
            self.prompt_label.config(bg="#3a3a00")

            # --- THIS IS THE FIX ---
            self.console_output.config(
                bg="#1c1c00", # Darker yellow for console
                fg="#FF4136"  # <--- THIS LINE IS NEW
            )
            # --- END OF FIX ---

            self.command_entry.config(
                bg="#4d4d00", # Yellowish for entry
                fg="#FF4136", # Red text in entry
                insertbackground="#FF4136", # Red cursor
                highlightcolor="#FF4136",
                highlightbackground="#3a3a00"
            )

            self.write_to_console("What have you done?!!", "error") # Red text
            self.write_to_console("You awoke the ducks from the depths of the world!\n", "duck_red")
            self.write_to_console("A flock of ducks have appeared!\n", "duck_red")
            
            for i in range(200):
                time.sleep(0.01)
                self.write_to_console(f"Duck #{i+1} has appeared!", "duck_red")
                self.update_idletasks() 

            self.write_to_console("You were flushed out of the system by the ducks!\n", "duck_red")
            self.write_to_console("You could not shut down the machine!\n", "duck_red")
            self.write_to_console("You have lost!\n", "duck_red")
            self.command_entry.config(state="disabled") # Disable input after ending

        # --- COW EASTER EGG ---
        elif self.vm.level == 13: # Use elif
            self.write_to_console("Moo")
            self.cowlimit += 1 
            if self.cowlimit >= 5:
                self.command_entry.config(state="disabled")
                self.write_to_console('''
 ____________________________________________________
_/ The cow was overworked! The server kicked you out!\_
 \---------------------------------------------------/
         \   ^__^
          \  (XX)\_______
             (__)\       )\__
                 ||----w |
                 ||     ||
                ''')
            else:
                self.write_to_console('''
 __________________________________________
_/ You summoned a cow with your random code \_
 \------------------------------------------/
         \   ^__^
          \  (oo)\_______
             (__)\       )\__
                 ||----w |
                 ||     ||
                ''')


if __name__ == "__main__":
    app = GameApp()
    app.mainloop()