"""
Database Connector Module - COMPLETE WITH TICKET METHODS
Handles all database operations for the Event Registration System
"""

import mysql.connector
from mysql.connector import Error
import config

class DatabaseConnector:
    """Database connection and operations handler"""
    
    def __init__(self):
        """Initialize database connection"""
        self.connection = None
        self.connect()
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=config.DB_CONFIG['host'],
                user=config.DB_CONFIG['user'],
                password=config.DB_CONFIG['password'],
                database=config.DB_CONFIG['database'],
                port=config.DB_CONFIG.get('port', 3306)
            )
            if self.connection.is_connected():
                print("✓ Successfully connected to MySQL database")
                return True
        except Error as e:
            print(f"✗ Error connecting to MySQL database: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✓ Database connection closed")
    
    def execute_query(self, query, params=None, fetch=False, fetch_one=False):
        """
        Execute a database query
        
        Args:
            query: SQL query string
            params: Query parameters (tuple)
            fetch: Whether to fetch results
            fetch_one: Fetch only one result
            
        Returns:
            Query results or affected row count
        """
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchone() if fetch_one else cursor.fetchall()
                cursor.close()
                return result
            else:
                self.connection.commit()
                affected_rows = cursor.rowcount
                last_id = cursor.lastrowid
                cursor.close()
                return last_id if last_id else affected_rows
                
        except Error as e:
            print(f"Database error: {e}")
            self.connection.rollback()
            raise e
    
    # ============================================
    # USER OPERATIONS
    # ============================================
    
    def create_user(self, first_name, last_name, email, password, phone=None, 
                    organization=None, role='Attendee'):
        """Create a new user"""
        query = """
            INSERT INTO users (first_name, last_name, email, password, phone, 
                             organization, role)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        params = (first_name, last_name, email, password, phone, organization, role)
        return self.execute_query(query, params)
    
    def get_user_by_email(self, email):
        """Get user by email"""
        query = "SELECT * FROM users WHERE email = %s"
        return self.execute_query(query, (email,), fetch=True, fetch_one=True)
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        query = "SELECT * FROM users WHERE user_id = %s"
        return self.execute_query(query, (user_id,), fetch=True, fetch_one=True)
    
    def get_user_by_phone(self, phone):
        """Get user by phone"""
        query = "SELECT * FROM users WHERE phone = %s"
        return self.execute_query(query, (phone,), fetch=True, fetch_one=True)
    
    def update_user_profile(self, user_id, first_name, last_name, phone=None, 
                           organization=None):
        """Update user profile"""
        query = """
            UPDATE users 
            SET first_name = %s, last_name = %s, phone = %s, organization = %s
            WHERE user_id = %s
        """
        params = (first_name, last_name, phone, organization, user_id)
        return self.execute_query(query, params)
    
    def update_user_profile_admin(self, user_id, first_name, last_name, role, 
                           organization=None, is_active = True):
        """Update user profile"""
        query = """
            UPDATE users 
            SET first_name = %s, last_name = %s, role = %s, organization = %s, is_active = %s
            WHERE user_id = %s
        """
        params = (first_name, last_name, role, organization, is_active, user_id)
        return self.execute_query(query, params)
    
    
    def deactivate_user_profile(self, user_id, is_active = False):
        """Update user profile"""
        query = """
            UPDATE users 
            SET is_active = %s
            WHERE user_id = %s
        """
        params = (is_active, user_id)
        return self.execute_query(query, params)
    
    def update_user_password(self, user_id, new_password):
        """Update user password"""
        query = "UPDATE users SET password = %s WHERE user_id = %s"
        return self.execute_query(query, (new_password, user_id))
    
    def get_all_users(self, role=None):
        """Get all users, optionally filtered by role"""
        if role:
            query = "SELECT * FROM users WHERE role = %s ORDER BY created_at DESC"
            return self.execute_query(query, (role,), fetch=True)
        else:
            query = "SELECT * FROM users ORDER BY created_at DESC"
            return self.execute_query(query, fetch=True)
    
    def update_user_status(self, user_id, is_active):
        """Update user active status"""
        query = "UPDATE users SET is_active = %s WHERE user_id = %s"
        return self.execute_query(query, (is_active, user_id))
    
    def delete_user(self, user_id):
        """Delete a user"""
        query = "DELETE FROM users WHERE user_id = %s"
        return self.execute_query(query, (user_id,))
    
    # ============================================
    # EVENT OPERATIONS
    # ============================================
    
    def create_event(self, event_name, description, category, location, 
                    start_date, end_date, capacity, created_by, status='Draft'):
        """Create a new event"""
        query = """
            INSERT INTO events (event_name, description, category, location,
                              start_date, end_date, capacity, created_by, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (event_name, description, category, location, start_date, 
                 end_date, capacity, created_by, status)
        event_id = self.execute_query(query, params)
        
        # Auto-create a default "General Admission" ticket type
        if event_id:
            self.create_ticket_type(event_id, "General Admission", 0.00, capacity, "Free admission")
        
        return event_id
    
    def get_event_by_id(self, event_id):
        """Get event by ID with organizer info and registration count"""
        query = """
            SELECT e.*, 
                   e.event_name as title,
                   e.created_by as organizer_id,
                   e.capacity as max_attendees,
                   u.first_name, u.last_name,
                   COUNT(DISTINCT r.registration_id) as registered_count
            FROM events e
            LEFT JOIN users u ON e.created_by = u.user_id
            LEFT JOIN registrations r ON e.event_id = r.event_id 
                AND r.registration_status = 'Confirmed'
            WHERE e.event_id = %s
            GROUP BY e.event_id
        """
        return self.execute_query(query, (event_id,), fetch=True, fetch_one=True)
    
    def get_all_events(self, status=None, created_by=None):
        """Get all events with optional filters"""
        query = """
            SELECT e.*,
                   e.event_name as title,
                   e.created_by as organizer_id,
                   e.capacity as max_attendees,
                   u.first_name, u.last_name,
                   COUNT(DISTINCT r.registration_id) as registered_count
            FROM events e
            LEFT JOIN users u ON e.created_by = u.user_id
            LEFT JOIN registrations r ON e.event_id = r.event_id 
                AND r.registration_status = 'Confirmed'
            WHERE 1=1
        """
        params = []
        
        if status:
            query += " AND e.status = %s"
            params.append(status)
        
        if created_by:
            query += " AND e.created_by = %s"
            params.append(created_by)
        
        query += " GROUP BY e.event_id ORDER BY e.created_at DESC"
        
        return self.execute_query(query, tuple(params) if params else None, fetch=True)
    
    def update_event(self, event_id, event_name, description, category, location,
                    start_date, end_date, capacity, status):
        """Update an event"""
        query = """
            UPDATE events 
            SET event_name = %s, description = %s, category = %s, 
                location = %s, start_date = %s, end_date = %s, 
                capacity = %s, status = %s
            WHERE event_id = %s
        """
        params = (event_name, description, category, location, start_date, 
                 end_date, capacity, status, event_id)
        return self.execute_query(query, params)
    
    def delete_event(self, event_id):
        """Delete an event"""
        query = "DELETE FROM events WHERE event_id = %s"
        return self.execute_query(query, (event_id,))
    
    def update_event_status(self, event_id, status):
        """Update event status"""
        query = "UPDATE events SET status = %s WHERE event_id = %s"
        return self.execute_query(query, (status, event_id))
    
    # ============================================
    # TICKET TYPE OPERATIONS
    # ============================================
    
    def get_ticket_types_by_event(self, event_id):
        """Get all ticket types for an event"""
        query = """
            SELECT * FROM ticket_types 
            WHERE event_id = %s
            ORDER BY price ASC
        """
        return self.execute_query(query, (event_id,), fetch=True)
    
    def create_ticket_type(self, event_id, ticket_name, price, quantity_available=None, description=None):
        """Create a ticket type for an event"""
        query = """
            INSERT INTO ticket_types (event_id, ticket_name, price, quantity_available, description)
            VALUES (%s, %s, %s, %s, %s)
        """
        params = (event_id, ticket_name, price, quantity_available, description)
        return self.execute_query(query, params)
    
    def update_ticket_type(self, ticket_type_id, ticket_name, price, quantity_available=None, description=None):
        """Update a ticket type"""
        query = """
            UPDATE ticket_types 
            SET ticket_name = %s, price = %s, quantity_available = %s, description = %s
            WHERE ticket_type_id = %s
        """
        params = (ticket_name, price, quantity_available, description, ticket_type_id)
        return self.execute_query(query, params)
    
    def delete_ticket_type(self, ticket_type_id):
        """Delete a ticket type"""
        query = "DELETE FROM ticket_types WHERE ticket_type_id = %s"
        return self.execute_query(query, (ticket_type_id,))
    
    # ============================================
    # REGISTRATION OPERATIONS
    # ============================================
    
    def create_registration_simple(self, user_id, event_id):
        """Create a simple registration (auto-uses first ticket type)"""
        # Get first ticket type for the event
        ticket_types = self.get_ticket_types_by_event(event_id)
        if not ticket_types:
            raise Exception("No ticket types available for this event")
        
        ticket_type = ticket_types[0]  # Use first ticket type
        
        query = """
            INSERT INTO registrations (user_id, event_id, ticket_type_id, quantity, total_amount, registration_status)
            VALUES (%s, %s, %s, 1, %s, 'Confirmed')
        """
        params = (user_id, event_id, ticket_type['ticket_type_id'], ticket_type['price'])
        return self.execute_query(query, params)
    
    

    def create_registration(self, user_id, event_id, ticket_type_id=None, quantity=1):
        """Create a new registration with ticket type"""
        # If no ticket_type_id provided, use the first one
        if not ticket_type_id:
            ticket_types = self.get_ticket_types_by_event(event_id)
            if ticket_types:
                ticket_type_id = ticket_types[0]['ticket_type_id']
                price = ticket_types[0]['price']
            else:
                raise Exception("No ticket types available")
        else:
            # Get ticket price
            ticket = self.execute_query(
                "SELECT price FROM ticket_types WHERE ticket_type_id = %s",
                (ticket_type_id,), fetch=True, fetch_one=True
            )
            price = ticket['price'] if ticket else 0.00
        
        total_amount = float(price) * quantity
        
        query = """
            INSERT INTO registrations (user_id, event_id, ticket_type_id, quantity, total_amount, registration_status)
            VALUES (%s, %s, %s, %s, %s, 'Confirmed')
        """
        params = (user_id, event_id, ticket_type_id, quantity, total_amount)
        return self.execute_query(query, params)
    
    def get_registration(self, user_id, event_id):
        """Check if user is registered for an event"""
        query = """
            SELECT * FROM registrations 
            WHERE user_id = %s AND event_id = %s
        """
        return self.execute_query(query, (user_id, event_id), fetch=True, fetch_one=True)
    
    def get_user_registrations(self, user_id):
        """Get all registrations for a user"""
        query = """
            SELECT r.registration_id, r.event_id, 
                   r.registration_status as status,
                   r.registered_at,
                   e.event_name as title, 
                   e.location, 
                   e.start_date, 
                   e.end_date
            FROM registrations r
            JOIN events e ON r.event_id = e.event_id
            WHERE r.user_id = %s
            ORDER BY r.registered_at DESC
        """
        return self.execute_query(query, (user_id,), fetch=True)
    
    def get_registrations_by_event(self, event_id):
        """Get all registrations for an event"""
        query = """
            SELECT r.*, 
                   r.registration_status as status,
                   u.first_name, u.last_name, u.email, u.phone
            FROM registrations r
            JOIN users u ON r.user_id = u.user_id
            WHERE r.event_id = %s AND r.registration_status != 'Cancelled'
            ORDER BY r.registered_at DESC
        """
        return self.execute_query(query, (event_id,), fetch=True)
    
    def update_registration_status(self, registration_id, status):
        """Update registration status"""
        query = """
            UPDATE registrations 
            SET registration_status = %s 
            WHERE registration_id = %s
        """
        return self.execute_query(query, (status, registration_id))
    
    def delete_registration(self, registration_id):
        """Delete a registration"""
        query = "DELETE FROM registrations WHERE registration_id = %s"
        return self.execute_query(query, (registration_id,))
    
    # ============================================
    # PASSWORD RESET OPERATIONS
    # ============================================
    
    def create_password_reset(self, user_id, phone, otp, expires_at):
        """Create password reset record"""
        query = """
            INSERT INTO password_resets (user_id, phone, otp, expires_at)
            VALUES (%s, %s, %s, %s)
        """
        return self.execute_query(query, (user_id, phone, otp, expires_at))
    
    def verify_otp(self, phone, otp):
        """Verify OTP for password reset"""
        query = """
            SELECT * FROM password_resets 
            WHERE phone = %s AND otp = %s AND is_used = FALSE 
            AND expires_at > (NOW() - INTERVAL 5 HOUR)
            ORDER BY created_at DESC
            LIMIT 1
        """
        return self.execute_query(query, (phone, otp), fetch=True, fetch_one=True)
    
    def mark_otp_used(self, reset_id):
        """Mark OTP as used"""
        query = "UPDATE password_resets SET is_used = TRUE WHERE reset_id = %s"
        return self.execute_query(query, (reset_id,))
    
    def delete_old_password_resets(self, phone):
        """Delete old password reset requests"""
        query = "DELETE FROM password_resets WHERE phone = %s"
        return self.execute_query(query, (phone,))
    
    # ============================================
    # STATISTICS OPERATIONS
    # ============================================
    
    def get_attendee_stats(self, user_id):
        """Get statistics for attendee dashboard"""
        stats = {}
        
        # My registrations count
        query1 = """
            SELECT COUNT(*) as count 
            FROM registrations 
            WHERE user_id = %s AND registration_status = 'Confirmed'
        """
        result1 = self.execute_query(query1, (user_id,), fetch=True, fetch_one=True)
        stats['my_registrations'] = result1['count'] if result1 else 0
        
        # Upcoming events count
        query2 = """
            SELECT COUNT(*) as count 
            FROM registrations r
            JOIN events e ON r.event_id = e.event_id
            WHERE r.user_id = %s 
            AND e.start_date >= CURDATE() 
            AND r.registration_status = 'Confirmed'
        """
        result2 = self.execute_query(query2, (user_id,), fetch=True, fetch_one=True)
        stats['upcoming_events'] = result2['count'] if result2 else 0
        
        return stats
    
    def get_event_statistics(self, event_id):
        """Get statistics for attendee dashboard"""
        
        # My registrations count
        query = """
            SELECT COUNT(*) as count 
            FROM registrations 
            WHERE event_id = %s AND registration_status = 'Confirmed'
        """
        result = self.execute_query(query, (event_id,), fetch=True, fetch_one=True)
        stats = result['count'] if result else 0
        
        return stats
    

    def get_organizer_stats(self, user_id):
        """Get statistics for organizer dashboard"""
        stats = {}
        
        # My events count
        query1 = """
            SELECT COUNT(*) as count 
            FROM events 
            WHERE created_by = %s
        """
        result1 = self.execute_query(query1, (user_id,), fetch=True, fetch_one=True)
        stats['my_events'] = result1['count'] if result1 else 0
        
        # Total registrations
        query2 = """
            SELECT COUNT(*) as count 
            FROM registrations r
            JOIN events e ON r.event_id = e.event_id
            WHERE e.created_by = %s AND r.registration_status = 'Confirmed'
        """
        result2 = self.execute_query(query2, (user_id,), fetch=True, fetch_one=True)
        stats['total_registrations'] = result2['count'] if result2 else 0
        
        # Upcoming events
        query3 = """
            SELECT COUNT(*) as count 
            FROM events 
            WHERE created_by = %s AND start_date >= CURDATE()
        """
        result3 = self.execute_query(query3, (user_id,), fetch=True, fetch_one=True)
        stats['upcoming_events'] = result3['count'] if result3 else 0
        
        return stats
    
    def get_admin_stats(self):
        """Get statistics for admin dashboard"""
        stats = {}
        
        # Total events
        query1 = "SELECT COUNT(*) as count FROM events"
        result1 = self.execute_query(query1, fetch=True, fetch_one=True)
        stats['total_events'] = result1['count'] if result1 else 0
        
        # Total users
        query2 = "SELECT COUNT(*) as count FROM users"
        result2 = self.execute_query(query2, fetch=True, fetch_one=True)
        stats['total_users'] = result2['count'] if result2 else 0
        
        # Total registrations
        query3 = "SELECT COUNT(*) as count FROM registrations WHERE registration_status = 'Confirmed'"
        result3 = self.execute_query(query3, fetch=True, fetch_one=True)
        stats['total_registrations'] = result3['count'] if result3 else 0
        
        # Active events
        query4 = "SELECT COUNT(*) as count FROM events WHERE status = 'Published'"
        result4 = self.execute_query(query4, fetch=True, fetch_one=True)
        stats['active_events'] = result4['count'] if result4 else 0
        
        return stats


# Singleton instance
_db_instance = None

def get_db_connection():
    """Get database connector singleton instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = DatabaseConnector()
    return _db_instance