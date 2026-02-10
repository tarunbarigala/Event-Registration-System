"""
Manage Users Screen Module - WITH CONSISTENT DESIGN & TABLE ALIGNMENT
Admin screen for managing system users
"""

import customtkinter as ctk
import config
from utils import session, show_error, show_success, confirm_action, hash_password, get_initials
from db_connector import get_db_connection

class ManageUsersScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.users = []
        self.filter_role = "All"
        
        self.setup_ui()
        self.load_users()
    
    def setup_ui(self):
        """Setup manage users UI"""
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
        
        # Filter section
        self.create_filters(content_frame)
        
        # Scrollable content
        self.scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Users container
        self.users_container = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="white",
            corner_radius=15
        )
        self.users_container.pack(fill="both", expand=True)
    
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
        
        ctk.CTkLabel(
            brand_frame,
            text="Admin Portal",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Dashboard", self.app.show_admin_dashboard, "home"),
            ("👥 Manage Users", self.app.show_manage_users_screen, "users"),
            ("📊 Reports", self.app.show_admin_reports_screen, "reports"),
            ("👤 Profile", self.app.show_profile_screen, "profile"),
        ]
        
        for text, command, key in nav_buttons:
            active = key == "users"
            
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
    
    def create_header(self, parent):
        """Create header section"""
        header_frame = ctk.CTkFrame(parent, fg_color="white", height=80)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Title
        ctk.CTkLabel(
            header_frame,
            text="Manage Users 👥",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Add user button
        ctk.CTkButton(
            header_frame,
            text="+ Add User",
            command=self.show_add_user_dialog,
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            font=("Arial", 14, "bold"),
            height=45,
            width=140
        ).pack(side="right", padx=20)
    
    def create_filters(self, parent):
        """Create filter section"""
        filter_frame = ctk.CTkFrame(parent, fg_color="white", height=60)
        filter_frame.pack(fill="x", padx=20, pady=(0, 10))
        filter_frame.pack_propagate(False)
        
        # Filter label
        ctk.CTkLabel(
            filter_frame,
            text="Filter by Role:",
            font=("Arial", 12, "bold"),
            text_color="gray"
        ).pack(side="left", padx=(20, 10))
        
        # Filter buttons
        filters = ["All", "Admin", "Coordinator", "Attendee"]
        
        for filter_option in filters:
            btn = ctk.CTkButton(
                filter_frame,
                text=filter_option,
                command=lambda f=filter_option: self.apply_filter(f),
                fg_color=config.COLORS['primary'] if filter_option == self.filter_role else "white",
                hover_color=config.COLORS['primary_hover'],
                text_color="white" if filter_option == self.filter_role else "gray",
                border_width=1 if filter_option != self.filter_role else 0,
                border_color=config.COLORS['border'],
                font=("Arial", 11),
                width=100,
                height=35
            )
            btn.pack(side="left", padx=5)
    
    def apply_filter(self, role):
        """Apply role filter"""
        self.filter_role = role
        self.load_users()
    
    def load_users(self):
        """Load users"""
        try:
            all_users = self.db.get_all_users()
            
            # Apply filter
            if self.filter_role == "All":
                self.users = all_users
            else:
                self.users = [u for u in all_users if u['role'] == self.filter_role]
            
            self.display_users()
            
        except Exception as e:
            show_error("Error", f"Failed to load users: {str(e)}")
            self.users = []
            self.display_users()
    
    def display_users(self):
        """Display users with perfect alignment"""
        # Clear existing content
        for widget in self.users_container.winfo_children():
            widget.destroy()
        
        if not self.users:
            self.show_empty_state()
            return
        
        # Table title
        title_frame = ctk.CTkFrame(self.users_container, fg_color="white")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            title_frame,
            text=f"Total Users: {len(self.users)}",
            font=("Arial", 16, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left")
        
        # Define column widths
        col_widths = {
            'name': 180,
            'email': 220,
            'role': 120,
            'organization': 160,
            'status': 100,
            'actions': 160
        }
        
        # Table header
        header_frame = ctk.CTkFrame(
            self.users_container,
            fg_color="#F3F4F6",
            height=50
        )
        header_frame.pack(fill="x", padx=20, pady=(10, 0))
        header_frame.pack_propagate(False)
        
        headers = [
            ("Name", col_widths['name']),
            ("Email", col_widths['email']),
            ("Role", col_widths['role']),
            ("Organization", col_widths['organization']),
            ("Status", col_widths['status']),
            ("Actions", col_widths['actions'])
        ]
        
        x_pos = 20
        for header_text, width in headers:
            label = ctk.CTkLabel(
                header_frame,
                text=header_text,
                font=("Arial", 12, "bold"),
                text_color="gray",
                anchor="w",
                width=width
            )
            label.place(x=x_pos, y=15)
            x_pos += width
        
        # User rows
        for i, user in enumerate(self.users):
            self.create_user_row(user, i, col_widths)
    
    def create_user_row(self, user, index, col_widths):
        """Create user row with perfect alignment"""
        row_frame = ctk.CTkFrame(
            self.users_container,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=65
        )
        row_frame.pack(fill="x", padx=20, pady=1)
        row_frame.pack_propagate(False)
        
        x_pos = 20
        
        # Name
        full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}"
        if len(full_name) > 20:
            full_name = full_name[:17] + "..."
        
        name_label = ctk.CTkLabel(
            row_frame,
            text=full_name,
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w",
            width=col_widths['name']
        )
        name_label.place(x=x_pos, y=22)
        x_pos += col_widths['name']
        
        # Email
        email = user.get('email', 'N/A')
        if len(email) > 26:
            email = email[:23] + "..."
        
        email_label = ctk.CTkLabel(
            row_frame,
            text=email,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            width=col_widths['email']
        )
        email_label.place(x=x_pos, y=22)
        x_pos += col_widths['email']
        
        # Role badge
        role = user.get('role', 'Attendee')
        role_colors = {
            'Admin': config.COLORS['danger'],
            'Coordinator': config.COLORS['primary'],
            'Attendee': config.COLORS['info']
        }
        
        role_label = ctk.CTkLabel(
            row_frame,
            text=role,
            fg_color=role_colors.get(role, config.COLORS['gray']),
            text_color="white",
            font=("Arial", 11, "bold"),
            width=100,
            height=30,
            corner_radius=6
        )
        role_label.place(x=x_pos, y=17)
        x_pos += col_widths['role']
        
        # Organization
        org = user.get('organization', 'N/A')
        if org and len(org) > 18:
            org = org[:15] + "..."
        elif not org:
            org = 'N/A'
        
        org_label = ctk.CTkLabel(
            row_frame,
            text=org,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            width=col_widths['organization']
        )
        org_label.place(x=x_pos, y=22)
        x_pos += col_widths['organization']
        
        # Status badge
        is_active = user.get('is_active', True)
        status = "Active" if is_active else "Inactive"
        status_color = config.COLORS['success'] if is_active else config.COLORS['danger']
        
        status_label = ctk.CTkLabel(
            row_frame,
            text=status,
            fg_color=status_color,
            text_color="white",
            font=("Arial", 11, "bold"),
            width=80,
            height=30,
            corner_radius=6
        )
        status_label.place(x=x_pos, y=17)
        x_pos += col_widths['status']
        
        # Action buttons
        action_container = ctk.CTkFrame(row_frame, fg_color="transparent", width=col_widths['actions'])
        action_container.place(x=x_pos, y=13)
        
        # Edit button
        edit_btn = ctk.CTkButton(
            action_container,
            text="Edit",
            command=lambda: self.edit_user(user),
            fg_color=config.COLORS['info'],
            hover_color="#2563EB",
            font=("Arial", 10, "bold"),
            width=65,
            height=38
        )
        edit_btn.pack(side="left", padx=(0, 5))
        
        # Delete button (don't allow deleting self)
        if user['user_id'] != self.current_user['user_id']:
            delete_btn = ctk.CTkButton(
                action_container,
                text="Delete",
                command=lambda: self.delete_user(user),
                fg_color=config.COLORS['danger'],
                hover_color="#DC2626",
                font=("Arial", 10, "bold"),
                width=65,
                height=38
            )
            delete_btn.pack(side="left")
    
    def show_empty_state(self):
        """Show empty state"""
        empty_frame = ctk.CTkFrame(self.users_container, fg_color="white")
        empty_frame.pack(fill="both", expand=True, padx=20, pady=60)
        
        ctk.CTkLabel(
            empty_frame,
            text="👥",
            font=("Arial", 64)
        ).pack(pady=(40, 20))
        
        ctk.CTkLabel(
            empty_frame,
            text="No users found",
            font=("Arial", 20, "bold"),
            text_color="gray"
        ).pack()
        
        ctk.CTkLabel(
            empty_frame,
            text="Add users to get started or change filter",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=(10, 30))
        
        ctk.CTkButton(
            empty_frame,
            text="Add User",
            command=self.show_add_user_dialog,
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            font=("Arial", 16, "bold"),
            height=50,
            width=200
        ).pack(pady=(0, 40))
    
    def show_add_user_dialog(self):
        """Show add user dialog"""
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("Add New User")
        dialog.geometry("500x650")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (700 // 2)
        dialog.geometry(f"500x700+{x}+{y}")
        
        # Scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(dialog, fg_color="white")
        scroll_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Form frame
        form_frame = ctk.CTkFrame(scroll_frame, fg_color="white")
        form_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            form_frame,
            text="Add New User",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(pady=(0, 25))
        
        # First Name
        ctk.CTkLabel(
            form_frame,
            text="First Name *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        first_name_entry = ctk.CTkEntry(form_frame, placeholder_text="Enter first name", height=45)
        first_name_entry.pack(fill="x", pady=(0, 15))
        
        # Last Name
        ctk.CTkLabel(
            form_frame,
            text="Last Name *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        last_name_entry = ctk.CTkEntry(form_frame, placeholder_text="Enter last name", height=45)
        last_name_entry.pack(fill="x", pady=(0, 15))
        
        # Email
        ctk.CTkLabel(
            form_frame,
            text="Email *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        email_entry = ctk.CTkEntry(form_frame, placeholder_text="user@example.com", height=45)
        email_entry.pack(fill="x", pady=(0, 15))
        
        # Role
        ctk.CTkLabel(
            form_frame,
            text="Role *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        role_var = ctk.StringVar(value="Attendee")
        role_menu = ctk.CTkOptionMenu(
            form_frame,
            values=["Attendee", "Coordinator", "Admin"],
            variable=role_var,
            height=45
        )
        role_menu.pack(fill="x", pady=(0, 15))
        
        # Organization
        ctk.CTkLabel(
            form_frame,
            text="Organization",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        org_entry = ctk.CTkEntry(form_frame, placeholder_text="Optional", height=45)
        org_entry.pack(fill="x", pady=(0, 15))
        
        # Password
        ctk.CTkLabel(
            form_frame,
            text="Password *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        password_entry = ctk.CTkEntry(form_frame, placeholder_text="Enter password", show="•", height=45)
        password_entry.pack(fill="x", pady=(0, 20))
        
        # Buttons
        button_frame = ctk.CTkFrame(form_frame, fg_color="white")
        button_frame.pack(fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="Cancel",
            fg_color=config.COLORS['secondary'],
            hover_color=config.COLORS['secondary_hover'],
            text_color=config.COLORS['text'],
            height=45,
            command=dialog.destroy
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        def save_user():
            first_name = first_name_entry.get().strip()
            last_name = last_name_entry.get().strip()
            email = email_entry.get().strip().lower()
            role = role_var.get()
            org = org_entry.get().strip()
            password = password_entry.get()
            
            if not all([first_name, last_name, email, password]):
                show_error("Validation Error", "Please fill in all required fields")
                return
            
            # Check if email exists
            existing_user = self.db.get_user_by_email(email)
            if existing_user:
                show_error("Email Exists", "A user with this email already exists")
                return
            
            try:
                password_hash = hash_password(password)
                user_id = self.db.create_user(
                    first_name=first_name,
                    last_name=last_name,
                    email=email,
                    password=password_hash,
                    organization=org if org else None,
                    role=role
                )
                
                if user_id:
                    show_success("Success", f"User '{first_name} {last_name}' created successfully!")
                    dialog.destroy()
                    self.load_users()
                else:
                    show_error("Error", "Failed to create user")
            except Exception as e:
                show_error("Error", f"An error occurred: {str(e)}")
        
        ctk.CTkButton(
            button_frame,
            text="✓ Add User",
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            height=45,
            font=("Arial", 13, "bold"),
            command=save_user
        ).pack(side="left", fill="x", expand=True, padx=(10, 0))
    
    def edit_user(self, user):
        """Edit user"""
        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("Edit User")
        dialog.geometry("500x600")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (dialog.winfo_screenheight() // 2) - (600 // 2)
        dialog.geometry(f"500x600+{x}+{y}")
        
        # Form frame
        form_frame = ctk.CTkFrame(dialog, fg_color="white")
        form_frame.pack(fill="both", expand=True, padx=30, pady=30)
        
        ctk.CTkLabel(
            form_frame,
            text="Edit User",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(pady=(0, 25))
        
        # First Name
        ctk.CTkLabel(
            form_frame,
            text="First Name *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        first_name_entry = ctk.CTkEntry(form_frame, height=45)
        first_name_entry.insert(0, user['first_name'])
        first_name_entry.pack(fill="x", pady=(0, 15))
        
        # Last Name
        ctk.CTkLabel(
            form_frame,
            text="Last Name *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        last_name_entry = ctk.CTkEntry(form_frame, height=45)
        last_name_entry.insert(0, user['last_name'])
        last_name_entry.pack(fill="x", pady=(0, 15))
        
        # Role
        ctk.CTkLabel(
            form_frame,
            text="Role *",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        role_var = ctk.StringVar(value=user['role'])
        role_menu = ctk.CTkOptionMenu(
            form_frame,
            values=["Attendee", "Coordinator", "Admin"],
            variable=role_var,
            height=45
        )
        role_menu.pack(fill="x", pady=(0, 15))
        
        # Organization
        ctk.CTkLabel(
            form_frame,
            text="Organization",
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        org_entry = ctk.CTkEntry(form_frame, height=45)
        org_entry.insert(0, user.get('organization', ''))
        org_entry.pack(fill="x", pady=(0, 15))
        
        # Status
        status_var = ctk.BooleanVar(value=user.get('is_active', True))
        status_check = ctk.CTkCheckBox(
            form_frame,
            text="Active User",
            variable=status_var,
            font=("Arial", 13),
            text_color=config.COLORS['text']
        )
        status_check.pack(anchor="w", pady=(0, 20))
        
        # Buttons
        button_frame = ctk.CTkFrame(form_frame, fg_color="white")
        button_frame.pack(fill="x")
        
        ctk.CTkButton(
            button_frame,
            text="Cancel",
            fg_color=config.COLORS['secondary'],
            hover_color=config.COLORS['secondary_hover'],
            text_color=config.COLORS['text'],
            height=45,
            command=dialog.destroy
        ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        def update_user():
            try:
                self.db.update_user_profile_admin(
                    user['user_id'],
                    first_name=first_name_entry.get().strip(),
                    last_name=last_name_entry.get().strip(),
                    role=role_var.get(),
                    organization=org_entry.get().strip() if org_entry.get().strip() else None,
                    is_active=status_var.get()
                )
                show_success("Success", "User updated successfully!")
                dialog.destroy()
                self.load_users()
            except Exception as e:
                show_error("Error", f"Failed to update user: {str(e)}")
        
        ctk.CTkButton(
            button_frame,
            text="✓ Update User",
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            height=45,
            font=("Arial", 13, "bold"),
            command=update_user
        ).pack(side="left", fill="x", expand=True, padx=(10, 0))
    
    def delete_user(self, user):
        """Delete user"""
        if confirm_action(
            "Delete User",
            f"Are you sure you want to delete '{user['first_name']} {user['last_name']}'?\n\nThis will deactivate the user account."
        ):
            try:
                # Deactivate instead of delete to maintain referential integrity
                self.db.deactivate_user_profile(user['user_id'], is_active=False)
                show_success("Success", "User has been deactivated successfully!")
                self.load_users()
            except Exception as e:
                show_error("Error", f"Failed to delete user: {str(e)}")