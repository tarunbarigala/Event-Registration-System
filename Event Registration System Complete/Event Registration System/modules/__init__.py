"""
Modules package for Event Registration System
Contains all screen/UI modules
"""

__version__ = '1.0.0'
__author__ = 'Your Name'

# Import all modules for easier access
from .login_screen import LoginScreen
from .signup_screen import SignupScreen
from .attendee_dashboard import AttendeeDashboard
from .profile_screen import ProfileScreen
from .my_events_screen import MyEventsScreen
from .event_list_screen import EventListScreen
from .event_details_screen import EventDetailsScreen

# Coordinator modules
from .organizer_dashboard import OrganizerDashboard
from .create_event_screen import CreateEventScreen
from .manage_events_screen import ManageEventsScreen
from .view_attendees_screen import ViewAttendeesScreen
from .reports_screen import ReportsScreen

# Admin modules
from .admin_dashboard import AdminDashboard
from .manage_users_screen import ManageUsersScreen
from .admin_reports_screen import AdminReportsScreen

__all__ = [
    'LoginScreen',
    'SignupScreen',
    'AttendeeDashboard',
    'ProfileScreen',
    'MyEventsScreen',
    'EventListScreen',
    'EventDetailsScreen',
    'OrganizerDashboard',
    'CreateEventScreen',
    'ManageEventsScreen',
    'ViewAttendeesScreen',
    'ReportsScreen',
    'AdminDashboard',
    'ManageUsersScreen',
    'AdminReportsScreen'
]