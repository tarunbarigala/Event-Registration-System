"""
Login Screen Module
Modern login page with show password checkbox matching design
"""

import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path
from PIL import Image
import config
from utils import session, verify_password, show_error, show_success
from db_connector import get_db_connection

class LoginScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.show_password = False
        self.setup_ui()
    
    def setup_ui(self):
        """Setup login screen UI matching design"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color="white")
        main_frame.pack(fill="both", expand=True)
        
        # Load background image
        current_dir = Path(__file__).parent.parent
        possible_images = [
            current_dir / "assets" / "images" / "bg_image.png",
            current_dir / "assets" / "images" / "bg_image.jpg",
        ]
        
        bg_loaded = False
        for bg_image_path in possible_images:
            if bg_image_path.exists():
                try:
                    bg_image = Image.open(str(bg_image_path))
                    if bg_image.mode not in ('RGB', 'RGBA'):
                        bg_image = bg_image.convert('RGB')
                    
                    screen_width = self.parent.winfo_screenwidth()
                    screen_height = self.parent.winfo_screenheight()
                    
                    self.bg_photo = ctk.CTkImage(
                        light_image=bg_image,
                        dark_image=bg_image,
                        size=(screen_width if screen_width > 100 else 1920,
                              screen_height if screen_height > 100 else 1080)
                    )
                    
                    bg_label = ctk.CTkLabel(main_frame, image=self.bg_photo, text="")
                    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                    
                    bg_loaded = True
                    break
                except Exception as e:
                    print(f"Failed to load {bg_image_path.name}: {e}")
                    continue
        
        if not bg_loaded:
            main_frame.configure(fg_color=config.COLORS['primary'])
        
        # Login form container - RIGHT SIDE (matching your design)
        form_container = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=30,
            width=500,
            height=650
        )
        form_container.place(relx=0.7, rely=0.5, anchor="center")
        
        # Form content
        form_frame = ctk.CTkFrame(form_container, fg_color="white")
        form_frame.pack(fill="both", expand=True, padx=50, pady=40)
        
        # User icon circle
        icon_frame = ctk.CTkFrame(
            form_frame,
            fg_color=config.COLORS['primary'],
            width=90,
            height=90,
            corner_radius=45
        )
        icon_frame.pack(pady=(0, 25))
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text="👤",
            font=("Arial", 40),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        ctk.CTkLabel(
            form_frame,
            text="Login to Your Account",
            font=("Arial", 26, "bold"),
            text_color="#1F2937"
        ).pack(pady=(0, 8))
        
        ctk.CTkLabel(
            form_frame,
            text="Welcome back! Please enter your details",
            font=("Arial", 13),
            text_color="#6B7280"
        ).pack(pady=(0, 30))
        
        # Email field
        ctk.CTkLabel(
            form_frame,
            text="Email Address",
            font=("Arial", 12, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        email_frame = ctk.CTkFrame(form_frame, fg_color="white")
        email_frame.pack(fill="x", pady=(0, 20))
        
        self.email_entry = ctk.CTkEntry(
            email_frame,
            placeholder_text="Enter your email address",
            height=50,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 13),
            corner_radius=12
        )
        self.email_entry.pack(fill="x")
        
        # Add @ icon label
        at_icon = ctk.CTkLabel(
            email_frame,
            text="@",
            font=("Arial", 16),
            text_color="#9CA3AF"
        )
        at_icon.place(relx=0.95, rely=0.5, anchor="e")
        
        # Password field
        ctk.CTkLabel(
            form_frame,
            text="Password",
            font=("Arial", 12, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        password_frame = ctk.CTkFrame(form_frame, fg_color="white")
        password_frame.pack(fill="x", pady=(0, 15))
        
        self.password_entry = ctk.CTkEntry(
            password_frame,
            placeholder_text="Enter your password",
            show="•",
            height=50,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 13),
            corner_radius=12
        )
        self.password_entry.pack(fill="x")
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # Show password button (eye icon)
        self.show_pass_btn = ctk.CTkButton(
            password_frame,
            text="👁",
            width=35,
            height=35,
            fg_color=config.COLORS['light'],
            hover_color="#F3F4F6",
            text_color="#9CA3AF",
            font=("Arial", 16),
            corner_radius=8,
            command=self.toggle_password
        )
        self.show_pass_btn.place(relx=0.95, rely=0.5, anchor="e")
        
        # Remember me and Forgot password row
        options_frame = ctk.CTkFrame(form_frame, fg_color=config.COLORS['light'])
        options_frame.pack(fill="x", pady=(0, 25))
        
        # Remember me checkbox
        self.remember_var = ctk.BooleanVar(value=False)
        remember_check = ctk.CTkCheckBox(
            options_frame,
            text="Remember me",
            variable=self.remember_var,
            font=("Arial", 12),
            text_color="#6B7280",
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            border_color="#D1D5DB",
            corner_radius=4
        )
        remember_check.pack(side="left")
        
        # Forgot password link
        forgot_btn = ctk.CTkButton(
            options_frame,
            text="Forgot password?",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['primary'],
            fg_color=config.COLORS['light'],
            hover_color=config.COLORS['gray_light'],
            command=self.app.show_forgot_password_screen
        )
        forgot_btn.pack(side="right")
        
        # Login button
        login_btn = ctk.CTkButton(
            form_frame,
            text="Login to Account",
            height=50,
            font=("Arial", 15, "bold"),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            text_color="white",
            corner_radius=12,
            command=self.login
        )
        login_btn.pack(fill="x", pady=(0, 25))
        
        # Divider
        divider_frame = ctk.CTkFrame(form_frame, fg_color=config.COLORS['light'], height=20)
        divider_frame.pack(fill="x", pady=(0, 20))
        
        ctk.CTkFrame(divider_frame, fg_color="#E5E7EB", height=1).pack(
            side="left", fill="x", expand=True, padx=(0, 15)
        )
        ctk.CTkLabel(
            divider_frame,
            text="OR",
            font=("Arial", 11),
            text_color="#9CA3AF"
        ).pack(side="left")
        ctk.CTkFrame(divider_frame, fg_color="#E5E7EB", height=1).pack(
            side="left", fill="x", expand=True, padx=(15, 0)
        )
        
        # Sign up link
        signup_frame = ctk.CTkFrame(form_frame, fg_color=config.COLORS['light'])
        signup_frame.pack()
        
        ctk.CTkLabel(
            signup_frame,
            text="Don't have an account?",
            font=("Arial", 13),
            text_color="#6B7280"
        ).pack(side="left", padx=(0, 5))
        
        signup_btn = ctk.CTkButton(
            signup_frame,
            text="Sign up for free",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['primary'],
            fg_color=config.COLORS['light'],
            hover_color=config.COLORS['gray_light'],
            command=self.app.show_signup_screen
        )
        signup_btn.pack(side="left")
    
    def toggle_password(self):
        """Toggle password visibility"""
        self.show_password = not self.show_password
        if self.show_password:
            self.password_entry.configure(show="")
            self.show_pass_btn.configure(text="👁‍🗨")
        else:
            self.password_entry.configure(show="•")
            self.show_pass_btn.configure(text="👁")
    
    def login(self):
        """Handle login with specific error messages"""
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        
        # Validation
        if not email:
            messagebox.showerror("Login Failed", "Please enter your email address")
            return
        
        if not password:
            messagebox.showerror("Login Failed", "Please enter your password")
            return
        
        # Check if email exists
        user = self.db.get_user_by_email(email)
        
        if not user:
            messagebox.showerror("Login Failed", "Email not found. Please check your email or sign up.")
            return
        
        # Verify password
        if not verify_password(password, user['password']):
            messagebox.showerror("Login Failed", "Wrong password. Please try again.")
            return
        
        # Check if account is active
        if not user.get('is_active', True):
            messagebox.showerror(
                "Account Inactive",
                "Your account has been deactivated. Please contact support."
            )
            return
        
        # Login successful
        session.login(user, remember=self.remember_var.get())
        messagebox.showinfo("Login Successful", f"Welcome back, {user['first_name']}!")
        self.app.navigate_based_on_role()