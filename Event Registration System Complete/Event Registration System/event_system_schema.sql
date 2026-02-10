USE event_registration_system;

-- Users Table
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(10),  -- Changed to exactly 10 digits
    organization VARCHAR(100),
    role ENUM('Admin', 'Coordinator', 'Attendee') NOT NULL DEFAULT 'Attendee',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_phone (phone)
);

-- Create the missing table
CREATE TABLE password_resets (
    reset_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    phone VARCHAR(15) NOT NULL,
    otp VARCHAR(6) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_phone_otp (phone, otp),
    INDEX idx_expires (expires_at),
    INDEX idx_user_id (user_id)
);

-- Events Table
CREATE TABLE events (
    event_id INT PRIMARY KEY AUTO_INCREMENT,
    event_name VARCHAR(200) NOT NULL,
    description TEXT,
    category VARCHAR(50),
    location VARCHAR(200),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    start_time TIME,
    end_time TIME,
    capacity INT,
    status ENUM('Draft', 'Published', 'Cancelled', 'Completed') DEFAULT 'Draft',
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_status (status),
    INDEX idx_start_date (start_date),
    INDEX idx_created_by (created_by),
    INDEX idx_category (category)
);

-- Ticket Types Table
CREATE TABLE ticket_types (
    ticket_type_id INT PRIMARY KEY AUTO_INCREMENT,
    event_id INT NOT NULL,
    ticket_name VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    quantity_available INT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE,
    INDEX idx_event_id (event_id)
);

-- Registrations Table
CREATE TABLE registrations (
    registration_id INT PRIMARY KEY AUTO_INCREMENT,
    event_id INT NOT NULL,
    user_id INT NOT NULL,
    ticket_type_id INT NOT NULL,
    quantity INT DEFAULT 1,
    total_amount DECIMAL(10, 2) NOT NULL,
    registration_status ENUM('Pending', 'Confirmed', 'Cancelled', 'Attended') DEFAULT 'Pending',
    payment_status ENUM('Pending', 'Completed', 'Failed', 'Refunded') DEFAULT 'Pending',
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    checked_in_at TIMESTAMP NULL,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (ticket_type_id) REFERENCES ticket_types(ticket_type_id) ON DELETE CASCADE,
    INDEX idx_event_user (event_id, user_id),
    INDEX idx_registration_status (registration_status),
    INDEX idx_payment_status (payment_status),
    UNIQUE KEY unique_user_event (user_id, event_id, ticket_type_id)
);

-- Create views for common queries
CREATE VIEW event_registrations_view AS
SELECT 
    r.registration_id,
    r.event_id,
    e.event_name,
    r.user_id,
    CONCAT(u.first_name, ' ', u.last_name) AS attendee_name,
    u.email,
    u.phone,
    tt.ticket_name,
    r.quantity,
    r.total_amount,
    r.registration_status,
    r.payment_status,
    r.registered_at,
    r.checked_in_at
FROM registrations r
JOIN events e ON r.event_id = e.event_id
JOIN users u ON r.user_id = u.user_id
JOIN ticket_types tt ON r.ticket_type_id = tt.ticket_type_id;

CREATE VIEW event_statistics_view AS
SELECT 
    e.event_id,
    e.event_name,
    e.status,
    e.start_date,
    COUNT(DISTINCT r.registration_id) AS total_registrations,
    COUNT(DISTINCT CASE WHEN r.registration_status = 'Confirmed' THEN r.registration_id END) AS confirmed_registrations,
    COUNT(DISTINCT CASE WHEN r.registration_status = 'Attended' THEN r.registration_id END) AS attended_count,
    SUM(CASE WHEN r.payment_status = 'Completed' THEN r.total_amount ELSE 0 END) AS total_revenue
FROM events e
LEFT JOIN registrations r ON e.event_id = r.event_id
GROUP BY e.event_id, e.event_name, e.status, e.start_date;