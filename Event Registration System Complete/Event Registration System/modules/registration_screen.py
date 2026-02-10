"""
Registration Screen Module
Event registration form (typically integrated into event details)
"""

import customtkinter as ctk
import config
from utils import session, show_error, show_success
from db_connector import get_db_connection

class RegistrationScreen:
    """
    This screen is typically not used standalone.
    Registration functionality is integrated into EventDetailsScreen.
    
    This is a placeholder for potential future standalone registration form.
    """
    def __init__(self, parent, app, event_id=None):
        self.parent = parent
        self.app = app
        self.event_id = event_id
        self.db = get_db_connection()
        
        # Redirect to event details which handles registration
        if event_id:
            self.app.show_event_details_screen(event_id)
        else:
            self.app.show_event_list_screen()
