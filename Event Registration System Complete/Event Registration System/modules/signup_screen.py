import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path
from PIL import Image
import config
from utils import (hash_password, validate_email, validate_phone_10digit,
                   validate_password_strength, show_error, show_success)
from db_connector import get_db_connection

class SignupScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.show_password = False
        self.show_confirm_password = False
        self.setup_ui()
    
    def setup_ui(self):
        """Setup signup screen UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color="white")
        main_frame.pack(fill="both", expand=True)
        
        # Load background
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
                except:
                    continue
        
        if not bg_loaded:
            main_frame.configure(fg_color=config.COLORS['primary'])
        
        # Signup form container
        form_container = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=30,
            width=520,
            height=750
        )
        form_container.place(relx=0.7, rely=0.5, anchor="center")
        
        # Scrollable form
        scroll_frame = ctk.CTkScrollableFrame(
            form_container,
            fg_color="white",
            width=420,
            height=680
        )
        scroll_frame.pack(fill="both", expand=True, padx=50, pady=35)
        
        # Icon
        icon_frame = ctk.CTkFrame(
            scroll_frame,
            fg_color=config.COLORS['primary'],
            width=80,
            height=80,
            corner_radius=40
        )
        icon_frame.pack(pady=(10, 20))
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text="👤",
            font=("Arial", 36),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        ctk.CTkLabel(
            scroll_frame,
            text="Create Account",
            font=("Arial", 26, "bold"),
            text_color="#1F2937"
        ).pack(pady=(0, 5))
        
        ctk.CTkLabel(
            scroll_frame,
            text="Join us today",
            font=("Arial", 13),
            text_color="#6B7280"
        ).pack(pady=(0, 25))
        
        # First Name
        self.create_input_field(scroll_frame, "First Name", "first_name_entry", 
                                "Enter first name")
        
        # Last Name
        self.create_input_field(scroll_frame, "Last Name", "last_name_entry",
                                "Enter last name")
        
        # Email
        self.create_input_field(scroll_frame, "Email Address", "email_entry",
                                "Enter email address")
        
        # Phone (MANDATORY 10 digits)
        ctk.CTkLabel(
            scroll_frame,
            text="Phone Number (10 digits) *",
            font=("Arial", 11, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        self.phone_entry = ctk.CTkEntry(
            scroll_frame,
            placeholder_text="Enter 10-digit phone number",
            height=45,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 12),
            corner_radius=10
        )
        self.phone_entry.pack(fill="x", pady=(0, 15))
        
        # Role Selection (MANDATORY)
        ctk.CTkLabel(
            scroll_frame,
            text="Select Your Role *",
            font=("Arial", 11, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        self.role_var = ctk.StringVar(value="Attendee")
        role_frame = ctk.CTkFrame(scroll_frame, fg_color=config.COLORS['light'])
        role_frame.pack(fill="x", pady=(0, 15))
        
        # Attendee radio
        ctk.CTkRadioButton(
            role_frame,
            text="Attendee (Join events)",
            variable=self.role_var,
            value="Attendee",
            font=("Arial", 12),
            text_color="#374151",
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            border_color="#D1D5DB"
        ).pack(anchor="w", pady=3)
        
        # Coordinator radio
        ctk.CTkRadioButton(
            role_frame,
            text="Coordinator (Organize events)",
            variable=self.role_var,
            value="Coordinator",
            font=("Arial", 12),
            text_color="#374151",
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            border_color="#D1D5DB"
        ).pack(anchor="w", pady=3)
        
        # Organization (Optional)
        ctk.CTkLabel(
            scroll_frame,
            text="Organization (Optional)",
            font=("Arial", 11, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(5, 8))
        
        self.organization_entry = ctk.CTkEntry(
            scroll_frame,
            placeholder_text="Enter organization",
            height=45,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 12),
            corner_radius=10
        )
        self.organization_entry.pack(fill="x", pady=(0, 15))
        
        # Password with show checkbox
        ctk.CTkLabel(
            scroll_frame,
            text="Password",
            font=("Arial", 11, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        password_frame = ctk.CTkFrame(scroll_frame, fg_color="white")
        password_frame.pack(fill="x", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            password_frame,
            placeholder_text="Enter password",
            show="•",
            height=45,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 12),
            corner_radius=10
        )
        self.password_entry.pack(fill="x")
        
        # Show password button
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
        
        # Password hint
        ctk.CTkLabel(
            scroll_frame,
            text="Min 8 characters, 1 uppercase, 1 lowercase, 1 number, 1 special char",
            font=("Arial", 10),
            text_color="#9CA3AF",
            anchor="w"
        ).pack(fill="x", pady=(2, 15))
        
        # Confirm Password with show checkbox
        ctk.CTkLabel(
            scroll_frame,
            text="Confirm Password",
            font=("Arial", 11, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        confirm_pass_frame = ctk.CTkFrame(scroll_frame, fg_color="white")
        confirm_pass_frame.pack(fill="x", pady=(0, 20))
        
        self.confirm_password_entry = ctk.CTkEntry(
            confirm_pass_frame,
            placeholder_text="Re-enter password",
            show="•",
            height=45,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 12),
            corner_radius=10
        )
        self.confirm_password_entry.pack(fill="x")
        
        # Show confirm password button
        self.show_confirm_btn = ctk.CTkButton(
            confirm_pass_frame,
            text="👁",
            width=35,
            height=35,
            fg_color=config.COLORS['light'],
            hover_color="#F3F4F6",
            text_color="#9CA3AF",
            font=("Arial", 16),
            corner_radius=8,
            command=self.toggle_confirm_password
        )
        self.show_confirm_btn.place(relx=0.95, rely=0.5, anchor="e")
        
        # Signup button
        signup_btn = ctk.CTkButton(
            scroll_frame,
            text="Create Account",
            height=50,
            font=("Arial", 15, "bold"),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            text_color="white",
            corner_radius=12,
            command=self.signup
        )
        signup_btn.pack(fill="x", pady=(0, 20))
        
        # Divider
        divider_frame = ctk.CTkFrame(scroll_frame, fg_color=config.COLORS['light'], height=20)
        divider_frame.pack(fill="x", pady=(0, 15))
        
        ctk.CTkFrame(divider_frame, fg_color="#E5E7EB", height=1).pack(
            side="left", fill="x", expand=True, padx=(0, 15)
        )
        ctk.CTkLabel(divider_frame, text="OR", font=("Arial", 11),
                    text_color="#9CA3AF").pack(side="left")
        ctk.CTkFrame(divider_frame, fg_color="#E5E7EB", height=1).pack(
            side="left", fill="x", expand=True, padx=(15, 0)
        )
        
        # Login link
        login_frame = ctk.CTkFrame(scroll_frame, fg_color=config.COLORS['light'])
        login_frame.pack(pady=(0, 20))
        
        ctk.CTkLabel(
            login_frame,
            text="Already have an account?",
            font=("Arial", 13),
            text_color="#6B7280"
        ).pack(side="left", padx=(0, 5))
        
        login_btn = ctk.CTkButton(
            login_frame,
            text="Login",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['primary'],
            fg_color=config.COLORS['light'],
            hover_color=config.COLORS['gray_light'],
            command=self.app.show_login_screen
        )
        login_btn.pack(side="left")
    
    def create_input_field(self, parent, label, attr_name, placeholder):
        """Helper to create input field"""
        ctk.CTkLabel(
            parent,
            text=label,
            font=("Arial", 11, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=45,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 12),
            corner_radius=10
        )
        entry.pack(fill="x", pady=(0, 15))
        setattr(self, attr_name, entry)
    
    def toggle_password(self):
        """Toggle password visibility"""
        self.show_password = not self.show_password
        if self.show_password:
            self.password_entry.configure(show="")
            self.show_pass_btn.configure(text="👁‍🗨")
        else:
            self.password_entry.configure(show="•")
            self.show_pass_btn.configure(text="👁")
    
    def toggle_confirm_password(self):
        """Toggle confirm password visibility"""
        self.show_confirm_password = not self.show_confirm_password
        if self.show_confirm_password:
            self.confirm_password_entry.configure(show="")
            self.show_confirm_btn.configure(text="👁‍🗨")
        else:
            self.confirm_password_entry.configure(show="•")
            self.show_confirm_btn.configure(text="👁")
    
    def signup(self):
        """Handle user signup with detailed validation"""
        first_name = self.first_name_entry.get().strip()
        last_name = self.last_name_entry.get().strip()
        email = self.email_entry.get().strip().lower()
        phone = self.phone_entry.get().strip()
        role = self.role_var.get()
        organization = self.organization_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        # Detailed validation with specific error messages
        if not first_name:
            messagebox.showerror("Validation Error", "First name is required")
            return
        
        if not last_name:
            messagebox.showerror("Validation Error", "Last name is required")
            return
        
        if not email:
            messagebox.showerror("Validation Error", "Email address is required")
            return
        
        if not validate_email(email):
            messagebox.showerror("Invalid Email", "Please enter a valid email address")
            return
        
        # Phone validation (MANDATORY 10 digits)
        if not phone:
            messagebox.showerror("Validation Error", "Phone number is required")
            return
        
        if not validate_phone_10digit(phone):
            messagebox.showerror(
                "Invalid Phone Number",
                "Phone number must be exactly 10 digits"
            )
            return
        
        if not password:
            messagebox.showerror("Validation Error", "Password is required")
            return
        
        if not confirm_password:
            messagebox.showerror("Validation Error", "Please confirm your password")
            return
        
        # Password strength validation
        is_valid, message = validate_password_strength(password)
        if not is_valid:
            messagebox.showerror("Weak Password", message)
            return
        
        if password != confirm_password:
            messagebox.showerror("Password Mismatch", "Passwords do not match")
            return
        
        # Check if email already exists
        existing_user = self.db.get_user_by_email(email)
        if existing_user:
            messagebox.showerror(
                "Email Already Registered",
                "An account with this email already exists. Please login."
            )
            return
        
        # Check if phone already exists
        existing_phone = self.db.get_user_by_phone(phone)
        if existing_phone:
            messagebox.showerror(
                "Phone Number Already Registered",
                "This phone number is already registered. Please use a different number."
            )
            return
        
        # Hash password
        password_hash = hash_password(password)
        
        # Create user
        try:
            user_id = self.db.create_user(
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=password_hash,
                phone=phone,
                organization=organization if organization else None,
                role=role
            )
            
            if user_id:
                messagebox.showinfo(
                    "Registration Successful",
                    f"Welcome, {first_name}! Your account has been created successfully."
                )
                self.app.show_login_screen()
            else:
                messagebox.showerror(
                    "Registration Failed",
                    "Could not create account. Please try again."
                )
        except Exception as e:
            messagebox.showerror("Registration Error", f"An error occurred: {str(e)}")