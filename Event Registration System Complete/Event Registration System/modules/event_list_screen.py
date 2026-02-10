"""
Event List Screen Module
Browse and search available events for attendees
"""

import customtkinter as ctk
from datetime import datetime
import config
from utils import session, format_date, show_error
from db_connector import get_db_connection

class EventListScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.events = []
        self.filtered_events = []
        
        self.setup_ui()
        self.load_events()
    
    def setup_ui(self):
        """Setup event list UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color=config.COLORS['light'])
        main_frame.pack(fill="both", expand=True)
        
        # Sidebar
        self.create_sidebar(main_frame)
        
        # Content area
        content_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS['light'])
        content_frame.pack(side="right", fill="both", expand=True)
        
        # Header with search
        self.create_header(content_frame)
        
        # Scrollable content
        self.scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Events container
        self.events_container = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=config.COLORS['light']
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
            active = key == "events"  # Events is active
            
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
        """Create header with search"""
        header_frame = ctk.CTkFrame(parent, fg_color="white", height=100)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Title
        ctk.CTkLabel(
            header_frame,
            text="Browse Events 🎉",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=(20, 10))
        
        # Search bar
        search_frame = ctk.CTkFrame(header_frame, fg_color="white")
        search_frame.pack(side="right", padx=20, pady=20)
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search events...",
            width=300,
            height=40,
            font=("Arial", 14)
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_events())
        
        ctk.CTkButton(
            search_frame,
            text="🔍 Search",
            command=self.filter_events,
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            width=100,
            height=40,
            font=("Arial", 14)
        ).pack(side="left")
    
    def load_events(self):
        """Load available events"""
        try:
            # Get all published events
            self.events = self.db.get_all_events(status='Published')
            self.filtered_events = self.events
            
            self.display_events()
            
        except Exception as e:
            show_error("Error", f"Failed to load events: {str(e)}")
            self.events = []
            self.filtered_events = []
            self.display_events()
    
    def filter_events(self):
        """Filter events based on search"""
        search_term = self.search_entry.get().lower()
        
        if not search_term:
            self.filtered_events = self.events
        else:
            self.filtered_events = [
                event for event in self.events
                if search_term in event.get('title', '').lower() or
                   search_term in event.get('category', '').lower() or
                   search_term in event.get('location', '').lower()
            ]
        
        self.display_events()
    
    def display_events(self):
        """Display filtered events"""
        # Clear existing events
        for widget in self.events_container.winfo_children():
            widget.destroy()
        
        if not self.filtered_events:
            # Empty state
            self.show_empty_state()
            return
        
        # Display events in grid (2 columns)
        for i, event in enumerate(self.filtered_events):
            row = i // 2
            col = i % 2
            self.create_event_card(self.events_container, event, row, col)
    
    def show_empty_state(self):
        """Show empty state when no events"""
        empty_frame = ctk.CTkFrame(
            self.events_container,
            fg_color="white",
            corner_radius=15
        )
        empty_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            empty_frame,
            text="🔍",
            font=("Arial", 64)
        ).pack(pady=(60, 20))
        
        ctk.CTkLabel(
            empty_frame,
            text="No events found",
            font=("Arial", 20, "bold"),
            text_color="gray"
        ).pack()
        
        ctk.CTkLabel(
            empty_frame,
            text="Try adjusting your search or check back later",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=(10, 60))
    
    def create_event_card(self, parent, event, row, col):
        """Create event card"""
        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=15
        )
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        parent.columnconfigure(col, weight=1)
        
        # Event title
        title = event.get('title', 'Untitled Event')
        ctk.CTkLabel(
            card,
            text=title if len(title) <= 40 else title[:37] + "...",
            font=("Arial", 18, "bold"),
            text_color=config.COLORS['primary'],
            anchor="w"
        ).pack(fill="x", padx=20, pady=(20, 10))
        
        # Event details
        details_frame = ctk.CTkFrame(card, fg_color="white")
        details_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Date
        start_date = format_date(event.get('start_date'), 'display_short')
        self.create_detail_row(details_frame, "📅", f"Date: {start_date}")
        
        # Location
        location = event.get('location', 'TBD')
        if len(location) > 35:
            location = location[:32] + "..."
        self.create_detail_row(details_frame, "📍", location)
        
        # Category
        category = event.get('category', 'General')
        self.create_detail_row(details_frame, "🏷️", category)
        
        # Capacity
        registered = event.get('registered_count', 0)
        max_attendees = event.get('max_attendees', 100)
        capacity_text = f"{registered}/{max_attendees} registered"
        self.create_detail_row(details_frame, "👥", capacity_text)
        
        # Action buttons
        button_frame = ctk.CTkFrame(card, fg_color="white")
        button_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        # View Details button
        ctk.CTkButton(
            button_frame,
            text="View Details",
            command=lambda e=event: self.view_event_details(e),
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 13, "bold"),
            height=40
        ).pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        # Quick Register button
        ctk.CTkButton(
            button_frame,
            text="Register",
            command=lambda e=event: self.quick_register(e),
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            font=("Arial", 13, "bold"),
            height=40,
            width=100
        ).pack(side="right")
    
    def create_detail_row(self, parent, icon, text):
        """Create detail row with icon"""
        row = ctk.CTkFrame(parent, fg_color="white")
        row.pack(fill="x", pady=3)
        
        ctk.CTkLabel(
            row,
            text=f"{icon} {text}",
            font=("Arial", 12),
            text_color="gray",
            anchor="w"
        ).pack(side="left")
    
    def view_event_details(self, event):
        """Navigate to event details"""
        self.app.show_event_details_screen(event.get('event_id'))
    
    def quick_register(self, event):
        """Quick register for event"""
        try:
            user_id = session.get_user_id()
            event_id = event.get('event_id')
            
            # Check if already registered
            existing = self.db.get_registration(user_id, event_id)
            if existing:
                show_error("Already Registered", "You are already registered for this event!")
                return
            
            # Check capacity
            registered = event.get('registered_count', 0)
            max_attendees = event.get('max_attendees', 100)
            if registered >= max_attendees:
                show_error("Event Full", "This event has reached maximum capacity!")
                return
            
            # Create registration
            self.db.create_registration(user_id, event_id)
            
            from utils import show_success
            show_success("Success", "Successfully registered for the event!")
            
            # Refresh events
            self.load_events()
            
        except Exception as e:
            show_error("Registration Failed", f"Failed to register: {str(e)}")