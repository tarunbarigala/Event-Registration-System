"""
Admin Dashboard Module - WITH CONSISTENT DESIGN & TABLE ALIGNMENT
Main dashboard for administrators
"""

import customtkinter as ctk
from datetime import datetime
import config
from utils import session, get_initials, format_date
from db_connector import get_db_connection

class AdminDashboard:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Setup dashboard UI"""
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
        
        # Stats section
        self.stats_frame = ctk.CTkFrame(self.scroll_frame, fg_color=config.COLORS['light'])
        self.stats_frame.pack(fill="x", pady=(0, 20))
        
        # Recent activity section
        self.activity_frame = ctk.CTkFrame(
            self.scroll_frame,
            fg_color="white",
            corner_radius=15
        )
        self.activity_frame.pack(fill="both", expand=True)
    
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
        
        # User info section
        user_frame = ctk.CTkFrame(
            sidebar,
            fg_color=config.COLORS['sidebar_hover'],
            corner_radius=10
        )
        user_frame.pack(fill="x", padx=15, pady=(0, 20))
        
        # User avatar
        initials = get_initials(
            self.current_user.get('first_name', ''),
            self.current_user.get('last_name', '')
        )
        
        avatar = ctk.CTkLabel(
            user_frame,
            text=initials,
            font=("Arial", 18, "bold"),
            text_color="white",
            fg_color=config.COLORS['primary'],
            width=50,
            height=50,
            corner_radius=25
        )
        avatar.pack(pady=15)
        
        # User name
        user_name = f"{self.current_user.get('first_name', '')} {self.current_user.get('last_name', '')}"
        ctk.CTkLabel(
            user_frame,
            text=user_name,
            font=("Arial", 14, "bold"),
            text_color="white"
        ).pack()
        
        ctk.CTkLabel(
            user_frame,
            text=self.current_user.get('email', ''),
            font=("Arial", 10),
            text_color="gray"
        ).pack(pady=(0, 15))
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Dashboard", self.app.show_admin_dashboard, "home"),
            ("👥 Manage Users", self.app.show_manage_users_screen, "users"),
            ("📊 Reports", self.app.show_admin_reports_screen, "reports"),
            ("👤 Profile", self.app.show_profile_screen, "profile"),
        ]
        
        for text, command, key in nav_buttons:
            active = key == "home"
            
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
        
        # Welcome message
        welcome_text = f"Welcome back, {self.current_user.get('first_name', 'Admin')}! 👋"
        ctk.CTkLabel(
            header_frame,
            text=welcome_text,
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Date
        today = datetime.now().strftime("%B %d, %Y")
        ctk.CTkLabel(
            header_frame,
            text=today,
            font=("Arial", 12),
            text_color="gray"
        ).pack(side="right", padx=20)
    
    def load_data(self):
        """Load dashboard data"""
        try:
            # Get system statistics
            stats = self.db.get_admin_stats()
            
            # Create stats cards
            self.create_stats_cards(stats)
            
            # Get recent events for activity
            recent_events = self.db.get_all_events()
            recent_events = recent_events[:5] if recent_events else []
            
            # Create activity table
            self.create_activity_table(recent_events)
            
        except Exception as e:
            print(f"Error loading dashboard data: {e}")
            self.create_stats_cards({
                'total_events': 0,
                'total_users': 0,
                'total_registrations': 0,
                'active_events': 0
            })
            self.create_activity_table([])
    
    def create_stats_cards(self, stats):
        """Create statistics cards"""
        # Clear existing stats
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        
        cards_data = [
            {
                'title': 'Total Events',
                'value': str(stats.get('total_events', 0)),
                'icon': '📅',
                'color': config.COLORS['primary']
            },
            {
                'title': 'Total Users',
                'value': str(stats.get('total_users', 0)),
                'icon': '👥',
                'color': config.COLORS['info']
            },
            {
                'title': 'Total Registrations',
                'value': str(stats.get('total_registrations', 0)),
                'icon': '🎫',
                'color': config.COLORS['success']
            },
            {
                'title': 'Active Events',
                'value': str(stats.get('active_events', 0)),
                'icon': '✅',
                'color': config.COLORS['warning']
            }
        ]
        
        for i, card_data in enumerate(cards_data):
            self.create_stat_card(self.stats_frame, card_data, i)
    
    def create_stat_card(self, parent, data, column):
        """Create individual stat card"""
        card = ctk.CTkFrame(
            parent,
            fg_color="white",
            corner_radius=15
        )
        card.grid(row=0, column=column, padx=10, sticky="ew")
        parent.columnconfigure(column, weight=1)
        
        # Icon and title row
        top_frame = ctk.CTkFrame(card, fg_color="white")
        top_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        # Icon
        icon_label = ctk.CTkLabel(
            top_frame,
            text=data['icon'],
            font=("Arial", 30),
            fg_color=data['color'],
            width=60,
            height=60,
            corner_radius=30
        )
        icon_label.pack(side="left")
        
        # Title
        ctk.CTkLabel(
            top_frame,
            text=data['title'],
            font=("Arial", 12),
            text_color="gray",
            anchor="w"
        ).pack(side="left", padx=15, fill="x", expand=True)
        
        # Value
        ctk.CTkLabel(
            card,
            text=data['value'],
            font=("Arial", 36, "bold"),
            text_color=config.COLORS['primary']
        ).pack(padx=20, pady=(0, 20))
    
    def create_activity_table(self, events):
        """Create recent activity table with perfect alignment"""
        # Clear existing content
        for widget in self.activity_frame.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = ctk.CTkFrame(self.activity_frame, fg_color="white")
        title_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            title_frame,
            text="Recent Events Activity",
            font=("Arial", 20, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left")
        
        # View all button
        # ctk.CTkButton(
        #     title_frame,
        #     text="View All →",
        #     command=self.app.show_manage_events_screen,
        #     fg_color=config.COLORS['primary'],
        #     hover_color=config.COLORS['primary_hover'],
        #     font=("Arial", 12),
        #     width=120,
        #     height=35
        # ).pack(side="right")
        
        if not events:
            # Empty state
            empty_frame = ctk.CTkFrame(self.activity_frame, fg_color="white")
            empty_frame.pack(fill="both", expand=True, padx=20, pady=40)
            
            ctk.CTkLabel(
                empty_frame,
                text="📅",
                font=("Arial", 48)
            ).pack(pady=(20, 10))
            
            ctk.CTkLabel(
                empty_frame,
                text="No events yet",
                font=("Arial", 16, "bold"),
                text_color="gray"
            ).pack()
            
            ctk.CTkLabel(
                empty_frame,
                text="Events will appear here once created",
                font=("Arial", 12),
                text_color="gray"
            ).pack(pady=(5, 20))
        else:
            # Define column widths
            col_widths = {
                'event': 280,
                'organizer': 180,
                'date': 140,
                'attendees': 110,
                'status': 110
            }
            
            # Table header
            header_frame = ctk.CTkFrame(
                self.activity_frame,
                fg_color="#F3F4F6",
                height=50
            )
            header_frame.pack(fill="x", padx=20, pady=(10, 0))
            header_frame.pack_propagate(False)
            
            headers = [
                ("Event", col_widths['event']),
                ("Organizer", col_widths['organizer']),
                ("Date", col_widths['date']),
                ("Attendees", col_widths['attendees']),
                ("Status", col_widths['status'])
            ]
            
            x_pos = 20
            for header_text, width in headers:
                label = ctk.CTkLabel(
                    header_frame,
                    text=header_text,
                    font=("Arial", 11, "bold"),
                    text_color="gray",
                    anchor="w",
                    width=width
                )
                label.place(x=x_pos, y=15)
                x_pos += width
            
            # Event rows
            for i, event in enumerate(events):
                self.create_event_row(event, i, col_widths)
    
    def create_event_row(self, event, index, col_widths):
        """Create event row with perfect alignment"""
        row_frame = ctk.CTkFrame(
            self.activity_frame,
            fg_color="white" if index % 2 == 0 else "#FAFAFA",
            height=60
        )
        row_frame.pack(fill="x", padx=20, pady=1)
        row_frame.pack_propagate(False)
        
        x_pos = 20
        
        # Event name
        event_title = event.get('title', 'N/A')
        if len(event_title) > 32:
            event_title = event_title[:29] + "..."
        
        event_label = ctk.CTkLabel(
            row_frame,
            text=event_title,
            font=("Arial", 12, "bold"),
            text_color=config.COLORS['primary'],
            anchor="w",
            width=col_widths['event']
        )
        event_label.place(x=x_pos, y=20)
        x_pos += col_widths['event']
        
        # Organizer
        organizer = f"{event.get('first_name', '')} {event.get('last_name', '')}"
        if len(organizer) > 20:
            organizer = organizer[:17] + "..."
        
        organizer_label = ctk.CTkLabel(
            row_frame,
            text=organizer,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            width=col_widths['organizer']
        )
        organizer_label.place(x=x_pos, y=20)
        x_pos += col_widths['organizer']
        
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
        date_label.place(x=x_pos, y=20)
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
        attendees_label.place(x=x_pos, y=20)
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
        status_label.place(x=x_pos, y=15)