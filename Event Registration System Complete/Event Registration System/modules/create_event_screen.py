"""
Create Event Screen Module - UPDATED WITH CONSISTENT SIDEBAR
Create new events with improved UI consistency
"""

import customtkinter as ctk
from datetime import datetime, timedelta
import config
from utils import session, show_success, show_error, validate_event_dates, get_initials
from db_connector import get_db_connection

class CreateEventScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.ticket_entries = []
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup create event screen"""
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
        
        # Event form
        self.create_event_form(scroll_frame)
    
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
            active = key == "create"
            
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
            text="Create New Event ➕",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Subtitle
        ctk.CTkLabel(
            header_frame,
            text="Fill in event details below",
            font=("Arial", 12),
            text_color="gray"
        ).pack(side="left", padx=(0, 20))
    
    def create_event_form(self, parent):
        """Create event form"""
        # Main form card
        form_card = ctk.CTkFrame(parent, fg_color="white", corner_radius=15)
        form_card.pack(fill="both", expand=True, pady=10)
        
        form = ctk.CTkFrame(form_card, fg_color="white")
        form.pack(fill="both", expand=True, padx=30, pady=30)
        
        # Event Name
        ctk.CTkLabel(
            form,
            text="Event Name *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.event_name_var = ctk.StringVar()
        ctk.CTkEntry(
            form,
            textvariable=self.event_name_var,
            height=45,
            placeholder_text="Enter event name"
        ).pack(fill="x", pady=(0, 15))
        
        # Description
        ctk.CTkLabel(
            form,
            text="Description *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.description_text = ctk.CTkTextbox(form, height=100)
        self.description_text.pack(fill="x", pady=(0, 15))
        
        # Two column layout for dates
        cols = ctk.CTkFrame(form, fg_color="white")
        cols.pack(fill="x", pady=(0, 15))
        
        left = ctk.CTkFrame(cols, fg_color="white")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right = ctk.CTkFrame(cols, fg_color="white")
        right.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Start Date
        ctk.CTkLabel(
            left,
            text="Start Date *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.start_date_var = ctk.StringVar(
            value=(datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
        )
        ctk.CTkEntry(
            left,
            textvariable=self.start_date_var,
            height=45,
            placeholder_text="YYYY-MM-DD"
        ).pack(fill="x", pady=(0, 15))
        
        # End Date
        ctk.CTkLabel(
            right,
            text="End Date *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.end_date_var = ctk.StringVar(
            value=(datetime.now() + timedelta(days=8)).strftime("%Y-%m-%d")
        )
        ctk.CTkEntry(
            right,
            textvariable=self.end_date_var,
            height=45,
            placeholder_text="YYYY-MM-DD"
        ).pack(fill="x", pady=(0, 15))
        
        # Location
        ctk.CTkLabel(
            form,
            text="Location *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.location_var = ctk.StringVar()
        ctk.CTkEntry(
            form,
            textvariable=self.location_var,
            height=45,
            placeholder_text="Enter event location"
        ).pack(fill="x", pady=(0, 15))
        
        # Capacity and Category
        cols2 = ctk.CTkFrame(form, fg_color="white")
        cols2.pack(fill="x", pady=(0, 15))
        
        left2 = ctk.CTkFrame(cols2, fg_color="white")
        left2.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right2 = ctk.CTkFrame(cols2, fg_color="white")
        right2.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Capacity
        ctk.CTkLabel(
            left2,
            text="Capacity *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.capacity_var = ctk.IntVar(value=100)
        ctk.CTkEntry(
            left2,
            textvariable=self.capacity_var,
            height=45,
            placeholder_text="Max attendees"
        ).pack(fill="x")
        
        # Category
        ctk.CTkLabel(
            right2,
            text="Category *",
            font=("Arial", 13, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(fill="x", pady=(0, 5))
        
        self.category_var = ctk.StringVar(value="Conference")
        ctk.CTkOptionMenu(
            right2,
            variable=self.category_var,
            values=config.EVENT_CATEGORIES,
            height=45
        ).pack(fill="x")
        
        # Action buttons
        btn_frame = ctk.CTkFrame(form, fg_color="white")
        btn_frame.pack(fill="x", pady=(20, 0))
        
        ctk.CTkButton(
            btn_frame,
            text="✓ Create Event",
            height=50,
            width=180,
            font=("Arial", 14, "bold"),
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            command=self.create_event
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="📄 Save as Draft",
            height=50,
            width=160,
            font=("Arial", 14),
            fg_color=config.COLORS['warning'],
            hover_color="#D97706",
            command=lambda: self.create_event(draft=True)
        ).pack(side="left")
    
    def create_event(self, draft=False):
        """Create event"""
        # Get form values
        name = self.event_name_var.get().strip()
        description = self.description_text.get("1.0", "end-1c").strip()
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()
        location = self.location_var.get().strip()
        capacity = self.capacity_var.get()
        category = self.category_var.get()
        
        # Validation
        if not all([name, description, start_date, end_date, location]):
            show_error("Validation Error", "Please fill in all required fields")
            return
        
        valid, msg = validate_event_dates(start_date, end_date)
        if not valid:
            show_error("Invalid Dates", msg)
            return
        
        try:
            status = 'Draft' if draft else 'Published'
            
            # Create event
            event_id = self.db.create_event(
                event_name=name,
                description=description,
                category=category,
                location=location,
                start_date=start_date,
                end_date=end_date,
                capacity=capacity,
                created_by=session.get_user_id(),
                status=status
            )
            
            if event_id:
                status_text = "drafted" if draft else "created"
                show_success(
                    "Success",
                    f"Event '{name}' has been {status_text} successfully!"
                )
                self.app.show_manage_events_screen()
            else:
                show_error("Creation Failed", "Could not create event")
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")