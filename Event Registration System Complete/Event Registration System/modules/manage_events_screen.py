"""
Manage Events Screen Module - WITH FIXED TABLE ALIGNMENT
Event management for organizers
"""

import customtkinter as ctk
import config
from utils import session, format_date, show_error, show_success, confirm_action, get_initials
from db_connector import get_db_connection

class ManageEventsScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.events = []
        self.filter_status = "All"
        
        self.setup_ui()
        self.load_events()
    
    def setup_ui(self):
        """Setup manage events UI"""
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
        
        # Events container
        self.events_container = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="white",
            corner_radius=15
        )
        self.events_container.pack(fill="both", expand=True)
    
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
            text="Coordinator Portal",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Dashboard", self.app.show_coordinator_dashboard, "home"),
            ("📅 My Events", self.app.show_manage_events_screen, "events"),
            ("➕ Create Event", self.app.show_create_event_screen, "create"),
            ("📊 Reports", self.app.show_reports_screen, "reports"),
            ("👤 Profile", self.app.show_profile_screen, "profile"),
        ]
        
        for text, command, key in nav_buttons:
            active = key == "events"
            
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
            text="Manage Events 📅",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Create event button
        ctk.CTkButton(
            header_frame,
            text="+ Create Event",
            command=self.app.show_create_event_screen,
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            font=("Arial", 14, "bold"),
            height=45,
            width=160
        ).pack(side="right", padx=20)
    
    def create_filters(self, parent):
        """Create filter section"""
        filter_frame = ctk.CTkFrame(parent, fg_color="white", height=60)
        filter_frame.pack(fill="x", padx=20, pady=(0, 10))
        filter_frame.pack_propagate(False)
        
        # Filter label
        ctk.CTkLabel(
            filter_frame,
            text="Filter by Status:",
            font=("Arial", 12, "bold"),
            text_color="gray"
        ).pack(side="left", padx=(20, 10))
        
        # Filter buttons
        filters = ["All", "Published", "Draft", "Cancelled"]
        
        for filter_option in filters:
            btn = ctk.CTkButton(
                filter_frame,
                text=filter_option,
                command=lambda f=filter_option: self.apply_filter(f),
                fg_color=config.COLORS['primary'] if filter_option == self.filter_status else "white",
                hover_color=config.COLORS['primary_hover'],
                text_color="white" if filter_option == self.filter_status else "gray",
                border_width=1 if filter_option != self.filter_status else 0,
                border_color=config.COLORS['border'],
                font=("Arial", 11),
                width=90,
                height=35
            )
            btn.pack(side="left", padx=5)
    
    def apply_filter(self, status):
        """Apply status filter"""
        self.filter_status = status
        self.load_events()
    
    def load_events(self):
        """Load organizer's events"""
        try:
            user_id = session.get_user_id()
            
            # Get events by organizer
            if self.filter_status == "All":
                self.events = self.db.get_all_events(created_by=user_id)
            else:
                self.events = self.db.get_all_events(status=self.filter_status, created_by=user_id)
            
            self.display_events()
            
        except Exception as e:
            show_error("Error", f"Failed to load events: {str(e)}")
            self.events = []
            self.display_events()
    
    def display_events(self):
        """Display events with perfect alignment"""
        # Clear existing content
        for widget in self.events_container.winfo_children():
            widget.destroy()
        
        if not self.events:
            self.show_empty_state()
            return
        
        # Table title
        title_frame = ctk.CTkFrame(self.events_container, fg_color="white")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            title_frame,
            text=f"Total Events: {len(self.events)}",
            font=("Arial", 16, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left")
        
        # Define column widths
        col_widths = {
            'event': 260,
            'date': 140,
            'attendees': 110,
            'status': 110,
            'actions': 220
        }
        
        # Table header
        header_frame = ctk.CTkFrame(
            self.events_container,
            fg_color="#F3F4F6",
            height=50
        )
        header_frame.pack(fill="x", padx=20, pady=(10, 0))
        header_frame.pack_propagate(False)
        
        headers = [
            ("Event", col_widths['event']),
            ("Date", col_widths['date']),
            ("Attendees", col_widths['attendees']),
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
        
        # Event rows
        for i, event in enumerate(self.events):
            self.create_event_row(event, i, col_widths)
    
    def create_event_row(self, event, index, col_widths):
        """Create event row with perfect alignment"""
        row_frame = ctk.CTkFrame(
            self.events_container,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=65
        )
        row_frame.pack(fill="x", padx=20, pady=1)
        row_frame.pack_propagate(False)
        
        x_pos = 20
        
        # Event name
        event_title = event.get('title', 'N/A')
        if len(event_title) > 30:
            event_title = event_title[:27] + "..."
        
        event_label = ctk.CTkLabel(
            row_frame,
            text=event_title,
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['primary'],
            anchor="w",
            width=col_widths['event']
        )
        event_label.place(x=x_pos, y=22)
        x_pos += col_widths['event']
        
        # Date
        event_date = format_date(event.get('start_date'), 'display_short')
        date_label = ctk.CTkLabel(
            row_frame,
            text=event_date,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            width=col_widths['date']
        )
        date_label.place(x=x_pos, y=22)
        x_pos += col_widths['date']
        
        # Attendees
        registered = event.get('registered_count', 0)
        max_attendees = event.get('max_attendees', 0)
        attendees_text = f"{registered}/{max_attendees}"
        
        attendees_label = ctk.CTkLabel(
            row_frame,
            text=attendees_text,
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['info'],
            anchor="w",
            width=col_widths['attendees']
        )
        attendees_label.place(x=x_pos, y=22)
        x_pos += col_widths['attendees']
        
        # Status
        status = event.get('status', 'Draft')
        status_colors = {
            'Published': config.COLORS['success'],
            'Draft': config.COLORS['warning'],
            'Cancelled': config.COLORS['danger'],
            'Completed': config.COLORS['info']
        }
        
        status_label = ctk.CTkLabel(
            row_frame,
            text=status,
            fg_color=status_colors.get(status, config.COLORS['gray']),
            text_color="white",
            font=("Arial", 11, "bold"),
            width=90,
            height=30,
            corner_radius=6
        )
        status_label.place(x=x_pos, y=17)
        x_pos += col_widths['status']
        
        # Action buttons
        action_container = ctk.CTkFrame(row_frame, fg_color="transparent", width=col_widths['actions'])
        action_container.place(x=x_pos, y=13)
        
        # View button
        view_btn = ctk.CTkButton(
            action_container,
            text="View",
            command=lambda: self.view_event(event),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 10, "bold"),
            width=60,
            height=38
        )
        view_btn.pack(side="left", padx=(0, 4))
        
        # Attendees button
        attendees_btn = ctk.CTkButton(
            action_container,
            text="Attendees",
            command=lambda: self.view_attendees(event),
            fg_color=config.COLORS['info'],
            hover_color="#2563EB",
            font=("Arial", 10, "bold"),
            width=75,
            height=38
        )
        attendees_btn.pack(side="left", padx=(0, 4))
        
        # Delete button
        delete_btn = ctk.CTkButton(
            action_container,
            text="Delete",
            command=lambda: self.delete_event(event),
            fg_color=config.COLORS['danger'],
            hover_color="#DC2626",
            font=("Arial", 10, "bold"),
            width=60,
            height=38
        )
        delete_btn.pack(side="left")
    
    def show_empty_state(self):
        """Show empty state"""
        empty_frame = ctk.CTkFrame(self.events_container, fg_color="white")
        empty_frame.pack(fill="both", expand=True, padx=20, pady=60)
        
        ctk.CTkLabel(
            empty_frame,
            text="📅",
            font=("Arial", 64)
        ).pack(pady=(40, 20))
        
        ctk.CTkLabel(
            empty_frame,
            text="No events found",
            font=("Arial", 20, "bold"),
            text_color="gray"
        ).pack()
        
        ctk.CTkLabel(
            empty_frame,
            text="Create your first event to get started",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=(10, 30))
        
        ctk.CTkButton(
            empty_frame,
            text="Create Event",
            command=self.app.show_create_event_screen,
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            font=("Arial", 16, "bold"),
            height=50,
            width=200
        ).pack(pady=(0, 40))
    
    def view_event(self, event):
        """View event details"""
        event_id = event.get('event_id')
        if event_id:
            self.app.show_event_details_screen(event_id)
    
    def view_attendees(self, event):
        """View event attendees"""
        event_id = event.get('event_id')
        if event_id:
            self.app.show_view_attendees_screen(event_id)
    
    def delete_event(self, event):
        """Delete event"""
        if not confirm_action(
            "Delete Event",
            f"Are you sure you want to delete '{event.get('title')}'? This action cannot be undone."
        ):
            return
        
        try:
            event_id = event.get('event_id')
            self.db.delete_event(event_id)
            
            show_success("Event Deleted", "Event has been deleted successfully.")
            self.load_events()
            
        except Exception as e:
            show_error("Error", f"Failed to delete event: {str(e)}")