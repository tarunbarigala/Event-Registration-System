import customtkinter as ctk
import config
from utils import (session, validate_email, validate_phone_10digit, 
                   show_error, show_success, get_initials)
from db_connector import get_db_connection

class ProfileScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.setup_ui()
        self.load_profile_data()
    
    def setup_ui(self):
        """Setup profile UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color=config.COLORS['light'])
        main_frame.pack(fill="both", expand=True)
        
        # Sidebar
        self.create_sidebar(main_frame)
        
        # Content area
        content_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS['light'])
        content_frame.pack(side="right", fill="both", expand=True)
        
        # Header
        self.create_header(content_frame)
        
        # Scrollable content
        scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Profile form
        self.create_profile_form(scroll_frame)
    
    def create_sidebar(self, parent):
        """Create sidebar with navigation"""
        sidebar = ctk.CTkFrame(
            parent,
            width=250,
            fg_color=config.COLORS['sidebar_bg'],
            corner_radius=0
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Logo/Brand section
        brand_frame = ctk.CTkFrame(sidebar, fg_color=config.COLORS['sidebar_bg'])
        brand_frame.pack(fill="x", padx=15, pady=20)
        
        ctk.CTkLabel(
            brand_frame,
            text="🎫 EventConnect",
            font=("Arial", 20, "bold"),
            text_color="white"
        ).pack(anchor="w")
        
        user_role = self.current_user.get('role', 'User')
        ctk.CTkLabel(
            brand_frame,
            text=f"{user_role} Portal",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))
        
        # Navigation buttons based on role
        self.create_role_navigation(sidebar)
        
        # Logout button at bottom
        ctk.CTkButton(
            sidebar,
            text="➜ Logout",
            command=self.app.logout,
            fg_color=config.COLORS['sidebar_bg'],
            hover_color=config.COLORS['danger'],
            text_color="white",
            font=("Arial", 14),
            anchor="w",
            height=45
        ).pack(side="bottom", fill="x", padx=15, pady=30)
    
    def create_role_navigation(self, sidebar):
        """Create navigation based on user role"""
        role = self.current_user.get('role')
        
        if role == 'Admin':
            nav_buttons = [
                ("🏠 Dashboard", self.app.show_admin_dashboard, "home"),
                ("👥 Manage Users", self.app.show_manage_users_screen, "users"),
                ("📊 Reports", self.app.show_admin_reports_screen, "reports"),
                ("👤 Profile", self.app.show_profile_screen, "profile"),
            ]
        elif role == 'Coordinator':
            nav_buttons = [
                ("🏠 Dashboard", self.app.show_coordinator_dashboard, "home"),
                ("📅 My Events", self.app.show_manage_events_screen, "events"),
                ("➕ Create Event", self.app.show_create_event_screen, "create"),
                ("📊 Reports", self.app.show_reports_screen, "reports"),
                ("👤 Profile", self.app.show_profile_screen, "profile"),
            ]
        else:  # Attendee
            nav_buttons = [
                ("🏠 Home", self.app.show_attendee_dashboard, "home"),
                ("📅 Events", self.app.show_event_list_screen, "events"),
                ("📋 Registrations", self.app.show_my_events_screen, "registrations"),
                ("👤 Profile", self.app.show_profile_screen, "profile"),
            ]
        
        for text, command, key in nav_buttons:
            active = key == "profile"  # Profile is active
            
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                fg_color="white" if active else config.COLORS['sidebar_bg'],
                hover_color=config.COLORS['sidebar_hover'],
                text_color=config.COLORS['primary'] if active else "white",
                font=("Arial", 14, "bold" if active else "normal"),
                anchor="w",
                height=45
            )
            btn.pack(fill="x", padx=15, pady=5)
    
    def create_header(self, parent):
        """Create header section"""
        header_frame = ctk.CTkFrame(parent, fg_color="white", height=80)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            header_frame,
            text="My Profile 👤",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
    
    def create_profile_form(self, parent):
        """Create profile form"""
        # Profile container
        form_container = ctk.CTkFrame(parent, fg_color="white", corner_radius=15)
        form_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Avatar section
        avatar_frame = ctk.CTkFrame(form_container, fg_color="white")
        avatar_frame.pack(pady=(30, 20))
        
        # Large avatar
        initials = get_initials(
            self.current_user.get('first_name', ''),
            self.current_user.get('last_name', '')
        )
        
        avatar = ctk.CTkLabel(
            avatar_frame,
            text=initials,
            font=("Arial", 36, "bold"),
            text_color="white",
            fg_color=config.COLORS['primary'],
            width=100,
            height=100,
            corner_radius=50
        )
        avatar.pack()
        
        # Form fields
        form_frame = ctk.CTkFrame(form_container, fg_color="white")
        form_frame.pack(fill="both", expand=True, padx=40, pady=(10, 30))
        
        # First Name
        ctk.CTkLabel(
            form_frame,
            text="First Name",
            font=("Arial", 12, "bold"),
            text_color="gray",
            anchor="w"
        ).pack(fill="x", pady=(10, 5))
        
        self.first_name_entry = ctk.CTkEntry(
            form_frame,
            font=("Arial", 14),
            height=40
        )
        self.first_name_entry.pack(fill="x", pady=(0, 15))
        
        # Last Name
        ctk.CTkLabel(
            form_frame,
            text="Last Name",
            font=("Arial", 12, "bold"),
            text_color="gray",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.last_name_entry = ctk.CTkEntry(
            form_frame,
            font=("Arial", 14),
            height=40
        )
        self.last_name_entry.pack(fill="x", pady=(0, 15))
        
        # Email (read-only)
        ctk.CTkLabel(
            form_frame,
            text="Email",
            font=("Arial", 12, "bold"),
            text_color="gray",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.email_entry = ctk.CTkEntry(
            form_frame,
            font=("Arial", 14),
            height=40,
            state="disabled"
        )
        self.email_entry.pack(fill="x", pady=(0, 15))
        
        # Phone
        ctk.CTkLabel(
            form_frame,
            text="Phone",
            font=("Arial", 12, "bold"),
            text_color="gray",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.phone_entry = ctk.CTkEntry(
            form_frame,
            font=("Arial", 14),
            height=40,
            placeholder_text="10 digit phone number"
        )
        self.phone_entry.pack(fill="x", pady=(0, 15))
        
        # Organization (optional)
        ctk.CTkLabel(
            form_frame,
            text="Organization (Optional)",
            font=("Arial", 12, "bold"),
            text_color="gray",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.organization_entry = ctk.CTkEntry(
            form_frame,
            font=("Arial", 14),
            height=40
        )
        self.organization_entry.pack(fill="x", pady=(0, 15))
        
        # Role (read-only)
        ctk.CTkLabel(
            form_frame,
            text="Role",
            font=("Arial", 12, "bold"),
            text_color="gray",
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.role_entry = ctk.CTkEntry(
            form_frame,
            font=("Arial", 14),
            height=40,
            state="disabled"
        )
        self.role_entry.pack(fill="x", pady=(0, 20))
        
        # Update button
        ctk.CTkButton(
            form_frame,
            text="Update Profile",
            command=self.update_profile,
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 16, "bold"),
            height=50
        ).pack(fill="x", pady=(10, 0))
    
    def load_profile_data(self):
        """Load user profile data"""
        try:
            # Populate form fields
            self.first_name_entry.insert(0, self.current_user.get('first_name', ''))
            self.last_name_entry.insert(0, self.current_user.get('last_name', ''))
            self.email_entry.configure(state="normal")
            self.email_entry.insert(0, self.current_user.get('email', ''))
            self.email_entry.configure(state="disabled")
            self.phone_entry.insert(0, self.current_user.get('phone', ''))
            self.organization_entry.insert(0, self.current_user.get('organization', ''))
            self.role_entry.configure(state="normal")
            self.role_entry.insert(0, self.current_user.get('role', ''))
            self.role_entry.configure(state="disabled")
            
        except Exception as e:
            show_error("Error", f"Failed to load profile: {str(e)}")
    
    def update_profile(self):
        """Update user profile"""
        try:
            # Get values
            first_name = self.first_name_entry.get().strip()
            last_name = self.last_name_entry.get().strip()
            phone = self.phone_entry.get().strip()
            organization = self.organization_entry.get().strip()
            
            # Validate
            if not first_name:
                show_error("Validation Error", "First name is required")
                return
            
            if not last_name:
                show_error("Validation Error", "Last name is required")
                return
            
            if phone and not validate_phone_10digit(phone):
                show_error("Validation Error", "Phone number must be exactly 10 digits")
                return
            
            # Update database
            user_id = session.get_user_id()
            self.db.update_user_profile(
                user_id=user_id,
                first_name=first_name,
                last_name=last_name,
                phone=phone if phone else None,
                organization=organization if organization else None
            )
            
            # Update session
            self.current_user['first_name'] = first_name
            self.current_user['last_name'] = last_name
            self.current_user['phone'] = phone
            self.current_user['organization'] = organization
            
            session.login(self.current_user, session.remember_me)
            
            show_success("Success", "Profile updated successfully!")
            
        except Exception as e:
            show_error("Update Failed", f"Failed to update profile: {str(e)}")