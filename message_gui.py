import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from cryptography.fernet import Fernet

# Email configuration - Update these with your email settings
EMAIL_CONFIG = {
    'sender': 'alexbrave002@gmail.com',  # Change to your email
    'password': 'iteobllpietzhdmz',   # Change to your app password
}

# Encryption key - same key used in proxy.py for consistency
ENCRYPTION_KEY = b'XCF6soFWJvof7EdptuuFHrEZKiziUxzblPDjWoefPpE='

def get_cipher():
    """Get Fernet cipher for encryption/decryption"""
    return Fernet(ENCRYPTION_KEY)

def encrypt_data(data):
    """Encrypt data using Fernet"""
    if not data:
        return ""
    cipher = get_cipher()
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(encrypted_data):
    """Decrypt data using Fernet"""
    if not encrypted_data:
        return ""
    try:
        cipher = get_cipher()
        return cipher.decrypt(encrypted_data.encode()).decode()
    except:
        return encrypted_data

class MessageGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Client Message Sender & User Approval")
        self.root.geometry("700x600")
        self.root.resizable(False, False)
        
        # Load sender credentials from EMAIL_CONFIG
        self.sender_email = EMAIL_CONFIG['sender']
        self.sender_password = EMAIL_CONFIG['password']
        
        # Configure style
        self.root.configure(bg='#f0f0f0')
        
        # Title
        title_label = tk.Label(
            self.root,
            text="Helios Admin Panel",
            font=("Arial", 18, "bold"),
            bg='#f0f0f0',
            fg='#333333'
        )
        title_label.pack(pady=15)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Tab 1: Send Messages
        self.messages_frame = ttk.Frame(notebook)
        notebook.add(self.messages_frame, text="Send Messages")
        self.setup_messages_tab()
        
        # Tab 2: Approve Users
        self.approval_frame = ttk.Frame(notebook)
        notebook.add(self.approval_frame, text="Approve Users")
        self.setup_approval_tab()
    
    def setup_messages_tab(self):
        """Setup the send messages tab"""
        main_frame = ttk.Frame(self.messages_frame)
        main_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Status label showing if credentials are configured
        status_text = "✓ Credentials configured" if self.sender_email else "✗ No credentials configured"
        status_color = "#4CAF50" if self.sender_email else "#FF5722"
        self.status_label = tk.Label(
            main_frame,
            text=status_text,
            font=("Arial", 10),
            fg=status_color,
            bg='#f0f0f0'
        )
        self.status_label.grid(row=0, column=0, columnspan=2, sticky="w", pady=5)
        
        # Client ID / Email field
        ttk.Label(main_frame, text="Client Email:").grid(row=1, column=0, sticky="w", pady=5)
        self.client_entry = ttk.Entry(main_frame, width=40)
        self.client_entry.grid(row=1, column=1, pady=5, padx=10)
        
        # Client Name field
        ttk.Label(main_frame, text="Client Name:").grid(row=2, column=0, sticky="w", pady=5)
        self.name_entry = ttk.Entry(main_frame, width=40)
        self.name_entry.grid(row=2, column=1, pady=5, padx=10)
        
        # Subject field
        ttk.Label(main_frame, text="Subject:").grid(row=3, column=0, sticky="w", pady=5)
        self.subject_entry = ttk.Entry(main_frame, width=40)
        self.subject_entry.grid(row=3, column=1, pady=5, padx=10)
        
        # Message field
        ttk.Label(main_frame, text="Message:").grid(row=4, column=0, sticky="nw", pady=5)
        self.message_text = tk.Text(main_frame, height=6, width=40, wrap=tk.WORD)
        self.message_text.grid(row=4, column=1, pady=5, padx=10)
        
        # Insert default message
        default_message = """Your account has been activated! You can now log in to access the Helios system.

Proxy Access Hours:
• Start Time: 8:30 AM
• End Time: 3:30 PM

If you experience any issues or have questions, please contact us at:
helios.gateway@gmail.com

Best regards,
Helios Team"""
        self.message_text.insert("1.0", default_message)
        
        # Button frame
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.grid(row=5, column=0, columnspan=3, pady=20)
        
        # Send button
        send_button = tk.Button(
            button_frame,
            text="Send Message",
            command=self.send_message,
            bg='#4CAF50',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=15,
            pady=8
        )
        send_button.pack(side="left", padx=5)
        
        # Clear button
        clear_button = tk.Button(
            button_frame,
            text="Clear",
            command=self.clear_fields,
            bg='#FF9800',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=15,
            pady=8
        )
        clear_button.pack(side="left", padx=5)
        
        # View history button
        history_button = tk.Button(
            button_frame,
            text="View History",
            command=self.view_history,
            bg='#2196F3',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=15,
            pady=8
        )
        history_button.pack(side="left", padx=5)
        
        # Configure Credentials button
        config_button = tk.Button(
            button_frame,
            text="Configure Email",
            command=self.configure_credentials,
            bg='#9C27B0',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=15,
            pady=8
        )
        config_button.pack(side="left", padx=5)
    
    def setup_approval_tab(self):
        """Setup the user approval tab"""
        main_frame = ttk.Frame(self.approval_frame)
        main_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Title
        title = tk.Label(
            main_frame,
            text="Pending Applications",
            font=("Arial", 14, "bold"),
            bg='#f0f0f0'
        )
        title.pack(pady=10)
        
        # List frame with scrollbar
        list_frame = tk.Frame(main_frame)
        list_frame.pack(fill="both", expand=True, pady=10)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.approval_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=("Arial", 10),
            height=12
        )
        self.approval_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.approval_listbox.yview)
        
        # Refresh button
        refresh_btn = tk.Button(
            main_frame,
            text="Refresh List",
            command=self.load_pending_applications,
            bg='#2196F3',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=20,
            pady=8
        )
        refresh_btn.pack(pady=5)
        
        # Approve button
        approve_btn = tk.Button(
            main_frame,
            text="Approve Selected",
            command=self.approve_selected_user,
            bg='#4CAF50',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=20,
            pady=8
        )
        approve_btn.pack(pady=5)
        
        # Load initial list
        self.load_pending_applications()
    
    def load_pending_applications(self):
        """Load pending applications from CSV"""
        self.approval_listbox.delete(0, tk.END)
        
        try:
            with open('signups.csv', 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row and row.get('Status', '').lower() == 'pending':
                        display_text = f"{row.get('Full Name', '')} {row.get('Last Name', '')} - {row.get('Email', '')}"
                        self.approval_listbox.insert(tk.END, display_text)
            
            if self.approval_listbox.size() == 0:
                self.approval_listbox.insert(tk.END, "No pending applications")
        
        except FileNotFoundError:
            self.approval_listbox.insert(tk.END, "signups.csv file not found")
    
    def approve_selected_user(self):
        """Approve the selected user"""
        selection = self.approval_listbox.curselection()
        
        if not selection:
            messagebox.showwarning("Warning", "Please select a user to approve")
            return
        
        selected_item = self.approval_listbox.get(selection[0])
        
        if "No pending applications" in selected_item or "not found" in selected_item:
            messagebox.showwarning("Warning", "No valid application selected")
            return
        
        # Extract email from the display text (last item after " - ")
        try:
            email = selected_item.split(" - ")[-1].strip()
        except:
            messagebox.showerror("Error", "Could not parse email from selection")
            return
        
        # Confirm approval
        if not messagebox.askyesno("Confirm", f"Approve application for {email}?"):
            return
        
        # Update CSV file
        try:
            rows = []
            found = False
            fieldnames = None
            
            with open('signups.csv', 'r') as f:
                reader = csv.DictReader(f)
                fieldnames = reader.fieldnames
                for row in reader:
                    if row.get('Email', '').lower() == email.lower():
                        row['Status'] = 'approved'
                        found = True
                        user_name = row.get('Full Name', '')
                        user_email = row.get('Email', '')
                    rows.append(row)
            
            if not found:
                messagebox.showerror("Error", "User not found in database")
                return
            
            # Write updated CSV
            with open('signups.csv', 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            # Send approval email
            try:
                subject = "Helios - Application Approved!"
                message = f"""Your Helios application has been approved!

You can now log in to the system using your credentials.

Welcome to the Helios community!

Best regards,
Helios Team"""
                
                msg = MIMEMultipart('alternative')
                msg['From'] = self.sender_email
                msg['To'] = email
                msg['Subject'] = subject
                
                html_message = f"""
                <html>
                    <body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;">
                        <div style="background-color: white; padding: 30px; border-radius: 10px; max-width: 500px; margin: 0 auto;">
                            <h2 style="color: #4CAF50;">✓ Application Approved!</h2>
                            <p style="color: #666;">Congratulations {user_name}!</p>
                            <p style="color: #666;">Your Helios application has been approved.</p>
                            <p style="color: #666;">You can now log in to the system using your credentials.</p>
                            <p style="color: #999; font-size: 13px;">Welcome to the Helios community!</p>
                            <p style="color: #999; font-size: 13px;">Best regards,<br>Helios Team</p>
                        </div>
                    </body>
                </html>
                """
                
                msg.attach(MIMEText(message, 'plain'))
                msg.attach(MIMEText(html_message, 'html'))
                
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
                server.quit()
            except Exception as e:
                print(f"Email error: {str(e)}")
            
            # Log to message history
            with open('message_log.csv', 'a', newline='') as f:
                writer = csv.writer(f)
                f.seek(0, 2)
                if f.tell() == 0:
                    writer.writerow(['Timestamp', 'Sender Email', 'Client Email', 'Client Name', 'Subject', 'Message', 'Status'])
                
                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    self.sender_email,
                    email,
                    user_name,
                    "Application Approved",
                    "User application has been approved",
                    'Sent'
                ])
            
            # Add to proxy_users.csv with encrypted credentials
            try:
                # Get username from the CSV record
                username = rows[0].get('Username', '') if rows else ''
                
                if not username:
                    messagebox.showerror("Error", "Username not found in application data")
                    return
                
                # Encrypt the password
                encrypted_password = encrypt_data(rows[0].get('Password', '')) if rows else encrypt_data('')
                
                # Check if user already exists
                user_exists = False
                proxy_rows = []
                
                try:
                    with open('proxy_users.csv', 'r') as f:
                        reader = csv.DictReader(f)
                        for row in reader:
                            if row.get('username', '') == username:
                                user_exists = True
                            proxy_rows.append(row)
                except FileNotFoundError:
                    pass
                
                if not user_exists:
                    # Add new user to proxy_users.csv (username and password only)
                    new_user = {
                        'username': username,
                        'password_encrypted': encrypted_password
                    }
                    proxy_rows.append(new_user)
                    
                    with open('proxy_users.csv', 'w', newline='') as f:
                        fieldnames = ['username', 'password_encrypted']
                        writer = csv.DictWriter(f, fieldnames=fieldnames)
                        writer.writeheader()
                        writer.writerows(proxy_rows)
                
            except Exception as e:
                print(f"Proxy users error: {str(e)}")
            
            messagebox.showinfo("Success", f"User {user_name} has been approved!\nApproval email sent to {email}\nProxy Username: {username}\nAdded to proxy logins with encrypted credentials")
            self.load_pending_applications()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to approve user: {str(e)}")
    
    def load_credentials(self):
        """Load sender email and password from EMAIL_CONFIG."""
        return EMAIL_CONFIG.get('sender', ''), EMAIL_CONFIG.get('password', '')
    
    def save_credentials(self, email, password):
        """Update EMAIL_CONFIG dictionary with new credentials."""
        EMAIL_CONFIG['sender'] = email
        EMAIL_CONFIG['password'] = password
    
    def configure_credentials(self):
        """Open a dialog to configure sender email and password."""
        config_window = tk.Toplevel(self.root)
        config_window.title("Configure Email Credentials")
        config_window.geometry("400x250")
        config_window.resizable(False, False)
        
        # Title
        title = tk.Label(
            config_window,
            text="Email Configuration",
            font=("Arial", 14, "bold"),
            bg='#f0f0f0'
        )
        title.pack(pady=15)
        
        # Create frame
        frame = ttk.Frame(config_window)
        frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Email field
        ttk.Label(frame, text="Sender Email:").grid(row=0, column=0, sticky="w", pady=10)
        email_entry = ttk.Entry(frame, width=35)
        email_entry.insert(0, self.sender_email)
        email_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Password field
        ttk.Label(frame, text="Email Password:").grid(row=1, column=0, sticky="w", pady=10)
        password_entry = ttk.Entry(frame, width=35, show="*")
        password_entry.insert(0, self.sender_password)
        password_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Info label
        info = tk.Label(
            frame,
            text="For Gmail: Use an App Password\n(https://myaccount.google.com/apppasswords)",
            font=("Arial", 9),
            fg="#666666",
            bg='#f0f0f0',
            justify="left"
        )
        info.grid(row=2, column=0, columnspan=2, pady=10)
        
        # Button frame
        btn_frame = tk.Frame(config_window, bg='#f0f0f0')
        btn_frame.pack(pady=15)
        
        def save_and_close():
            email = email_entry.get().strip()
            password = password_entry.get().strip()
            
            if not email:
                messagebox.showerror("Error", "Please enter an email address")
                return
            if not password:
                messagebox.showerror("Error", "Please enter a password")
                return
            
            self.sender_email = email
            self.sender_password = password
            self.save_credentials(email, password)
            
            # Update status label
            status_text = "✓ Credentials configured"
            self.status_label.config(text=status_text, fg="#4CAF50")
            
            messagebox.showinfo("Success", "Email credentials updated successfully!\n\nNote: Changes are stored in the EMAIL_CONFIG dictionary in the Python file.")
            config_window.destroy()
        
        save_btn = tk.Button(
            btn_frame,
            text="Save",
            command=save_and_close,
            bg='#4CAF50',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=30,
            pady=8
        )
        save_btn.pack(side="left", padx=10)
        
        cancel_btn = tk.Button(
            btn_frame,
            text="Cancel",
            command=config_window.destroy,
            bg='#F44336',
            fg='white',
            font=("Arial", 11, "bold"),
            padx=30,
            pady=8
        )
        cancel_btn.pack(side="left", padx=10)
    
    def send_message(self):
        # Check if credentials are configured
        if not self.sender_email or not self.sender_password:
            messagebox.showerror("Error", "Email credentials not configured.\nClick 'Configure Email' to set up your sender email and password.")
            return
        
        client_email = self.client_entry.get().strip()
        client_name = self.name_entry.get().strip()
        subject = self.subject_entry.get().strip()
        message = self.message_text.get("1.0", tk.END).strip()
        
        # Validation - only for client details
        if not client_email:
            messagebox.showerror("Error", "Please enter Client Email")
            return
        if not client_name:
            messagebox.showerror("Error", "Please enter Client Name")
            return
        if not subject:
            messagebox.showerror("Error", "Please enter Subject")
            return
        if not message:
            messagebox.showerror("Error", "Please enter Message")
            return
        
        # Send email
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.sender_email
            msg['To'] = client_email
            msg['Subject'] = subject
            
            # Create HTML version of the email (professional template)
            html_message = self.create_html_email(subject, message, client_name)
            
            # Attach both plain text and HTML versions
            msg.attach(MIMEText(message, 'plain'))
            msg.attach(MIMEText(html_message, 'html'))
            
            # Send email via SMTP
            server = smtplib.SMTP('smtp.gmail.com', 587)  # Using Gmail SMTP
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            # Log message to CSV
            with open('message_log.csv', 'a', newline='') as f:
                writer = csv.writer(f)
                # Write header if file is new
                f.seek(0, 2)
                if f.tell() == 0:
                    writer.writerow(['Timestamp', 'Sender Email', 'Client Email', 'Client Name', 'Subject', 'Message', 'Status'])
                
                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    self.sender_email,
                    client_email,
                    client_name,
                    subject,
                    message,
                    'Sent'
                ])
            
            messagebox.showinfo("Success", f"Email sent to {client_name} ({client_email})!\nMessage has been logged.")
            self.clear_fields()
            
        except smtplib.SMTPAuthenticationError:
            messagebox.showerror("Error", "Email authentication failed. Check your configured email and password.")
        except smtplib.SMTPException as e:
            messagebox.showerror("Error", f"SMTP error occurred: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to send email: {str(e)}")
    
    def create_html_email(self, subject, message, client_name):
        """Create a professional HTML email template."""
        html = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        background-color: #f5f5f5;
                        margin: 0;
                        padding: 0;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 20px auto;
                        background-color: #ffffff;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                        overflow: hidden;
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 28px;
                        font-weight: bold;
                    }}
                    .content {{
                        padding: 40px 30px;
                    }}
                    .greeting {{
                        font-size: 16px;
                        color: #333;
                        margin-bottom: 20px;
                    }}
                    .message-box {{
                        background-color: #f9f9f9;
                        border-left: 4px solid #667eea;
                        padding: 20px;
                        margin: 20px 0;
                        border-radius: 4px;
                        line-height: 1.6;
                        color: #555;
                    }}
                    .highlight {{
                        background-color: #fff3cd;
                        padding: 2px 6px;
                        border-radius: 3px;
                        font-weight: bold;
                        color: #856404;
                    }}
                    .footer {{
                        background-color: #f5f5f5;
                        padding: 20px 30px;
                        text-align: center;
                        font-size: 12px;
                        color: #999;
                        border-top: 1px solid #eee;
                    }}
                    .button {{
                        display: inline-block;
                        background-color: #667eea;
                        color: white;
                        padding: 12px 30px;
                        text-decoration: none;
                        border-radius: 4px;
                        margin-top: 20px;
                        font-weight: bold;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>{subject}</h1>
                    </div>
                    <div class="content">
                        <div class="greeting">
                            <p>Hello {client_name},</p>
                        </div>
                        <div class="message-box">
                            {message.replace(chr(10), '<br>')}
                        </div>
                    </div>
                    <div class="footer">
                        <p>This is an automated message from Helios. Please do not reply to this email.</p>
                        <p>&copy; 2026 Helios. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return html
    
    def clear_fields(self):
        self.client_entry.delete(0, tk.END)
        self.name_entry.delete(0, tk.END)
        self.subject_entry.delete(0, tk.END)
        self.message_text.delete("1.0", tk.END)
        self.client_entry.focus()
    
    def view_history(self):
        try:
            with open('message_log.csv', 'r') as f:
                content = f.read()
                if not content.strip():
                    messagebox.showinfo("Message History", "No messages sent yet.")
                    return
            
            # Create new window for history
            history_window = tk.Toplevel(self.root)
            history_window.title("Message History")
            history_window.geometry("700x400")
            
            # Text widget with scrollbar
            text_frame = tk.Frame(history_window)
            text_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            text_widget = tk.Text(text_frame, wrap=tk.WORD)
            scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
            text_widget.config(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            text_widget.insert("1.0", content)
            text_widget.config(state="disabled")
            
        except FileNotFoundError:
            messagebox.showinfo("Message History", "No message history found.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MessageGUI(root)
    root.mainloop()
