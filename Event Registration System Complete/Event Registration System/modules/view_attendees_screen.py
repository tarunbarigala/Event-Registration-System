"""
View Attendees Screen Module - WITH FIXED TABLE ALIGNMENT
View and manage event attendees
"""

import customtkinter as ctk
import config
from utils import session, format_date, show_error, show_success, get_initials
from db_connector import get_db_connection

class ViewAttendeesScreen:
    def __init__(self, parent, app, event_id):
        self.parent = parent
        self.app = app
        self.event_id = event_id
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.event = None
        self.attendees = []
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Setup view attendees UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color=config.COLORS['light'])
        main_frame.pack(fill="both", expand=True)
        
        # Sidebar
        self.create_sidebar(main_frame)
        
        # Content area
        content_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS['light'])
        content_frame.pack(side="right", fill="both", expand=True)
        
        # Header
        self.header_frame = ctk.CTkFrame(content_frame, fg_color="white", height=100)
        self.header_frame.pack(fill="x", padx=20, pady=20)
        self.header_frame.pack_propagate(False)
        
        # Scrollable content
        self.scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Attendees container
        self.attendees_container = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="white",
            corner_radius=15
        )
        self.attendees_container.pack(fill="both", expand=True)
    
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
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                fg_color=config.COLORS['sidebar_bg'],
                hover_color=config.COLORS['sidebar_hover'],
                text_color="white",
                font=("Arial", 14),
                anchor="w",
                height=45
            )
            btn.pack(fill="x", padx=15, pady=5)
        
        # Back button
        ctk.CTkButton(
            sidebar,
            text="← Back to Events",
            command=self.app.show_manage_events_screen,
            fg_color=config.COLORS['info'],
            hover_color="#2563EB",
            text_color="white",
            font=("Arial", 14, "bold"),
            anchor="w",
            height=45
        ).pack(fill="x", padx=15, pady=(20, 10))
        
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
    
    def load_data(self):
        """Load event and attendees data"""
        try:
            # Get event details
            self.event = self.db.get_event_by_id(self.event_id)
            
            if not self.event:
                show_error("Error", "Event not found")
                self.app.show_manage_events_screen()
                return
            
            # Update header
            self.update_header()
            
            # Get attendees
            self.attendees = self.db.get_registrations_by_event(self.event_id)
            
            # Display attendees
            self.display_attendees()
            
        except Exception as e:
            show_error("Error", f"Failed to load attendees: {str(e)}")
            self.attendees = []
            self.display_attendees()
    
    def update_header(self):
        """Update header with event info"""
        # Clear header
        for widget in self.header_frame.winfo_children():
            widget.destroy()
        
        # Event info container
        info_frame = ctk.CTkFrame(self.header_frame, fg_color="white")
        info_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Event title
        event_title = self.event.get('title', 'Event')
        if len(event_title) > 40:
            event_title = event_title[:37] + "..."
        
        ctk.CTkLabel(
            info_frame,
            text=f"Attendees: {event_title}",
            font=("Arial", 20, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left")
        
        # Attendee count
        registered = self.event.get('registered_count', 0)
        max_attendees = self.event.get('max_attendees', 0)
        
        ctk.CTkLabel(
            info_frame,
            text=f"{registered}/{max_attendees} registered",
            font=("Arial", 14, "bold"),
            text_color=config.COLORS['info']
        ).pack(side="right", padx=20)
    
    def display_attendees(self):
        """Display attendees with perfect alignment"""
        # Clear existing content
        for widget in self.attendees_container.winfo_children():
            widget.destroy()
        
        if not self.attendees:
            self.show_empty_state()
            return
        
        # Table title
        title_frame = ctk.CTkFrame(self.attendees_container, fg_color="white")
        title_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            title_frame,
            text=f"Total Attendees: {len(self.attendees)}",
            font=("Arial", 16, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left")
        
        # Export button (placeholder)
        ctk.CTkButton(
            title_frame,
            text="📥 Export CSV",
            command=self.export_attendees,
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            font=("Arial", 12),
            width=130,
            height=35
        ).pack(side="right")
        
        # Define column widths
        col_widths = {
            'name': 200,
            'email': 240,
            'phone': 140,
            'registered': 160,
            'status': 120
        }
        
        # Table header
        header_frame = ctk.CTkFrame(
            self.attendees_container,
            fg_color="#F3F4F6",
            height=50
        )
        header_frame.pack(fill="x", padx=20, pady=(10, 0))
        header_frame.pack_propagate(False)
        
        headers = [
            ("Name", col_widths['name']),
            ("Email", col_widths['email']),
            ("Phone", col_widths['phone']),
            ("Registered", col_widths['registered']),
            ("Status", col_widths['status'])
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
        
        # Attendee rows
        for i, attendee in enumerate(self.attendees):
            self.create_attendee_row(attendee, i, col_widths)
    
    def create_attendee_row(self, attendee, index, col_widths):
        """Create attendee row with perfect alignment"""
        row_frame = ctk.CTkFrame(
            self.attendees_container,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=60
        )
        row_frame.pack(fill="x", padx=20, pady=1)
        row_frame.pack_propagate(False)
        
        x_pos = 20
        
        # Name
        full_name = f"{attendee.get('first_name', '')} {attendee.get('last_name', '')}"
        if len(full_name) > 22:
            full_name = full_name[:19] + "..."
        
        name_label = ctk.CTkLabel(
            row_frame,
            text=full_name,
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['text'],
            anchor="w",
            width=col_widths['name']
        )
        name_label.place(x=x_pos, y=20)
        x_pos += col_widths['name']
        
        # Email
        email = attendee.get('email', 'N/A')
        if len(email) > 28:
            email = email[:25] + "..."
        
        email_label = ctk.CTkLabel(
            row_frame,
            text=email,
            font=("Arial", 11),
            text_color="gray",
            anchor="w",
            width=col_widths['email']
        )
        email_label.place(x=x_pos, y=20)
        x_pos += col_widths['email']
        
        # Phone
        phone = attendee.get('phone', 'N/A')
        phone_label = ctk.CTkLabel(
            row_frame,
            text=phone,
            font=("Arial", 11),
            text_color="gray",
            anchor="w",
            width=col_widths['phone']
        )
        phone_label.place(x=x_pos, y=20)
        x_pos += col_widths['phone']
        
        # Registration date
        registered_date = format_date(attendee.get('registered_at'), 'display_with_time')
        registered_label = ctk.CTkLabel(
            row_frame,
            text=registered_date,
            font=("Arial", 11),
            text_color="gray",
            anchor="w",
            width=col_widths['registered']
        )
        registered_label.place(x=x_pos, y=20)
        x_pos += col_widths['registered']
        
        # Status badge
        status = attendee.get('status', 'Confirmed')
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
    
    def show_empty_state(self):
        """Show empty state"""
        empty_frame = ctk.CTkFrame(self.attendees_container, fg_color="white")
        empty_frame.pack(fill="both", expand=True, padx=20, pady=60)
        
        ctk.CTkLabel(
            empty_frame,
            text="👥",
            font=("Arial", 64)
        ).pack(pady=(40, 20))
        
        ctk.CTkLabel(
            empty_frame,
            text="No attendees yet",
            font=("Arial", 20, "bold"),
            text_color="gray"
        ).pack()
        
        ctk.CTkLabel(
            empty_frame,
            text="Registrations will appear here once users sign up",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=(10, 40))
    
    def export_attendees(self):
        """Export attendees to CSV (placeholder)"""
        show_success("Export", "Attendees exported successfully! (Feature coming soon)")