import re
import bcrypt
from tkinter import messagebox
from datetime import datetime
import random
import string

# Session Management
class SessionManager:
    """Manage user session"""
    
    def __init__(self):
        self.current_user = None
        self.remember_me = False
    
    def login(self, user, remember=False):
        """Log in user"""
        self.current_user = user
        self.remember_me = remember
    
    def logout(self):
        """Log out user"""
        self.current_user = None
        self.remember_me = False
    
    def is_logged_in(self):
        """Check if user is logged in"""
        return self.current_user is not None
    
    def get_current_user(self):
        """Get current logged-in user"""
        return self.current_user
    
    def get_user_id(self):
        """Get current user ID"""
        return self.current_user['user_id'] if self.current_user else None
    
    def get_user_name(self):
        """Get current user full name"""
        if self.current_user:
            return f"{self.current_user['first_name']} {self.current_user['last_name']}"
        return None
    
    def get_user_role(self):
        """Get current user role"""
        return self.current_user['role'] if self.current_user else None

# Global session instance
session = SessionManager()

# Password Hashing
def hash_password(password):
    """Hash password using bcrypt"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password, hashed):
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

# OTP Generation
def generate_otp(length=6):
    """Generate random numeric OTP"""
    return ''.join(random.choices(string.digits, k=length))

# Email Validation
def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# Phone Validation (10 digits mandatory)
def validate_phone_10digit(phone):
    """Validate phone number - exactly 10 digits"""
    if not phone:
        return False
    
    # Remove any non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check if exactly 10 digits
    return len(digits_only) == 10 and digits_only.isdigit()

# Legacy phone validation for backward compatibility
def validate_phone(phone):
    """Legacy phone validation - 10-15 digits"""
    if not phone:
        return False
    digits_only = re.sub(r'\D', '', phone)
    return 10 <= len(digits_only) <= 15

# Password Strength Validation
def validate_password_strength(password):
    """
    Validate password strength
    Returns: (is_valid, message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if len(password) > 128:
        return False, "Password must not exceed 128 characters"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character (!@#$%^&*...)"
    
    return True, "Password is strong"

# Event Date Validation
def validate_event_dates(start_date_str, end_date_str):
    """
    Validate event start and end dates
    Returns: (is_valid, message)
    """
    try:
        # Parse date strings
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        today = datetime.now().date()
        
        # Check if start date is in the past
        if start_date < today:
            return False, "Start date cannot be in the past"
        
        # Check if end date is before start date
        if end_date < start_date:
            return False, "End date cannot be before start date"
        
        # Check if dates are too far in the future (optional, 2 years limit)
        from datetime import timedelta
        max_future_date = today + timedelta(days=730)  # 2 years
        if start_date > max_future_date:
            return False, "Start date cannot be more than 2 years in the future"
        
        return True, "Valid dates"
        
    except ValueError:
        return False, "Invalid date format. Please use YYYY-MM-DD format"
    except Exception as e:
        return False, f"Date validation error: {str(e)}"

# Date Formatting
def format_date(date_obj, format_type='display'):
    """Format date object to string"""
    if not date_obj:
        return ""
    
    # Try to parse if it's a string
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, '%Y-%m-%d').date()
        except:
            return date_obj
    
    from config import DATE_FORMATS
    format_string = DATE_FORMATS.get(format_type, DATE_FORMATS['display'])
    
    try:
        return date_obj.strftime(format_string)
    except:
        return str(date_obj)

def parse_date(date_string, format_type='input'):
    """Parse date string to date object"""
    if not date_string:
        return None
    
    from config import DATE_FORMATS
    format_string = DATE_FORMATS.get(format_type, DATE_FORMATS['input'])
    
    try:
        return datetime.strptime(date_string, format_string).date()
    except:
        return None

# Currency Formatting
def format_currency(amount):
    """Format amount as currency"""
    try:
        return f"${float(amount):,.2f}"
    except:
        return "$0.00"

# User Initials
def get_initials(first_name, last_name):
    """Get user initials"""
    first_initial = first_name[0].upper() if first_name else ""
    last_initial = last_name[0].upper() if last_name else ""
    return f"{first_initial}{last_initial}"

# Message Boxes
def show_error(title, message):
    """Show error messagebox"""
    messagebox.showerror(title, message)

def show_success(title, message):
    """Show success messagebox"""
    messagebox.showinfo(title, message)

def show_warning(title, message):
    """Show warning messagebox"""
    messagebox.showwarning(title, message)

def show_confirmation(title, message):
    """Show confirmation dialog"""
    return messagebox.askyesno(title, message)

def confirm_action(title, message):
    """
    Show confirmation dialog for destructive actions
    Returns True if user confirms, False otherwise
    """
    return messagebox.askyesno(title, message, icon='warning')

# File Validation
def validate_file_size(file_path, max_size_mb=5):
    """Validate file size"""
    import os
    
    if not os.path.exists(file_path):
        return False, "File does not exist"
    
    file_size = os.path.getsize(file_path)
    max_size_bytes = max_size_mb * 1024 * 1024
    
    if file_size > max_size_bytes:
        return False, f"File size exceeds {max_size_mb}MB limit"
    
    return True, "Valid file size"

def validate_image_type(file_path):
    """Validate image file type"""
    import os
    from config import UPLOAD
    
    ext = os.path.splitext(file_path)[1].lower().replace('.', '')
    
    if ext in UPLOAD['allowed_image_types']:
        return True, "Valid image type"
    
    return False, f"Invalid image type. Allowed: {', '.join(UPLOAD['allowed_image_types'])}"

# Text Processing
def truncate_text(text, max_length=100, suffix='...'):
    """Truncate text to max length"""
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

def sanitize_filename(filename):
    """Sanitize filename for safe storage"""
    # Remove or replace invalid characters
    valid_chars = f"-_.() {string.ascii_letters}{string.digits}"
    filename = ''.join(c if c in valid_chars else '_' for c in filename)
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')
    
    return filename or "unnamed_file"

# List Formatting
def format_list(items, separator=', ', last_separator=' and '):
    """Format list of items as string"""
    if not items:
        return ""
    
    if len(items) == 1:
        return str(items[0])
    
    if len(items) == 2:
        return f"{items[0]}{last_separator}{items[1]}"
    
    return f"{separator.join(str(i) for i in items[:-1])}{last_separator}{items[-1]}"

# Number Formatting
def format_number(number, decimals=0):
    """Format number with thousand separators"""
    try:
        if decimals > 0:
            return f"{float(number):,.{decimals}f}"
        return f"{int(number):,}"
    except:
        return str(number)

# Percentage Calculation
def calculate_percentage(part, whole, decimals=1):
    """Calculate percentage"""
    try:
        if whole == 0:
            return 0.0
        percentage = (float(part) / float(whole)) * 100
        return round(percentage, decimals)
    except:
        return 0.0

# Time Formatting
def format_time(time_obj):
    """Format time object to string"""
    if not time_obj:
        return ""
    
    try:
        if isinstance(time_obj, str):
            return time_obj
        return time_obj.strftime('%I:%M %p')
    except:
        return str(time_obj)

# Validation Summary
def get_validation_errors(validations):
    """
    Get list of validation errors
    validations: list of tuples (condition, error_message)
    Returns: list of error messages
    """
    errors = []
    for condition, message in validations:
        if not condition:
            errors.append(message)
    return errors

# Status Colors for UI
def get_status_color(status):
    """Get color for status badge"""
    from config import COLORS
    
    status_map = {
        'Published': COLORS['success'],
        'Draft': COLORS['warning'],
        'Cancelled': COLORS['danger'],
        'Completed': COLORS['info'],
        'Confirmed': COLORS['success'],
        'Pending': COLORS['warning'],
        'Attended': COLORS['info'],
    }
    
    return status_map.get(status, COLORS['gray'])

# Export CSV Helper
def export_to_csv(data, filename, headers=None):
    """Export data to CSV file"""
    import csv
    import os
    
    # Create exports directory if it doesn't exist
    export_dir = 'reports_exports'
    os.makedirs(export_dir, exist_ok=True)
    
    filepath = os.path.join(export_dir, filename)
    
    try:
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            if headers and data:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                writer.writerows(data)
            elif data:
                writer = csv.DictWriter(f, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)
        
        return True, filepath
    except Exception as e:
        return False, str(e)