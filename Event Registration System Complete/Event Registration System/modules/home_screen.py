# home_screen.py
"""
Home Screen Module
Public landing page (optional)
"""

import customtkinter as ctk
import config

class HomeScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.setup_ui()
    
    def setup_ui(self):
        """Setup home screen UI"""
        main_frame = ctk.CTkFrame(self.parent, fg_color=config.COLORS['light'])
        main_frame.pack(fill="both", expand=True)
        
        # Hero section
        hero_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS['primary'])
        hero_frame.pack(fill="both", expand=True)
        
        content = ctk.CTkFrame(hero_frame, fg_color=config.COLORS['light'])
        content.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(
            content,
            text=config.APP_SETTINGS['app_name'],
            font=("Arial", 48, "bold"),
            text_color="white"
        ).pack(pady=(0, 20))
        
        ctk.CTkLabel(
            content,
            text="Your Complete Event Management Solution",
            font=("Arial", 20),
            text_color="white"
        ).pack(pady=(0, 40))
        
        button_frame = ctk.CTkFrame(content, fg_color=config.COLORS['light'])
        button_frame.pack()
        
        ctk.CTkButton(
            button_frame,
            text="Login",
            font=("Arial", 16, "bold"),
            height=50,
            width=150,
            command=self.app.show_login_screen
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            button_frame,
            text="Sign Up",
            font=("Arial", 16, "bold"),
            height=50,
            width=150,
            fg_color="white",
            text_color=config.COLORS['primary'],
            command=self.app.show_signup_screen
        ).pack(side="left", padx=10)

