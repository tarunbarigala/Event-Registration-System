"""
Event Details Screen Module
View event details and register
"""

import customtkinter as ctk
from datetime import datetime
import config
from utils import session, format_date, get_initials, show_success, show_error, format_currency
from db_connector import get_db_connection

class EventDetailsScreen:
    def __init__(self, parent, app, event_id):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        self.event_id = event_id
        self.event = None
        self.ticket_types = []
        
        self.setup_ui()
        self.load_event_details()
    
    def setup_ui(self):
        """Setup event details screen UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color=config.COLORS['light'])
        main_frame.pack(fill="both", expand=True)
        
        # Sidebar
        self.create_sidebar(main_frame)
        
        # Content area
        content_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS['light'])
        content_frame.pack(side="right", fill="both", expand=True)
        
        # Header with back button
        self.create_header(content_frame)
        
        # Scrollable content
        self.scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Event details container
        self.details_container = ctk.CTkFrame(self.scroll_frame, fg_color=config.COLORS['light'])
        self.details_container.pack(fill="both", expand=True)
    
    def create_sidebar(self, parent):
        """Create sidebar"""
        sidebar = ctk.CTkFrame(parent, fg_color=config.COLORS['sidebar_bg'], width=250)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Logo
        logo_frame = ctk.CTkFrame(sidebar, fg_color="white", width=50, height=50, corner_radius=10)
        logo_frame.pack(pady=30, padx=20)
        ctk.CTkLabel(logo_frame, text="📅", font=("Arial", 24)).place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(
            sidebar,
            text=config.APP_SETTINGS['app_name'],
            font=("Arial", 18, "bold"),
            text_color="white"
        ).pack(pady=(0, 5))
        
        ctk.CTkLabel(
            sidebar,
            text="Event Details",
            font=("Arial", 12),
            text_color="#C4B5FD"
        ).pack(pady=(0, 30))
        
        # Back to events button
        ctk.CTkButton(
            sidebar,
            text="← Back to Events",
            fg_color="white",
            text_color=config.COLORS['sidebar_bg'],
            hover_color="#E5E7EB",
            font=("Arial", 14, "bold"),
            anchor="w",
            height=45,
            corner_radius=8,
            command=self.app.show_event_list_screen
        ).pack(fill="x", padx=15, pady=5)
        
        # Logout
        ctk.CTkButton(
            sidebar,
            text="➜  Logout",
            fg_color=config.COLORS['light'],
            hover_color=config.COLORS['primary'],
            font=("Arial", 14),
            anchor="w",
            height=45,
            command=self.app.logout
        ).pack(side="bottom", fill="x", padx=15, pady=30)
    
    def create_header(self, parent):
        """Create header"""
        header_frame = ctk.CTkFrame(parent, fg_color="white", height=80)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            header_frame,
            text="Event Details",
            font=("Arial", 28, "bold"),
            text_color="black"
        ).pack(side="left", padx=20, pady=10, anchor="w")
        
        # User avatar
        initials = get_initials(
            self.current_user.get('first_name', ''),
            self.current_user.get('last_name', '')
        )
        user_btn = ctk.CTkButton(
            header_frame,
            text=initials,
            width=45,
            height=45,
            corner_radius=22,
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 14, "bold"),
            command=self.app.show_profile_screen
        )
        user_btn.pack(side="right", padx=20)
    
    def load_event_details(self):
        """Load event details"""
        self.event = self.db.get_event_by_id(self.event_id)
        
        if not self.event:
            show_error("Event Not Found", "The requested event could not be found")
            self.app.show_event_list_screen()
            return
        
        self.ticket_types = self.db.get_ticket_types_by_event(self.event_id)
        self.display_event_details()
    
    def display_event_details(self):
        """Display event details"""
        # Clear existing
        for widget in self.details_container.winfo_children():
            widget.destroy()
        
        # Event header card
        header_card = ctk.CTkFrame(self.details_container, fg_color="white", corner_radius=15)
        header_card.pack(fill="x", pady=(0, 20))
        
        # Event image
        image_frame = ctk.CTkFrame(header_card, fg_color=config.COLORS['primary'], height=300, corner_radius=15)
        image_frame.pack(fill="x", padx=20, pady=20)
        image_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            image_frame,
            text="📅",
            font=("Arial", 120),
            text_color="white"
        ).place(relx=0.5, rely=0.5, anchor="center")
        
        # Event info
        info_frame = ctk.CTkFrame(header_card, fg_color=config.COLORS['light'])
        info_frame.pack(fill="x", padx=30, pady=(0, 20))
        
        # Category badge
        category_badge = ctk.CTkLabel(
            info_frame,
            text=self.event['category'],
            font=("Arial", 12, "bold"),
            text_color="white",
            fg_color=config.COLORS['secondary'],
            corner_radius=5
        )
        category_badge.pack(anchor="w", pady=(0, 10))
        
        # Event name
        ctk.CTkLabel(
            info_frame,
            text=self.event['event_name'],
            font=("Arial", 32, "bold"),
            text_color="black",
            anchor="w",
            wraplength=1000
        ).pack(fill="x", pady=(0, 10))
        
        # Date and location
        date_str = format_date(self.event['start_date'], 'display_datetime')
        end_date_str = format_date(self.event['end_date'], 'display_datetime')
        
        details_grid = ctk.CTkFrame(info_frame, fg_color=config.COLORS['light'])
        details_grid.pack(fill="x", pady=(0, 10))
        
        # Date
        date_frame = ctk.CTkFrame(details_grid, fg_color="#F9FAFB", corner_radius=10)
        date_frame.grid(row=0, column=0, padx=(0, 10), pady=5, sticky="ew")
        
        ctk.CTkLabel(
            date_frame,
            text="📅 Date & Time",
            font=("Arial", 12, "bold"),
            text_color="black"
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        ctk.CTkLabel(
            date_frame,
            text=f"Start: {date_str}",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", padx=15)
        
        ctk.CTkLabel(
            date_frame,
            text=f"End: {end_date_str}",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", padx=15, pady=(0, 10))
        
        # Location
        location_frame = ctk.CTkFrame(details_grid, fg_color="#F9FAFB", corner_radius=10)
        location_frame.grid(row=0, column=1, padx=(0, 10), pady=5, sticky="ew")
        
        ctk.CTkLabel(
            location_frame,
            text="📍 Location",
            font=("Arial", 12, "bold"),
            text_color="black"
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        ctk.CTkLabel(
            location_frame,
            text=self.event['location'],
            font=("Arial", 11),
            text_color="gray",
            wraplength=300
        ).pack(anchor="w", padx=15, pady=(0, 10))
        
        # Capacity
        capacity_frame = ctk.CTkFrame(details_grid, fg_color="#F9FAFB", corner_radius=10)
        capacity_frame.grid(row=0, column=2, pady=5, sticky="ew")
        
        ctk.CTkLabel(
            capacity_frame,
            text="👥 Capacity",
            font=("Arial", 12, "bold"),
            text_color="black"
        ).pack(anchor="w", padx=15, pady=(10, 5))
        
        stats = self.db.get_event_statistics(self.event_id)
        registered = stats.get('total_registrations', 0) if stats else 0
        
        ctk.CTkLabel(
            capacity_frame,
            text=f"{registered}/{self.event['capacity']} registered",
            font=("Arial", 11),
            text_color="gray"
        ).pack(anchor="w", padx=15, pady=(0, 10))
        
        details_grid.columnconfigure(0, weight=1)
        details_grid.columnconfigure(1, weight=1)
        details_grid.columnconfigure(2, weight=1)
        
        # Description
        desc_card = ctk.CTkFrame(self.details_container, fg_color="white", corner_radius=15)
        desc_card.pack(fill="x", pady=(0, 20))
        
        ctk.CTkLabel(
            desc_card,
            text="📝 About This Event",
            font=("Arial", 20, "bold"),
            text_color="black",
            anchor="w"
        ).pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            desc_card,
            text=self.event.get('description', 'No description available'),
            font=("Arial", 13),
            text_color="gray",
            anchor="w",
            justify="left",
            wraplength=1000
        ).pack(fill="x", padx=20, pady=(0, 20))
        
        # Tickets section
        self.create_tickets_section()
    
    def create_tickets_section(self):
        """Create tickets and registration section"""
        tickets_card = ctk.CTkFrame(self.details_container, fg_color="white", corner_radius=15)
        tickets_card.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            tickets_card,
            text="🎟️ Available Tickets",
            font=("Arial", 20, "bold"),
            text_color="black",
            anchor="w"
        ).pack(fill="x", padx=20, pady=(20, 10))
        
        if not self.ticket_types:
            ctk.CTkLabel(
                tickets_card,
                text="No tickets available for this event",
                font=("Arial", 14),
                text_color="gray"
            ).pack(pady=20)
            return
        
        # Ticket selection
        self.selected_ticket = ctk.IntVar(value=self.ticket_types[0]['ticket_type_id'])
        
        for ticket in self.ticket_types:
            self.create_ticket_option(tickets_card, ticket)
        
        # Registration form
        form_frame = ctk.CTkFrame(tickets_card, fg_color="#F9FAFB", corner_radius=10)
        form_frame.pack(fill="x", padx=20, pady=20)
        
        # Quantity
        qty_frame = ctk.CTkFrame(form_frame, fg_color=config.COLORS['light'])
        qty_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(
            qty_frame,
            text="Quantity:",
            font=("Arial", 13, "bold"),
            text_color="black"
        ).pack(side="left")
        
        self.quantity_var = ctk.IntVar(value=1)
        quantity_entry = ctk.CTkEntry(
            qty_frame,
            textvariable=self.quantity_var,
            width=100,
            height=40
        )
        quantity_entry.pack(side="left", padx=10)
        
        # Special requirements
        ctk.CTkLabel(
            form_frame,
            text="Special Requirements (Optional):",
            font=("Arial", 13, "bold"),
            text_color="black",
            anchor="w"
        ).pack(fill="x", padx=20, pady=(10, 5))
        
        self.requirements_text = ctk.CTkTextbox(
            form_frame,
            height=80,
            border_color="#E0E0E0",
            fg_color="white"
        )
        self.requirements_text.pack(fill="x", padx=20, pady=(0, 20))
        
        # Register button
        register_btn = ctk.CTkButton(
            tickets_card,
            text="Register for Event",
            height=50,
            font=("Arial", 16, "bold"),
            fg_color=config.COLORS['success'],
            hover_color=config.COLORS['success_hover'],
            command=self.register_for_event
        )
        register_btn.pack(fill="x", padx=20, pady=(0, 20))
    
    def create_ticket_option(self, parent, ticket):
        """Create ticket option radio button"""
        ticket_frame = ctk.CTkFrame(parent, fg_color="#F9FAFB", corner_radius=10)
        ticket_frame.pack(fill="x", padx=20, pady=5)
        
        content = ctk.CTkFrame(ticket_frame, fg_color=config.COLORS['light'])
        content.pack(fill="x", padx=20, pady=15)
        
        # Radio button
        radio = ctk.CTkRadioButton(
            content,
            text="",
            variable=self.selected_ticket,
            value=ticket['ticket_type_id'],
            fg_color=config.COLORS['primary'],
            hover_color=config.COLORS['primary_hover']
        )
        radio.pack(side="left", padx=(0, 15))
        
        # Ticket info
        info_frame = ctk.CTkFrame(content, fg_color=config.COLORS['light'])
        info_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            info_frame,
            text=ticket['type_name'],
            font=("Arial", 14, "bold"),
            text_color="black",
            anchor="w"
        ).pack(fill="x")
        
        available = ticket['available_quantity']
        ctk.CTkLabel(
            info_frame,
            text=f"{available} tickets available",
            font=("Arial", 11),
            text_color="gray",
            anchor="w"
        ).pack(fill="x")
        
        # Price
        price = format_currency(ticket['price'])
        ctk.CTkLabel(
            content,
            text=price,
            font=("Arial", 18, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="right")
    
    def register_for_event(self):
        """Register user for event"""
        user_id = session.get_user_id()
        ticket_type_id = self.selected_ticket.get()
        quantity = self.quantity_var.get()
        requirements = self.requirements_text.get("1.0", "end-1c").strip()
        
        # Validation
        if quantity < 1:
            show_error("Invalid Quantity", "Please enter a valid quantity (minimum 1)")
            return
        
        # Get selected ticket
        selected_ticket = next((t for t in self.ticket_types if t['ticket_type_id'] == ticket_type_id), None)
        
        if not selected_ticket:
            show_error("Invalid Ticket", "Please select a valid ticket type")
            return
        
        if quantity > selected_ticket['available_quantity']:
            show_error("Not Available", f"Only {selected_ticket['available_quantity']} tickets available")
            return
        
        # Calculate total
        total_amount = selected_ticket['price'] * quantity
        
        # Register
        try:
            reg_id = self.db.create_registration(
                user_id=user_id,
                event_id=self.event_id,
                ticket_type_id=ticket_type_id,
                quantity=quantity
            )
            
            if reg_id:
                show_success(
                    "Registration Successful",
                    f"You have successfully registered for {self.event['event_name']}!\n\nTotal: {format_currency(total_amount)}"
                )
                self.app.show_my_events_screen()
            else:
                show_error("Registration Failed", "Could not complete registration. Please try again.")
        except Exception as e:
            show_error("Registration Error", f"An error occurred: {str(e)}")

if __name__ == "__main__":
    root = ctk.CTk()
    root.geometry("1400x800")
    app_mock = type('obj', (object,), {
        'show_event_list_screen': lambda: print("Event List"),
        'show_profile_screen': lambda: print("Profile"),
        'show_my_events_screen': lambda: print("My Events"),
        'logout': lambda: print("Logout")
    })
    EventDetailsScreen(root, app_mock, 1)
    root.mainloop()