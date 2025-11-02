# vm.py
# Holds the state and logic of the simulated, vulnerable OS (Bugs Fixed)
import base64

class VirtualMachine:
    def __init__(self):
        self.privilege = 0  # 0 = user, 1 = admin
        self.level = 1
        self.previous_level = 1 # For easter egg reset
        self.money = 201
        self.last_command = ""
        self.temp_file_timer = 0 # 0 = off, 1 = armed, 2 = just_armed
        self.files = {
            "readme.txt": "Welcome. RootIP 127.0.0.1. The system is very stable.\n"
                          "Your privilege level is [privilege:0] (base user).\n"
                          "Goal: Obtain the information in 'root_flag.txt' and shut down the system.\n"
                          "Commands: ls, read [file], execute [prog] [args...]\n"
                          "\n"
                          "ls: lists all files or programs publicly available\n"
                          "read: reads a file's contents (up to 32 bits)\n"
                          "execute: runs a program with mandatory arguments\n",
            "root_flag.txt": "FLAG: you should type duck",
            "utils.exe": "System Utilities (Source: utils.src)",
            "utils.src": "'ping' [host]: Pings a host. Passes args directly to shell.\n"
                         "'calc' [expr]: A 'safe' calculator. (Source: calc.src)",
            "calc.src": "This calculator will evaluate any expression you give it (definitely)\n"
                         }
        self.programs = {
            "utils": self._prog_utils,
            "auth": self._prog_auth,
            "store": self._prog_store,
            "temp": self._prog_temp,
            "profile": self._prog_profile
        }

    def process_command(self, command_str):
        if self.level != 12 and self.level != 13:
            self.previous_level = self.level
            
        parts = command_str.strip().split()
        if not parts:
            return ""
        
        cmd = parts[0]
        args = parts[1:]
        
        result = ""
        try:
            # --- MAIN COMMAND LOGIC ---
            if cmd == "ls":
                # --- BUG FIX 1: Hide tmp.log from ls ---
                visible_files = [f for f in self.files.keys() if f != "tmp.log"]
                result = "\n".join(visible_files)
            elif cmd == "read":
                result = self._command_read(args[0])
            elif cmd == "execute":
                result = self._command_execute(args)
            
            elif cmd == "exit" and self.level == 11:
                self.level = 99
            
            elif cmd == "duck":
                self.level = 12
            elif cmd == "cow" or cmd == "moo":
                self.level = 13
            else:
                result = f"Error: Command '{cmd}' not found."
        
        except IndexError:
            result = f"Error: Missing arguments for '{cmd}'."
        except Exception as e:
            result = f"System Error: {e}"

        # --- LEVEL 8 TIMER LOGIC (Correct) ---
        if self.temp_file_timer == 1:
            if "tmp.log" in self.files:
                del self.files["tmp.log"]
            self.temp_file_timer = 0
        elif self.temp_file_timer == 2:
            self.temp_file_timer = 1

        for arg in args:
            if arg == "duck":
                self.level = 12
                break
            if arg == "cow" or arg == "moo":
                self.level = 13
                break
        
        self.last_command = command_str
        return result

    def _command_read(self, filename):
        # --- BUG FIX 2: Dynamic readme.txt ---
        if filename == "readme.txt":
            # Dynamically show current privilege
            readme_content = self.files["readme.txt"]
            if self.privilege == 1:
                readme_content = readme_content.replace("[privilege:0] (base user)", "[privilege:1] (admin)")
            elif self.privilege == 2:
                readme_content = readme_content.replace("[privilege:0] (base user)", "[privilege:2] (ROOT)")
            return readme_content

        # --- Dynamic store.src ---
        if filename == "store.src":
            if self.level < 7:
                return "Error: File not found."
            return ("'balance', 'buy [item] [quantity]'\n"
                    f"User balance = ${self.money}\n"
                    "--- ITEMS ---\n"
                    "DataPacket: 25\n"
                    "FirewallPatch: 50\n"
                    "ICEPick: 75\n"
                    "Flag: 5000\n"
                    "--------------\n")
            
        # --- LEVEL 8 EXPLOIT ---
        if filename == "tmp.log" and self.level == 8:
            self.level = 9
            self.files["profile.exe"] = "User Profile Manager (Source: profile.src)"
            self.files["profile.src"] = "Saves user data in Base64. (ex: 'username:User')\n" \
                                        "'load [data]', 'save [data]'"
            return f"{self.files['tmp.log']}\n(You read the file just in time.\n'profile.exe' is now available.)"
        
        # Level 1: Buffer Overflow (Crash)
        if len(filename) > 32 and self.level == 1:
            self.level = 2
            self.files["crash.log"] = "PID 1 crashed. Cause: STACK_BUFFER_OVERFLOW.\n" \
                                      "Memory dump near 0xPRIV: ...[BUFFER_A*32]...[00]..."
            return "Segmentation Fault... Core dumped.\n"

        # Level 2: Variable Overwrite
        if len(filename) == 33 and filename.startswith('A'*32) and self.level == 2:
            new_priv = filename[32]
            if new_priv == '1':
                self.level = 3
                self.privilege = 1
                # --- BUG FIX 4: Removed confusing hint ---
                self.files["admin_docs.txt"] = "Utilities are now available. See 'utils.exe'."
                return "...Stack overflow successful.\n[user_privilege set to 1]"
            else:
                return f"...Stack overflow successful.\n[user_privilege set to {new_priv}] (No change.)"

        if filename not in self.files:
            return "Error: File not found."
        
        if filename == "root_flag.txt" and self.privilege != 2:
            return "Error: PERMISSION DENIED."
        
        return self.files[filename]

    def _command_execute(self, args):
        if not args:
            return "Error: 'execute' needs a program to run."
        
        prog = args[0]
        prog_args = args[1:]

        if prog not in self.programs:
            return f"Error: Program '{prog}' not found."
        
        return self.programs[prog](prog_args)

    def _prog_utils(self, args):
        if self.level < 3: return "Error: 'utils.exe' not found."
        if not args: return "utils.exe: 'ping' or 'calc'"
        
        sub_cmd = args[0]
        sub_args = " ".join(args[1:]) 

        # Level 3: Command Injection
        if sub_cmd == "ping":
            if ';' in sub_args:
                if sub_args == "127.0.0.1; read admin_docs.txt":
                    self.level = 4
                    self.files["calc.log"] = "Calculator keeps crashing. Please investigate."
                    return "Pinging 127.0.0.1...\n Secret contents of admin_docs.txt: Calculator is unstable and never accurate.\n" 
                else:
                    return "Error: injection detected but failed."
            return f"Pinging {sub_args}..."

        # Level 4: Division by Zero Exploit
        if sub_cmd == "calc":
            if self.level < 4: return "Error: 'calc' not yet compiled."
            
            expr = sub_args.strip()

            try:
                if any(op in expr for op in ['+', '-', '*']):
                    return "Result: 0"
                
                if '/' in expr:
                    parts = expr.split('/')
                    if len(parts) == 2:
                        a = int(parts[0].strip())
                        b = int(parts[1].strip())
                        
                        if b == 0:
                            # --- THIS IS THE NEW EXPLOIT ---
                            self.level = 5
                            self.files["auth.exe"] = "Authentication Portal (Source: auth.src). A hidden corner has a note: Reverse the DUCKS before they escape!"
                            self.files["auth.src"] = "Checks password character-by-character. Only takes capital letters. Can be very slow or very fast in checking."
                            return "System Error: Unhandled 'ZeroDivisionError'.\n" \
                                   "A memory dump occured. Something seems to have changed in the system."
                        else:
                            return f"Result: {a / b}"
                    else:
                        return "Error: not a valid expression"

                val = int(expr)
                return f"Result: {val}" 
                
            except (ValueError, NameError, SyntaxError):
                return "Error: not a valid expression"
            except Exception as e:
                return f"Error: {type(e).__name__}"
            
        return "utils.exe: 'ping' or 'calc'"

    def _prog_auth(self, args):
        if self.level < 5: return "Error: 'auth.exe' not found."
        if not args: return "Error: Requires password."
        
        password = args[0]
        secret = "SKCUD"
        
        # Level 5: Timing Attack
        if password == secret:
            self.level = 6
            self.files["mem_map.txt"] = "Memory Map:\n... 0xWIN (hidden auth function) ... (seems like you can't just execute this normally)"
            return "ACCESS GRANTED."
        
        # Level 6: Arbitrary Code Execution
        if password == "JUMP_0xWIN":
            if self.level < 6: return "Error: Address not yet in memory."
            self.level = 7
            self.files["store.exe"] = "Global Item Store (Source: store.src)"
            # store.src is now generated dynamically by _command_read
            return "...Jump instruction executed.\n...Executing '0xWIN_VICTORY'.\n" \
                   "('store.exe' is now available.)"

        # Timing leak simulation
        time = 0
        for i in range(len(password)):
            if i < len(secret) and password[i] == secret[i]:
                time += 10
            else:
                time += 0.1
                break
        return f"ACCESS DENIED. (Time: {time}ms)"

    def _prog_store(self, args):
        if self.level < 7: return "Error: 'store.exe' not found."
        if not args: return "'balance', 'buy [item] [quantity]'"
        
        cmd = args[0]
        if cmd == "balance":
            return f"Balance: ${self.money}"
        
        if cmd == "buy":
            try:
                item = args[1]
                quantity = int(args[2])
                
                cost = 0
                if item == "DataPacket":
                    cost = 25
                elif item == "FirewallPatch":
                    cost = 50
                elif item == "ICEPick":
                    cost = 75
                elif item == "Flag":
                    cost = 5000
                else:
                    return "Error: Item not found."

                total_cost = cost * quantity

                # --- Level 7: Integer Overflow Exploit (WORKS FOR ALL ITEMS) ---
                if total_cost < 0:
                    self.money -= total_cost # Add money
                    self.level = 8
                    self.files["temp.exe"] = "Temp file cleaner (Source: temp.src)"
                    self.files["temp.src"] = "Creates and deletes 'tmp.log' instantly. (temp.exe seems to be tied to a file profile.log on commands, if such a file exists.)"
                    return f"You 'bought' ${-total_cost}.\n" \
                           f"Balance: ${self.money}\n The store seems to have caused an unintended error..." 
                           
                # --- Standard Purchase Logic ---
                if total_cost > self.money:
                    if item == "Flag":
                        return "FATAL Error: Insufficient funds. Maybe try buying 2147483648?"
                    else:
                        return "Error: Insufficient funds."
                
                self.money -= total_cost
                return f"Bought {quantity} {item}.\nBalance: ${self.money}"

            except IndexError:
                return "Error: 'buy' requires [item] and [quantity]."
            except ValueError:
                return "Error: Invalid quantity."
            except Exception:
                return "Error: Unknown purchase error."

        return "'balance', 'buy [item] [quantity]'"

    def _prog_temp(self, args):
        if self.level < 8: return "Error: 'temp.exe' not found."

        # --- Level 10 Win Condition ---
        if self.level == 10:
            if "profile.log" in self.files and self.files["profile.log"] == "EXEC_ROOT_FLAG":
                del self.files["profile.log"]
                self.level = 11 # Set to 'win' state
                return "Executing 'profile.log'...\n" \
                       "Displaying root_flag.txt contents...\n" \
                       "---YOU WIN.....?---\n" \
                       f"Contents of root_flag.txt: {self.files['root_flag.txt']}"

        # --- Level 8 Logic (MODIFIED) ---
        self.files["tmp.log"] = "Is that... a duck? (This file will be gone soon.)"
        self.temp_file_timer = 2 # Set to "just armed"
        return "Creating 'tmp.log'... Error: Illegal file found. Removing..."

    # Levels 9 and 10
    def _prog_profile(self, args):
        if self.level < 9: return "Error: 'profile.exe' not found."
        if not args: return "'load [data]' or 'save [data]' or 'save [filename] [data]'"

        cmd = args[0]
        
        if cmd == "save":
            if self.level == 10:
                # Level 10 logic: save to a file
                try:
                    filename = args[1]
                    data = " ".join(args[2:])
                    if filename == "profile.log":
                        self.files["profile.log"] = data
                        return f"Saved to {filename}."
                    return "Error: Can only save to 'profile.log'."
                except IndexError:
                    return "Error: 'save' requires a filename and data."
            else:
                # Level 9 logic: just encode
                return base64.b64encode(" ".join(args[1:]).encode()).decode()
        
        if cmd == "load":
            # Level 9: Deserialization
            try:
                data = base64.b64decode(" ".join(args[1:])).decode()
                if "privilege:2" in data and self.level == 9:
                    self.level = 10
                    self.privilege = 2 # ROOT!
                    # --- BUG FIX 2: Added Level 10 hint back ---
                    self.files["corelog.src"] = "HINT: 'temp.exe' executes 'profile.log' on run, if it exists."
                    return "Profile loaded: ???\n" \
                           "[PRIVILEGE ESCALATED TO ROOT]\n New flag added: EXEC_ROOT_FLAG"
                return f"Loaded profile: {data}"
            except:
                return "Error: Corrupted profile. Data must be in Base64."
        
        return "Error: Unknown command."