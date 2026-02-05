#!/usr/bin/env python3
"""
Proxy Monitor GUI - Remote monitoring and management client for the HTTPS proxy
Connect to the proxy server anywhere over the internet to send monitor commands
"""

import socket
import os
import sys
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import threading

# Configuration
ENV_FILE = os.path.join(os.path.dirname(__file__), ".env")

# Default settings for .env
DEFAULT_SETTINGS = {
    "MONITOR_HOST": "202.7.242.246",
    "MONITOR_PORT": "4001",
}

def load_settings():
    """Load settings from .env file."""
    settings = {}
    
    if os.path.exists(ENV_FILE):
        try:
            with open(ENV_FILE, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if '=' in line:
                            key, value = line.split('=', 1)
                            settings[key.strip()] = value.strip()
        except Exception as e:
            print(f"[!] Error loading .env: {e}")
            settings = DEFAULT_SETTINGS.copy()
    else:
        settings = DEFAULT_SETTINGS.copy()
    
    return settings





def send_command(host, port, command):
    """Send a command to the proxy monitor server and return the response."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)  # 10 second timeout
        sock.connect((host, port))
        
        # Send command
        sock.sendall(command.encode() + b'\n')
        
        # Receive response
        response = b""
        while True:
            try:
                chunk = sock.recv(4096)
                if not chunk:
                    break
                response += chunk
            except socket.timeout:
                break
        
        sock.close()
        return response.decode('utf-8', errors='ignore')
    
    except socket.timeout:
        return f"[!] Connection timeout. Unable to reach {host}:{port}"
    except ConnectionRefusedError:
        return f"[!] Connection refused. Make sure proxy server is running at {host}:{port}"
    except Exception as e:
        return f"[!] Connection error: {e}"


class ProxyMonitorGUI:
    """GUI application for the Proxy Monitor."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Proxy Monitor - GUI")
        self.root.geometry("900x700")
        self.settings = load_settings()
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Connection info frame
        conn_frame = ttk.LabelFrame(main_frame, text="Connection Settings", padding="10")
        conn_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        conn_frame.columnconfigure(1, weight=1)
        
        ttk.Label(conn_frame, text="Host:").grid(row=0, column=0, sticky=tk.W)
        self.host_var = tk.StringVar(value=self.settings.get("MONITOR_HOST", "127.0.0.1"))
        self.host_entry = ttk.Entry(conn_frame, textvariable=self.host_var)
        self.host_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
        
        ttk.Label(conn_frame, text="Port:").grid(row=0, column=2, sticky=tk.W)
        self.port_var = tk.StringVar(value=self.settings.get("MONITOR_PORT", "8081"))
        self.port_entry = ttk.Entry(conn_frame, textvariable=self.port_var, width=10)
        self.port_entry.grid(row=0, column=3, sticky=tk.W, padx=(5, 0))
        
        # Command frame
        cmd_frame = ttk.LabelFrame(main_frame, text="Quick Commands", padding="10")
        cmd_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        cmd_frame.columnconfigure(4, weight=1)
        
        ttk.Button(cmd_frame, text="Status", command=lambda: self.send_cmd("STATUS")).grid(row=0, column=0, padx=2)
        ttk.Button(cmd_frame, text="Clients", command=lambda: self.send_cmd("CLIENTS")).grid(row=0, column=1, padx=2)
        ttk.Button(cmd_frame, text="List Users", command=lambda: self.send_cmd("LISTUSERS")).grid(row=0, column=2, padx=2)
        ttk.Button(cmd_frame, text="Cache", command=lambda: self.send_cmd("CACHE")).grid(row=0, column=3, padx=2)
        ttk.Button(cmd_frame, text="Server Logs", command=self.view_server_logs).grid(row=0, column=4, padx=2)
        ttk.Button(cmd_frame, text="Login Log", command=lambda: self.send_cmd("LOGINLOG")).grid(row=1, column=0, padx=2, pady=(5, 0))
        ttk.Button(cmd_frame, text="Restart", command=self.restart_server).grid(row=1, column=1, padx=2, pady=(5, 0))
        ttk.Button(cmd_frame, text="Add User", command=self.add_user_dialog).grid(row=1, column=2, padx=2, pady=(5, 0))
        ttk.Button(cmd_frame, text="Delete User", command=self.delete_user_dialog).grid(row=1, column=3, padx=2, pady=(5, 0))
        
        # Output frame
        output_frame = ttk.LabelFrame(main_frame, text="Command Output", padding="10")
        output_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)
        
        self.output_text = scrolledtext.ScrolledText(output_frame, height=20, width=100, wrap=tk.WORD)
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Custom command frame
        custom_frame = ttk.LabelFrame(main_frame, text="Custom Command", padding="10")
        custom_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        custom_frame.columnconfigure(0, weight=1)
        
        ttk.Label(custom_frame, text="Enter command:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.cmd_entry = ttk.Entry(custom_frame)
        self.cmd_entry.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        self.cmd_entry.bind('<Return>', lambda e: self.send_custom_cmd())
        
        ttk.Button(custom_frame, text="Send Command", command=self.send_custom_cmd).grid(row=1, column=1, sticky=tk.W)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.log_output("[*] Proxy Monitor GUI Started")
        self.log_output(f"[*] Default connection: {self.settings.get('MONITOR_HOST')}:{self.settings.get('MONITOR_PORT')}")
    
    def log_output(self, message):
        """Log a message to the output text area."""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()
    
    def get_connection_info(self):
        """Get current host and port from inputs."""
        try:
            host = self.host_var.get() or "127.0.0.1"
            port = int(self.port_var.get() or "8081")
            return host, port
        except ValueError:
            messagebox.showerror("Error", "Invalid port number")
            return None, None
    
    def send_cmd(self, command):
        """Send a command in a separate thread."""
        threading.Thread(target=self._send_cmd_thread, args=(command,), daemon=True).start()
    
    def _send_cmd_thread(self, command):
        """Send command in a separate thread to avoid blocking UI."""
        host, port = self.get_connection_info()
        if host is None:
            return
        
        self.status_var.set("Sending command...")
        self.log_output(f"\n>>> {command}")
        
        response = send_command(host, port, command)
        self.log_output(response)
        self.status_var.set("Ready")
    
    def send_custom_cmd(self):
        """Send custom command from entry field."""
        cmd = self.cmd_entry.get().strip()
        if cmd:
            self.cmd_entry.delete(0, tk.END)
            self.send_cmd(cmd)
    
    def add_user_dialog(self):
        """Show dialog to add a new user."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add User")
        dialog.geometry("300x150")
        dialog.resizable(False, False)
        
        ttk.Label(dialog, text="Username:").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        username_var = tk.StringVar()
        username_entry = ttk.Entry(dialog, textvariable=username_var)
        username_entry.grid(row=0, column=1, padx=10, pady=10, sticky=(tk.W, tk.E))
        
        ttk.Label(dialog, text="Password:").grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        password_var = tk.StringVar()
        password_entry = ttk.Entry(dialog, textvariable=password_var, show="*")
        password_entry.grid(row=1, column=1, padx=10, pady=10, sticky=(tk.W, tk.E))
        
        def add_user():
            username = username_var.get().strip()
            password = password_var.get().strip()
            if username and password:
                self.send_cmd(f"ADDUSER {username} {password}")
                dialog.destroy()
            else:
                messagebox.showwarning("Warning", "Username and password cannot be empty")
        
        ttk.Button(dialog, text="Add User", command=add_user).grid(row=2, column=0, columnspan=2, pady=10)
        
        dialog.columnconfigure(1, weight=1)
        username_entry.focus()
    
    def delete_user_dialog(self):
        """Show dialog to delete a user."""
        username = simpledialog.askstring("Delete User", "Enter username to delete:")
        if username:
            self.send_cmd(f"DELUSER {username}")
    
    def restart_server(self):
        """Confirm and restart the server."""
        if messagebox.askyesno("Confirm", "Are you sure you want to restart the proxy server?"):
            self.send_cmd("RESTART")
    
    def view_server_logs(self):
        """Open a window to view server logs with auto-refresh capability."""
        log_window = tk.Toplevel(self.root)
        log_window.title("Server Logs")
        log_window.geometry("900x600")
        
        # Control frame
        control_frame = ttk.Frame(log_window, padding="10")
        control_frame.pack(fill=tk.X)
        
        auto_refresh_var = tk.BooleanVar(value=False)
        refresh_interval_var = tk.StringVar(value="5")
        
        ttk.Checkbutton(control_frame, text="Auto-refresh every", variable=auto_refresh_var, 
                       command=lambda: toggle_auto_refresh()).pack(side=tk.LEFT)
        ttk.Entry(control_frame, textvariable=refresh_interval_var, width=5).pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(control_frame, text="seconds").pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Button(control_frame, text="Refresh Now", command=lambda: fetch_logs()).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Clear", command=lambda: log_text.delete(1.0, tk.END)).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Close", command=log_window.destroy).pack(side=tk.RIGHT, padx=2)
        
        # Logs display
        log_frame = ttk.Frame(log_window, padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        log_text = scrolledtext.ScrolledText(log_frame, height=30, width=100, wrap=tk.WORD, 
                                             font=("Courier", 9))
        log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        log_text.config(state=tk.DISABLED)
        
        # Status label
        status_label = ttk.Label(log_window, text="Loading logs...", relief=tk.SUNKEN)
        status_label.pack(fill=tk.X, side=tk.BOTTOM)
        
        auto_refresh_id = None
        
        def fetch_logs():
            """Fetch logs from server."""
            nonlocal auto_refresh_id
            host, port = self.get_connection_info()
            if host is None:
                return
            
            status_label.config(text="Fetching logs...")
            log_window.update()
            
            response = send_command(host, port, "LOGS")
            
            log_text.config(state=tk.NORMAL)
            log_text.delete(1.0, tk.END)
            log_text.insert(tk.END, response)
            log_text.config(state=tk.DISABLED)
            log_text.see(tk.END)
            
            status_label.config(text="Logs updated at " + 
                              __import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            
            # Schedule next refresh if auto-refresh is enabled
            if auto_refresh_var.get():
                try:
                    interval = int(refresh_interval_var.get())
                    auto_refresh_id = log_window.after(interval * 1000, fetch_logs)
                except ValueError:
                    status_label.config(text="Invalid refresh interval")
        
        def toggle_auto_refresh():
            """Toggle auto-refresh."""
            nonlocal auto_refresh_id
            if auto_refresh_var.get():
                fetch_logs()
            else:
                if auto_refresh_id:
                    log_window.after_cancel(auto_refresh_id)
                    auto_refresh_id = None
        
        # Initial fetch
        fetch_logs()
        
        # Cancel pending refresh on close
        def on_closing():
            nonlocal auto_refresh_id
            if auto_refresh_id:
                log_window.after_cancel(auto_refresh_id)
            log_window.destroy()
        
        log_window.protocol("WM_DELETE_WINDOW", on_closing)


def main():
    """Main entry point."""
    root = tk.Tk()
    app = ProxyMonitorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()


