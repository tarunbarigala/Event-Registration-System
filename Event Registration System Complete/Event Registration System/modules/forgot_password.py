import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path
from PIL import Image
import config
from utils import generate_otp, hash_password, validate_phone_10digit, validate_password_strength
from db_connector import get_db_connection
from datetime import datetime, timedelta

class ForgotPasswordScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.show_new_password = False
        self.show_confirm_password = False
        self.current_step = 1  # 1: Enter phone, 2: Verify OTP, 3: New password
        self.user_id = None
        self.phone_number = None
        self.otp_id = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup forgot password screen UI"""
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
        
        # Form container
        self.form_container = ctk.CTkFrame(
            main_frame,
            fg_color="white",
            corner_radius=30,
            width=500,
            height=550
        )
        self.form_container.place(relx=0.7, rely=0.5, anchor="center")
        
        # Content frame (will be refreshed for each step)
        self.content_frame = ctk.CTkFrame(self.form_container, fg_color="white")
        self.content_frame.pack(fill="both", expand=True, padx=50, pady=40)
        
        self.show_step_1()
    
    def clear_content(self):
        """Clear content frame"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def show_step_1(self):
        """Step 1: Enter phone number"""
        self.clear_content()
        self.current_step = 1
        
        # Icon
        icon_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=config.COLORS['primary'],
            width=90,
            height=90,
            corner_radius=45
        )
        icon_frame.pack(pady=(0, 25))
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text="🔐",
            font=("Arial", 40),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        ctk.CTkLabel(
            self.content_frame,
            text="Forgot Password?",
            font=("Arial", 26, "bold"),
            text_color="#1F2937"
        ).pack(pady=(0, 8))
        
        ctk.CTkLabel(
            self.content_frame,
            text="Enter your registered phone number to receive OTP",
            font=("Arial", 13),
            text_color="#6B7280",
            wraplength=380
        ).pack(pady=(0, 30))
        
        # Phone field
        ctk.CTkLabel(
            self.content_frame,
            text="Phone Number",
            font=("Arial", 12, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        self.phone_entry = ctk.CTkEntry(
            self.content_frame,
            placeholder_text="Enter 10-digit phone number",
            height=50,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 13),
            corner_radius=12
        )
        self.phone_entry.pack(fill="x", pady=(0, 25))
        self.phone_entry.bind('<Return>', lambda e: self.send_otp())
        
        # Send OTP button
        send_btn = ctk.CTkButton(
            self.content_frame,
            text="Send OTP",
            height=50,
            font=("Arial", 15, "bold"),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            text_color="white",
            corner_radius=12,
            command=self.send_otp
        )
        send_btn.pack(fill="x", pady=(0, 20))
        
        # Back to login
        back_frame = ctk.CTkFrame(self.content_frame, fg_color=config.COLORS['light'])
        back_frame.pack()
        
        ctk.CTkLabel(
            back_frame,
            text="Remember your password?",
            font=("Arial", 13),
            text_color="#6B7280"
        ).pack(side="left", padx=(0, 5))
        
        back_btn = ctk.CTkButton(
            back_frame,
            text="Back to Login",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['primary'],
            fg_color=config.COLORS['light'],
            hover_color=config.COLORS['gray_light'],
            command=self.app.show_login_screen
        )
        back_btn.pack(side="left")
    
    def send_otp(self):
        """Send OTP to phone number"""
        phone = self.phone_entry.get().strip()
        
        # Validate phone
        if not phone:
            messagebox.showerror("Validation Error", "Please enter your phone number")
            return
        
        if not validate_phone_10digit(phone):
            messagebox.showerror(
                "Invalid Phone Number",
                "Phone number must be exactly 10 digits"
            )
            return
        
        # Check if phone exists
        user = self.db.get_user_by_phone(phone)
        if not user:
            messagebox.showerror(
                "Phone Number Not Found",
                "This phone number is not registered. Please check and try again."
            )
            return
        
        # Generate OTP
        otp = generate_otp()
        
        # Calculate expiry (10 minutes from now)
        expires_at = datetime.now() + timedelta(minutes=config.OTP_SETTINGS['expiry_minutes'])
        
        # Save OTP to database
        try:
            otp_id = self.db.create_password_reset(
                user_id=user['user_id'],
                phone=phone,
                otp=otp,
                expires_at=expires_at
            )
            
            if otp_id:
                self.user_id = user['user_id']
                self.phone_number = phone
                self.otp_id = otp_id
                
                # In production, send OTP via SMS
                # For development, show OTP in messagebox
                messagebox.showinfo(
                    "OTP Sent",
                    f"OTP has been sent to {phone}\n\n[DEV MODE] Your OTP is: {otp}\n\nOTP valid for {config.OTP_SETTINGS['expiry_minutes']} minutes"
                )
                
                self.show_step_2()
            else:
                messagebox.showerror("Error", "Failed to generate OTP. Please try again.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def show_step_2(self):
        """Step 2: Verify OTP"""
        self.clear_content()
        self.current_step = 2
        
        # Icon
        icon_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=config.COLORS['primary'],
            width=90,
            height=90,
            corner_radius=45
        )
        icon_frame.pack(pady=(0, 25))
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text="📱",
            font=("Arial", 40),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        ctk.CTkLabel(
            self.content_frame,
            text="Verify OTP",
            font=("Arial", 26, "bold"),
            text_color="#1F2937"
        ).pack(pady=(0, 8))
        
        ctk.CTkLabel(
            self.content_frame,
            text=f"Enter the 6-digit OTP sent to {self.phone_number}",
            font=("Arial", 13),
            text_color="#6B7280",
            wraplength=380
        ).pack(pady=(0, 30))
        
        # OTP field
        ctk.CTkLabel(
            self.content_frame,
            text="Enter OTP",
            font=("Arial", 12, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        self.otp_entry = ctk.CTkEntry(
            self.content_frame,
            placeholder_text="Enter 6-digit OTP",
            height=50,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 20, "bold"),
            justify="center",
            corner_radius=12
        )
        self.otp_entry.pack(fill="x", pady=(0, 25))
        self.otp_entry.bind('<Return>', lambda e: self.verify_otp())
        
        # Verify button
        verify_btn = ctk.CTkButton(
            self.content_frame,
            text="Verify OTP",
            height=50,
            font=("Arial", 15, "bold"),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            text_color="white",
            corner_radius=12,
            command=self.verify_otp
        )
        verify_btn.pack(fill="x", pady=(0, 15))
        
        # Resend OTP
        resend_frame = ctk.CTkFrame(self.content_frame, fg_color=config.COLORS['light'])
        resend_frame.pack(pady=(0, 10))
        
        ctk.CTkLabel(
            resend_frame,
            text="Didn't receive OTP?",
            font=("Arial", 12),
            text_color="#6B7280"
        ).pack(side="left", padx=(0, 5))
        
        resend_btn = ctk.CTkButton(
            resend_frame,
            text="Resend",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['primary'],
            fg_color=config.COLORS['light'],
            hover_color=config.COLORS['gray_light'],
            command=self.resend_otp
        )
        resend_btn.pack(side="left")
    
    def verify_otp(self):
        """Verify entered OTP"""
        otp = self.otp_entry.get().strip()
        
        if not otp:
            messagebox.showerror("Validation Error", "Please enter the OTP")
            return
        
        if len(otp) != 6 or not otp.isdigit():
            messagebox.showerror("Invalid OTP", "OTP must be 6 digits")
            return
        
        # Verify OTP from database
        is_valid = self.db.verify_otp(self.phone_number, otp)
        
        if is_valid:
            messagebox.showinfo("Success", "OTP verified successfully!")
            self.show_step_3()
        else:
            messagebox.showerror(
                "Invalid OTP",
                "The OTP you entered is incorrect or has expired. Please try again."
            )
    
    def resend_otp(self):
        """Resend OTP"""
        # Mark old OTP as used
        self.db.mark_otp_used(self.otp_id)
        
        # Generate new OTP
        otp = generate_otp()
        expires_at = datetime.now() + timedelta(minutes=config.OTP_SETTINGS['expiry_minutes'])
        
        try:
            otp_id = self.db.create_password_reset(
                user_id=self.user_id,
                phone=self.phone_number,
                otp=otp,
                expires_at=expires_at
            )
            
            if otp_id:
                self.otp_id = otp_id
                messagebox.showinfo(
                    "OTP Resent",
                    f"A new OTP has been sent to {self.phone_number}\n\n[DEV MODE] Your OTP is: {otp}"
                )
            else:
                messagebox.showerror("Error", "Failed to resend OTP")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def show_step_3(self):
        """Step 3: Set new password"""
        self.clear_content()
        self.current_step = 3
        
        # Icon
        icon_frame = ctk.CTkFrame(
            self.content_frame,
            fg_color=config.COLORS['primary'],
            width=90,
            height=90,
            corner_radius=45
        )
        icon_frame.pack(pady=(0, 25))
        icon_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            icon_frame,
            text="🔑",
            font=("Arial", 40),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        ctk.CTkLabel(
            self.content_frame,
            text="Set New Password",
            font=("Arial", 26, "bold"),
            text_color="#1F2937"
        ).pack(pady=(0, 8))
        
        ctk.CTkLabel(
            self.content_frame,
            text="Create a strong password for your account",
            font=("Arial", 13),
            text_color="#6B7280"
        ).pack(pady=(0, 30))
        
        # New Password
        ctk.CTkLabel(
            self.content_frame,
            text="New Password",
            font=("Arial", 12, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        new_pass_frame = ctk.CTkFrame(self.content_frame, fg_color="white")
        new_pass_frame.pack(fill="x", pady=(0, 15))
        
        self.new_password_entry = ctk.CTkEntry(
            new_pass_frame,
            placeholder_text="Enter new password",
            show="•",
            height=50,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 13),
            corner_radius=12
        )
        self.new_password_entry.pack(fill="x")
        
        self.show_new_btn = ctk.CTkButton(
            new_pass_frame,
            text="👁",
            width=35,
            height=35,
            fg_color=config.COLORS['light'],
            hover_color="#F3F4F6",
            text_color="#9CA3AF",
            font=("Arial", 16),
            corner_radius=8,
            command=self.toggle_new_password
        )
        self.show_new_btn.place(relx=0.95, rely=0.5, anchor="e")
        
        # Confirm Password
        ctk.CTkLabel(
            self.content_frame,
            text="Confirm Password",
            font=("Arial", 12, "bold"),
            text_color="#374151",
            anchor="w"
        ).pack(fill="x", pady=(0, 8))
        
        confirm_pass_frame = ctk.CTkFrame(self.content_frame, fg_color="white")
        confirm_pass_frame.pack(fill="x", pady=(0, 25))
        
        self.confirm_password_entry = ctk.CTkEntry(
            confirm_pass_frame,
            placeholder_text="Re-enter password",
            show="•",
            height=50,
            border_width=2,
            border_color="#E5E7EB",
            fg_color="white",
            text_color="#1F2937",
            font=("Arial", 13),
            corner_radius=12
        )
        self.confirm_password_entry.pack(fill="x")
        self.confirm_password_entry.bind('<Return>', lambda e: self.reset_password())
        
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
        
        # Reset button
        reset_btn = ctk.CTkButton(
            self.content_frame,
            text="Reset Password",
            height=50,
            font=("Arial", 15, "bold"),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            text_color="white",
            corner_radius=12,
            command=self.reset_password
        )
        reset_btn.pack(fill="x")
    
    def toggle_new_password(self):
        """Toggle new password visibility"""
        self.show_new_password = not self.show_new_password
        if self.show_new_password:
            self.new_password_entry.configure(show="")
            self.show_new_btn.configure(text="👁‍🗨")
        else:
            self.new_password_entry.configure(show="•")
            self.show_new_btn.configure(text="👁")
    
    def toggle_confirm_password(self):
        """Toggle confirm password visibility"""
        self.show_confirm_password = not self.show_confirm_password
        if self.show_confirm_password:
            self.confirm_password_entry.configure(show="")
            self.show_confirm_btn.configure(text="👁‍🗨")
        else:
            self.confirm_password_entry.configure(show="•")
            self.show_confirm_btn.configure(text="👁")
    
    def reset_password(self):
        """Reset password"""
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not new_password:
            messagebox.showerror("Validation Error", "Please enter new password")
            return
        
        if not confirm_password:
            messagebox.showerror("Validation Error", "Please confirm your password")
            return
        
        # Validate password strength
        is_valid, message = validate_password_strength(new_password)
        if not is_valid:
            messagebox.showerror("Weak Password", message)
            return
        
        if new_password != confirm_password:
            messagebox.showerror("Password Mismatch", "Passwords do not match")
            return
        
        # Hash and update password
        password_hash = hash_password(new_password)
        
        try:
            success = self.db.update_user_password(self.user_id, password_hash)
            
            if success:
                # Mark OTP as used
                self.db.mark_otp_used(self.otp_id)
                
                messagebox.showinfo(
                    "Success",
                    "Your password has been reset successfully!\nPlease login with your new password."
                )
                self.app.show_login_screen()
            else:
                messagebox.showerror("Error", "Failed to reset password. Please try again.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")