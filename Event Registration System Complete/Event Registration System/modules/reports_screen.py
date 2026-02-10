"""
Reports Screen Module - UPDATED WITH CONSISTENT SIDEBAR
Coordinator screen for generating event reports
"""

import customtkinter as ctk
from datetime import datetime
import config
from utils import session, show_error, show_success, format_date, export_to_csv, format_currency, get_initials
from db_connector import get_db_connection

class ReportsScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup reports UI"""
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
        
        # Report options
        self.create_report_options(scroll_frame)
    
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
            active = key == "reports"
            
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
            text="Event Reports 📊",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Subtitle
        ctk.CTkLabel(
            header_frame,
            text="Generate and download event reports",
            font=("Arial", 12),
            text_color="gray"
        ).pack(side="left", padx=(0, 20))
    
    def create_report_options(self, parent):
        """Create report generation options"""
        # My Events Report
        self.create_report_card(
            parent,
            "📅 My Events Report",
            "Generate comprehensive report of all your events including status, dates, and capacity",
            self.generate_my_events_report,
            config.COLORS['primary']
        )
        
        # Event Registrations Report
        self.create_report_card(
            parent,
            "📋 Event Registrations Report",
            "Generate detailed report of all registrations across your events with attendee information",
            self.generate_registrations_report,
            config.COLORS['info']
        )
        
        # Event Revenue Report
        self.create_report_card(
            parent,
            "💰 Revenue Report",
            "Generate financial report showing revenue breakdown and total earnings from your events",
            self.generate_revenue_report,
            config.COLORS['success']
        )
    
    def create_report_card(self, parent, title, description, command, color):
        """Create a report card"""
        card = ctk.CTkFrame(parent, fg_color="white", corner_radius=15)
        card.pack(fill="x", pady=10)
        
        content = ctk.CTkFrame(card, fg_color="white")
        content.pack(fill="both", expand=True, padx=30, pady=25)
        
        # Icon and title row
        top_row = ctk.CTkFrame(content, fg_color="white")
        top_row.pack(fill="x", pady=(0, 10))
        
        # Icon
        icon_text = title.split()[0]  # Get emoji
        icon_label = ctk.CTkLabel(
            top_row,
            text=icon_text,
            font=("Arial", 28),
            fg_color=color,
            width=55,
            height=55,
            corner_radius=10
        )
        icon_label.pack(side="left", padx=(0, 15))
        
        # Title
        ctk.CTkLabel(
            top_row,
            text=title,
            font=("Arial", 18, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(side="left", fill="x", expand=True)
        
        # Description
        ctk.CTkLabel(
            content,
            text=description,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            wraplength=700
        ).pack(fill="x", pady=(0, 15))
        
        # Generate button
        ctk.CTkButton(
            content,
            text="📥 Generate & Download CSV",
            fg_color=color,
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 13, "bold"),
            height=42,
            width=220,
            command=command
        ).pack(anchor="w")
    
    def generate_my_events_report(self):
        """Generate my events report"""
        try:
            user_id = session.get_user_id()
            events = self.db.get_all_events(created_by=user_id)
            
            if not events:
                show_error("No Data", "No events found to generate report")
                return
            
            headers = ['Event ID', 'Event Name', 'Status', 'Category', 'Start Date',
                      'End Date', 'Location', 'Capacity', 'Registered', 'Created At']
            
            data = []
            for event in events:
                data.append({
                    'Event ID': event.get('event_id'),
                    'Event Name': event.get('event_name'),
                    'Status': event.get('status'),
                    'Category': event.get('category'),
                    'Start Date': format_date(event.get('start_date'), 'display'),
                    'End Date': format_date(event.get('end_date'), 'display'),
                    'Location': event.get('location'),
                    'Capacity': event.get('capacity'),
                    'Registered': event.get('registered_count', 0),
                    'Created At': format_date(event.get('created_at'), 'display_datetime')
                })
            
            filename = f"coordinator_my_events_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            success, result = export_to_csv(data, filename, headers)
            
            if success:
                show_success(
                    "Report Generated",
                    f"Report generated successfully!\n\nTotal Events: {len(events)}\nSaved to: {result}"
                )
            else:
                show_error("Error", f"Failed to generate report: {result}")
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")
    
    def generate_registrations_report(self):
        """Generate registrations report"""
        try:
            user_id = session.get_user_id()
            events = self.db.get_all_events(created_by=user_id)
            
            if not events:
                show_error("No Data", "No events found")
                return
            
            headers = ['Registration ID', 'Event Name', 'Attendee Name', 'Email',
                      'Phone', 'Registration Status', 'Registration Date']
            
            data = []
            for event in events:
                registrations = self.db.get_registrations_by_event(event.get('event_id'))
                
                if registrations:
                    for reg in registrations:
                        data.append({
                            'Registration ID': reg.get('registration_id'),
                            'Event Name': event.get('event_name'),
                            'Attendee Name': f"{reg.get('first_name', '')} {reg.get('last_name', '')}",
                            'Email': reg.get('email'),
                            'Phone': reg.get('phone', 'N/A'),
                            'Registration Status': reg.get('status', 'Confirmed'),
                            'Registration Date': format_date(reg.get('registered_at'), 'display_datetime')
                        })
            
            if not data:
                show_error("No Data", "No registrations found for your events")
                return
            
            filename = f"coordinator_event_registrations_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            success, result = export_to_csv(data, filename, headers)
            
            if success:
                show_success(
                    "Report Generated",
                    f"Report generated successfully!\n\nTotal Registrations: {len(data)}\nSaved to: {result}"
                )
            else:
                show_error("Error", f"Failed to generate report: {result}")
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")
    
    def generate_revenue_report(self):
        """Generate revenue report"""
        try:
            user_id = session.get_user_id()
            events = self.db.get_all_events(created_by=user_id)
            
            if not events:
                show_error("No Data", "No events found")
                return
            
            headers = ['Event ID', 'Event Name', 'Total Registrations',
                      'Confirmed Registrations', 'Total Revenue', 'Average Ticket Price', 'Status']
            
            data = []
            total_revenue = 0
            total_confirmed = 0
            
            for event in events:
                registrations = self.db.get_registrations_by_event(event.get('event_id'))
                
                if registrations:
                    confirmed_regs = [r for r in registrations if r.get('status') == 'Confirmed']
                    event_revenue = sum(float(r.get('total_amount', 0)) for r in confirmed_regs)
                    avg_price = event_revenue / len(confirmed_regs) if confirmed_regs else 0
                    
                    data.append({
                        'Event ID': event.get('event_id'),
                        'Event Name': event.get('event_name'),
                        'Total Registrations': len(registrations),
                        'Confirmed Registrations': len(confirmed_regs),
                        'Total Revenue': format_currency(event_revenue),
                        'Average Ticket Price': format_currency(avg_price),
                        'Status': event.get('status')
                    })
                    
                    total_revenue += event_revenue
                    total_confirmed += len(confirmed_regs)
            
            if not data:
                show_error("No Data", "No revenue data found for your events")
                return
            
            # Add summary row
            data.append({
                'Event ID': '',
                'Event Name': '═══ TOTAL ═══',
                'Total Registrations': '',
                'Confirmed Registrations': total_confirmed,
                'Total Revenue': format_currency(total_revenue),
                'Average Ticket Price': '',
                'Status': ''
            })
            
            filename = f"coordinator_event_revenue_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            success, result = export_to_csv(data, filename, headers)
            
            if success:
                show_success(
                    "Report Generated",
                    f"Report generated successfully!\n\nTotal Revenue: {format_currency(total_revenue)}\nConfirmed Registrations: {total_confirmed}\nSaved to: {result}"
                )
            else:
                show_error("Error", f"Failed to generate report: {result}")
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")