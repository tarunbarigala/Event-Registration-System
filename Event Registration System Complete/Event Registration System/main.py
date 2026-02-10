"""
Main entry point for Event Registration System
Handles application initialization and navigation
"""

import customtkinter as ctk
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import config
from utils import session, show_error
from db_connector import get_db_connection

class EventConnectApp:
    """Main application class"""
    
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title(config.APP_SETTINGS['app_name'])
        
        # Set window to maximized/fullscreen state
        self.root.state('zoomed')  # For Windows
        # For other OS, use: self.root.attributes('-zoomed', True)  # Linux
        # For Mac: self.root.attributes('-fullscreen', True)
        
        # Fallback minimum size
        self.root.minsize(1200, 700)
        
        # Set appearance
        ctk.set_appearance_mode(config.APP_SETTINGS['theme'])
        ctk.set_default_color_theme(config.APP_SETTINGS['color_theme'])
        
        # Initialize database connection
        try:
            self.db = get_db_connection()
        except Exception as e:
            show_error("Database Error", f"Failed to connect to database: {str(e)}\nPlease check your database configuration.")
            sys.exit(1)
        
        # Current screen reference
        self.current_screen = None
        
        # Center window on screen (if not maximized)
        self.center_window()
        
        # Load login screen
        self.show_login_screen()

    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def clear_screen(self):
        """Clear all widgets from screen"""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.current_screen = None
    
    def show_login_screen(self):
        """Show login screen"""
        self.clear_screen()
        from modules.login_screen import LoginScreen
        self.current_screen = LoginScreen(self.root, self)
    
    def show_forgot_password_screen(self):
        """Show forgot password screen"""
        self.clear_screen()
        from modules.forgot_password import ForgotPasswordScreen
        self.current_screen = ForgotPasswordScreen(self.root, self)

    def show_signup_screen(self):
        """Show signup screen"""
        self.clear_screen()
        from modules.signup_screen import SignupScreen
        self.current_screen = SignupScreen(self.root, self)
    
    def show_attendee_dashboard(self):
        """Show attendee dashboard"""
        self.clear_screen()
        from modules.attendee_dashboard import AttendeeDashboard
        self.current_screen = AttendeeDashboard(self.root, self)
    
    def show_coordinator_dashboard(self):
        """Show coordinator dashboard"""
        self.clear_screen()
        from modules.organizer_dashboard import OrganizerDashboard
        self.current_screen = OrganizerDashboard(self.root, self)
    
    def show_admin_dashboard(self):
        """Show admin dashboard"""
        self.clear_screen()
        from modules.admin_dashboard import AdminDashboard
        self.current_screen = AdminDashboard(self.root, self)
    
    def show_profile_screen(self):
        """Show profile screen"""
        self.clear_screen()
        from modules.profile_screen import ProfileScreen
        self.current_screen = ProfileScreen(self.root, self)
    
    def show_my_events_screen(self):
        """Show my events/registrations screen"""
        self.clear_screen()
        from modules.my_events_screen import MyEventsScreen
        self.current_screen = MyEventsScreen(self.root, self)
    
    def show_event_list_screen(self):
        """Show event list screen"""
        self.clear_screen()
        from modules.event_list_screen import EventListScreen
        self.current_screen = EventListScreen(self.root, self)
    
    def show_event_details_screen(self, event_id):
        """Show event details screen"""
        self.clear_screen()
        from modules.event_details_screen import EventDetailsScreen
        self.current_screen = EventDetailsScreen(self.root, self, event_id)
    
    def show_create_event_screen(self):
        """Show create event screen"""
        self.clear_screen()
        from modules.create_event_screen import CreateEventScreen
        self.current_screen = CreateEventScreen(self.root, self)
    
    def show_manage_events_screen(self):
        """Show manage events screen"""
        self.clear_screen()
        from modules.manage_events_screen import ManageEventsScreen
        self.current_screen = ManageEventsScreen(self.root, self)
    
    def show_view_attendees_screen(self, event_id):
        """Show view attendees screen"""
        self.clear_screen()
        from modules.view_attendees_screen import ViewAttendeesScreen
        self.current_screen = ViewAttendeesScreen(self.root, self, event_id)
    
    def show_reports_screen(self):
        """Show reports screen (coordinator)"""
        self.clear_screen()
        from modules.reports_screen import ReportsScreen
        self.current_screen = ReportsScreen(self.root, self)
    
    def show_admin_reports_screen(self):
        """Show admin reports screen"""
        self.clear_screen()
        from modules.admin_reports_screen import AdminReportsScreen
        self.current_screen = AdminReportsScreen(self.root, self)
    
    def show_manage_users_screen(self):
        """Show manage users screen (admin)"""
        self.clear_screen()
        from modules.manage_users_screen import ManageUsersScreen
        self.current_screen = ManageUsersScreen(self.root, self)
    
    def logout(self):
        """Logout current user"""
        session.logout()
        self.show_login_screen()
    
    def navigate_based_on_role(self):
        """Navigate to appropriate dashboard based on user role"""
        if not session.is_logged_in():
            self.show_login_screen()
            return
        
        role = session.get_user_role()
        if role == 'Admin':
            self.show_admin_dashboard()
        elif role == 'Coordinator':
            self.show_coordinator_dashboard()
        else:
            self.show_attendee_dashboard()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()
    
    def quit(self):
        """Quit the application"""
        if self.db:
            self.db.disconnect()
        self.root.quit()

def main():
    """Main function"""
    try:
        app = EventConnectApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication closed by user")
        sys.exit(0)
    except Exception as e:
        show_error("Application Error", f"An unexpected error occurred: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()