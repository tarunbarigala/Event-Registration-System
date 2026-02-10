import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Application Settings
APP_SETTINGS = {
    'app_name': 'EventConnect',
    'version': '1.0.0',
    'theme': 'light',  # 'light' or 'dark'
    'color_theme': 'blue'  # CustomTkinter default theme
}

# Database Configuration
DB_CONFIG = {
    'host': '141.209.241.57',
    'user': 'barig1t', # Change this!
    'password': 'mypass',  
    'database': 'BIS698Fall25_GRP6',
    'port': 3306,
    'raise_on_warnings': True
}

# Color Scheme - RED THEME (#D23255)
COLORS = {
    # Primary Colors (Red Theme)
    'primary': '#D23255',  # Main red color
    'primary_hover': '#B82846',  # Darker red for hover
    'primary_active': '#A01F37',  # Even darker for active
    
    # Secondary Colors
    'secondary': '#FEE2E2',  # Light red/pink
    'secondary_hover': '#FECACA',  # Light red hover
    'secondary_active': '#FCA5A5',  # Light red active
    
    # Background Colors
    'light': '#F8F9FA',
    'white': '#FFFFFF',
    'dark': '#1F2937',
    
    # Sidebar
    'sidebar_bg': '#D23255',  # Red sidebar
    'sidebar_hover': '#B82846',
    'sidebar_active': '#A01F37',
    
    # Text Colors
    'text': '#1F2937',
    'text_primary': '#1F2937',
    'text_secondary': '#6B7280',
    'text_light': '#9CA3AF',
    'text_white': '#FFFFFF',
    
    # Status Colors
    'success': '#10B981',
    'success_hover': '#059669',
    'danger': '#EF4444',
    'danger_hover': '#DC2626',
    'warning': '#F59E0B',
    'warning_hover': '#D97706',
    'info': '#3B82F6',
    'info_hover': '#2563EB',
    
    # Neutral Colors
    'gray': '#6B7280',
    'gray_light': '#E5E7EB',
    'gray_dark': '#374151',
    
    # Border Colors
    'border': '#E5E7EB',
    'border_dark': '#D1D5DB',
    'border_focus': '#D23255',  # Red focus border
}

# Font Settings
FONTS = {
    'family': 'Arial',
    'size_small': 11,
    'size_normal': 12,
    'size_medium': 14,
    'size_large': 16,
    'size_xlarge': 18,
    'size_title': 24,
    'size_heading': 28,
}

# Form Validation Settings
VALIDATION_RULES = {
    'min_password_length': 8,
    'max_password_length': 128,
    'min_name_length': 2,
    'max_name_length': 50,
    'phone_length': 10,  # Exactly 10 digits
    'email_max_length': 100,
    'email_regex': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'  # EMAIL REGEX PATTERN
}

# Date Format
DATE_FORMATS = {
    'display': '%B %d, %Y',  # e.g., "January 15, 2024"
    'display_short': '%b %d, %Y',  # e.g., "Jan 15, 2024"
    'input': '%Y-%m-%d',  # e.g., "2024-01-15"
    'datetime': '%Y-%m-%d %H:%M:%S',  # e.g., "2024-01-15 14:30:00"
}

# Pagination Settings
PAGINATION = {
    'events_per_page': 12,
    'users_per_page': 20,
    'registrations_per_page': 20,
}

# File Upload Settings
UPLOAD = {
    'max_file_size': 5 * 1024 * 1024,  # 5 MB
    'allowed_image_types': ['jpg', 'jpeg', 'png', 'gif'],
    'allowed_document_types': ['pdf', 'doc', 'docx'],
}

# Session Settings
SESSION = {
    'timeout': 3600,  # 1 hour in seconds
    'remember_me_duration': 604800,  # 7 days in seconds
}

# Email Settings (for future implementation)
EMAIL = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'use_tls': True,
    'sender_email': 'noreply@eventconnect.com',
    'sender_name': 'EventConnect',
}

# OTP Settings (for forgot password)
OTP_SETTINGS = {
    'length': 6,  # 6-digit OTP
    'expiry_minutes': 10,  # OTP valid for 10 minutes
    'max_attempts': 3,  # Maximum verification attempts
}

# Event Categories
EVENT_CATEGORIES = [
    'Conference',
    'Workshop',
    'Seminar',
    'Networking',
    'Training',
    'Webinar',
    'Social',
    'Sports',
    'Cultural',
    'Other'
]

# User Roles
USER_ROLES = [
    'Admin',
    'Coordinator',  # Event organizer
    'Attendee'
]

# Event Status Options
EVENT_STATUS = [
    'Draft',
    'Published',
    'Cancelled',
    'Completed'
]

# Registration Status Options
REGISTRATION_STATUS = [
    'Pending',
    'Confirmed',
    'Cancelled',
    'Attended'
]

# Payment Status Options
PAYMENT_STATUS = [
    'Pending',
    'Completed',
    'Failed',
    'Refunded'
]

def get_db_config():
    """Returns database configuration dictionary"""
    return DB_CONFIG.copy()

def get_color(color_name):
    """Returns color value by name"""
    return COLORS.get(color_name, COLORS['primary'])

def get_app_setting(setting_name):
    """Returns application setting by name"""
    return APP_SETTINGS.get(setting_name)

def validate_email(email):
    """Validates email format"""
    import re
    pattern = VALIDATION_RULES['email_regex']
    return re.match(pattern, email) is not None

def validate_password(password):
    """Validates password strength"""
    min_len = VALIDATION_RULES['min_password_length']
    max_len = VALIDATION_RULES['max_password_length']
    return min_len <= len(password) <= max_len