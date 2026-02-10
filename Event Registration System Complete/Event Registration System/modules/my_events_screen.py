import customtkinter as ctk
from datetime import datetime
import config
from utils import session, format_date, show_error, show_success, confirm_action
from db_connector import get_db_connection

class MyEventsScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.registrations = []
        
        self.setup_ui()
        self.load_registrations()
    
    def setup_ui(self):
        """Setup my events UI"""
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
        self.scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Registrations container
        self.registrations_container = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="white",
            corner_radius=15
        )
        self.registrations_container.pack(fill="both", expand=True)
    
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
            text="Attendee Portal",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Home", self.app.show_attendee_dashboard, "home"),
            ("📅 Events", self.app.show_event_list_screen, "events"),
            ("📋 Registrations", self.app.show_my_events_screen, "registrations"),
            ("👤 Profile", self.app.show_profile_screen, "profile"),
        ]
        
        for text, command, key in nav_buttons:
            active = key == "registrations"
            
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
            text="My Registrations 📋",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Browse events button
        ctk.CTkButton(
            header_frame,
            text="+ Browse Events",
            command=self.app.show_event_list_screen,
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 14, "bold"),
            height=40,
            width=160
        ).pack(side="right", padx=20)
    
    def load_registrations(self):
        """Load user's registrations"""
        try:
            user_id = session.get_user_id()
            self.registrations = self.db.get_user_registrations(user_id)
            
            self.display_registrations()
            
        except Exception as e:
            show_error("Error", f"Failed to load registrations: {str(e)}")
            self.registrations = []
            self.display_registrations()
    
    def display_registrations(self):
        """Display registrations with proper alignment"""
        # Clear existing content
        for widget in self.registrations_container.winfo_children():
            widget.destroy()
        
        if not self.registrations:
            self.show_empty_state()
            return
        
        # Table title
        title_frame = ctk.CTkFrame(self.registrations_container, fg_color="white")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            title_frame,
            text=f"Total Registrations: {len(self.registrations)}",
            font=("Arial", 16, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left")
        
        # Table header with fixed widths
        header_frame = ctk.CTkFrame(
            self.registrations_container,
            fg_color="#F3F4F6",
            height=50
        )
        header_frame.pack(fill="x", padx=20, pady=(10, 0))
        header_frame.pack_propagate(False)
        
        # Define column widths (in pixels)
        col_widths = {
            'event': 280,
            'date': 150,
            'location': 200,
            'status': 120,
            'actions': 180
        }
        
        # Create header labels with fixed widths
        headers = [
            ("Event", col_widths['event']),
            ("Date", col_widths['date']),
            ("Location", col_widths['location']),
            ("Status", col_widths['status']),
            ("Actions", col_widths['actions'])
        ]
        
        x_pos = 20  # Starting x position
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
        
        # Registration rows
        for i, registration in enumerate(self.registrations):
            self.create_registration_row(registration, i, col_widths)
    
    def create_registration_row(self, registration, index, col_widths):
        """Create registration row with proper alignment"""
        row_frame = ctk.CTkFrame(
            self.registrations_container,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=60
        )
        row_frame.pack(fill="x", padx=20, pady=1)
        row_frame.pack_propagate(False)
        
        x_pos = 20  # Starting x position
        
        # Event name
        event_title = registration.get('title', 'N/A')
        if len(event_title) > 32:
            event_title = event_title[:29] + "..."
        
        event_label = ctk.CTkLabel(
            row_frame,
            text=event_title,
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['primary'],
            anchor="w",
            width=col_widths['event']
        )
        event_label.place(x=x_pos, y=18)
        x_pos += col_widths['event']
        
        # Date
        event_date = format_date(registration.get('start_date'), 'display_short')
        date_label = ctk.CTkLabel(
            row_frame,
            text=event_date,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            width=col_widths['date']
        )
        date_label.place(x=x_pos, y=20)
        x_pos += col_widths['date']
        
        # Location
        location = registration.get('location', 'TBD')
        if len(location) > 22:
            location = location[:19] + "..."
        
        location_label = ctk.CTkLabel(
            row_frame,
            text=location,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            width=col_widths['location']
        )
        location_label.place(x=x_pos, y=20)
        x_pos += col_widths['location']
        
        # Status badge
        status = registration.get('status', 'Pending')
        status_colors = {
            'Confirmed': config.COLORS['success'],
            'Pending': config.COLORS['warning'],
            'Cancelled': config.COLORS['danger'],
            'Attended': config.COLORS['info']
        }
        
        status_label = ctk.CTkLabel(
            row_frame,
            text=status,
            fg_color=status_colors.get(status, config.COLORS['gray']),
            text_color="white",
            font=("Arial", 11, "bold"),
            width=100,
            height=30,
            corner_radius=6
        )
        status_label.place(x=x_pos, y=15)
        x_pos += col_widths['status']
        
        # Action buttons
        action_container = ctk.CTkFrame(row_frame, fg_color="transparent", width=col_widths['actions'])
        action_container.place(x=x_pos, y=12)
        
        # View button
        view_btn = ctk.CTkButton(
            action_container,
            text="View",
            command=lambda: self.view_event_details(registration),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 11, "bold"),
            width=70,
            height=35
        )
        view_btn.pack(side="left", padx=(0, 5))
        
        # Cancel button (only if not cancelled)
        if status != 'Cancelled':
            cancel_btn = ctk.CTkButton(
                action_container,
                text="Cancel",
                command=lambda: self.cancel_registration(registration),
                fg_color=config.COLORS['danger'],
                hover_color="#DC2626",
                font=("Arial", 11, "bold"),
                width=70,
                height=35
            )
            cancel_btn.pack(side="left")
    
    def show_empty_state(self):
        """Show empty state"""
        empty_frame = ctk.CTkFrame(
            self.registrations_container,
            fg_color="white"
        )
        empty_frame.pack(fill="both", expand=True, padx=20, pady=60)
        
        ctk.CTkLabel(
            empty_frame,
            text="📋",
            font=("Arial", 64)
        ).pack(pady=(40, 20))
        
        ctk.CTkLabel(
            empty_frame,
            text="No registrations yet",
            font=("Arial", 20, "bold"),
            text_color="gray"
        ).pack()
        
        ctk.CTkLabel(
            empty_frame,
            text="Start exploring events and register for activities you're interested in",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=(10, 30))
        
        ctk.CTkButton(
            empty_frame,
            text="Browse Events",
            command=self.app.show_event_list_screen,
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 16, "bold"),
            height=50,
            width=200
        ).pack(pady=(0, 40))
    
    def view_event_details(self, registration):
        """View event details"""
        event_id = registration.get('event_id')
        if event_id:
            self.app.show_event_details_screen(event_id)
    
    def cancel_registration(self, registration):
        """Cancel registration"""
        if not confirm_action(
            "Cancel Registration",
            f"Are you sure you want to cancel your registration for '{registration.get('title')}'?"
        ):
            return
        
        try:
            registration_id = registration.get('registration_id')
            
            # Update registration status to Cancelled
            self.db.update_registration_status(registration_id, 'Cancelled')
            
            show_success("Registration Cancelled", "Your registration has been cancelled successfully.")
            
            # Reload registrations
            self.load_registrations()
            
        except Exception as e:
            show_error("Error", f"Failed to cancel registration: {str(e)}")