-- Sample Data for Event Registration System
-- Updated with 10-digit phone numbers

USE event_registration_system;

-- Insert sample users with 10-digit phone numbers
INSERT INTO users (first_name, last_name, email, password, phone, organization, role, is_active) VALUES
-- Admin user (password: Admin123!)
('Admin', 'User', 'admin@eventconnect.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9876543210', 'EventConnect', 'Admin', TRUE),

-- Coordinator users (password: Coord123!)
('Sarah', 'Johnson', 'coordinator@techcorp.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9123456789', 'TechCorp Inc', 'Coordinator', TRUE),
('Michael', 'Chen', 'michael.chen@innovate.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9234567890', 'Innovate Solutions', 'Coordinator', TRUE),

-- Attendee users (password: User123!)
('John', 'Doe', 'john.doe@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9345678901', 'Tech Solutions', 'Attendee', TRUE),
('Emily', 'Davis', 'emily.davis@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9456789012', NULL, 'Attendee', TRUE),
('Robert', 'Wilson', 'robert.wilson@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9567890123', 'Design Studio', 'Attendee', TRUE),
('Lisa', 'Anderson', 'lisa.anderson@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9678901234', NULL, 'Attendee', TRUE),
('David', 'Martinez', 'david.martinez@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5eoKZH.HL0w9q', '9789012345', 'Marketing Pro', 'Attendee', TRUE);

-- Insert sample events
INSERT INTO events (event_name, description, category, location, start_date, end_date, start_time, end_time, capacity, status, created_by) VALUES
('Tech Innovation Summit 2024', 'Join us for the biggest technology innovation conference of the year. Network with industry leaders and discover cutting-edge technologies.', 'Conference', 'San Francisco Convention Center', '2024-06-15', '2024-06-17', '09:00:00', '18:00:00', 500, 'Published', 2),

('Python Workshop for Beginners', 'Learn Python programming from scratch in this intensive 2-day workshop. Perfect for beginners with no prior coding experience.', 'Workshop', 'TechHub Downtown', '2024-05-20', '2024-05-21', '10:00:00', '16:00:00', 30, 'Published', 2),

('Digital Marketing Webinar', 'Master the latest digital marketing strategies and tools. Learn SEO, social media marketing, and content creation from experts.', 'Webinar', 'Online - Zoom', '2024-05-10', '2024-05-10', '14:00:00', '16:00:00', 200, 'Published', 3),

('Annual Business Networking Event', 'Connect with entrepreneurs, investors, and business leaders. Expand your professional network and explore collaboration opportunities.', 'Networking', 'Grand Hotel Ballroom', '2024-07-01', '2024-07-01', '18:00:00', '21:00:00', 150, 'Published', 2),

('AI & Machine Learning Seminar', 'Explore the latest developments in artificial intelligence and machine learning. Featuring presentations from leading researchers.', 'Seminar', 'University Auditorium', '2024-06-05', '2024-06-06', '09:00:00', '17:00:00', 100, 'Published', 3),

('Startup Pitch Competition', 'Watch innovative startups pitch their ideas to a panel of investors. Great opportunity for entrepreneurs and investors alike.', 'Conference', 'Innovation Hub', '2024-08-15', '2024-08-15', '13:00:00', '18:00:00', 200, 'Draft', 2);

-- Insert ticket types for events
INSERT INTO ticket_types (event_id, ticket_name, price, quantity_available, description) VALUES
-- Tech Innovation Summit
(1, 'Early Bird', 299.00, 100, 'Early bird special - Save $100!'),
(1, 'Regular', 399.00, 300, 'Standard conference pass'),
(1, 'VIP', 799.00, 50, 'VIP access with exclusive networking sessions'),

-- Python Workshop
(2, 'Student', 49.00, 15, 'Student discount ticket (ID required)'),
(2, 'Professional', 99.00, 15, 'Professional rate'),

-- Digital Marketing Webinar
(3, 'Free', 0.00, 200, 'Free webinar access'),

-- Networking Event
(4, 'Standard', 75.00, 150, 'Standard entry'),

-- AI Seminar
(5, 'Academic', 50.00, 50, 'For students and academics'),
(5, 'Industry', 150.00, 50, 'For industry professionals'),

-- Startup Pitch
(6, 'Attendee', 25.00, 150, 'General attendee'),
(6, 'Entrepreneur', 50.00, 50, 'For startup founders');

-- Insert sample registrations
INSERT INTO registrations (event_id, user_id, ticket_type_id, quantity, total_amount, registration_status, payment_status) VALUES
-- Tech Innovation Summit registrations
(1, 4, 1, 1, 299.00, 'Confirmed', 'Completed'),
(1, 5, 2, 1, 399.00, 'Confirmed', 'Completed'),
(1, 6, 3, 1, 799.00, 'Confirmed', 'Completed'),

-- Python Workshop registrations
(2, 4, 4, 1, 49.00, 'Confirmed', 'Completed'),
(2, 7, 5, 1, 99.00, 'Confirmed', 'Completed'),

-- Digital Marketing Webinar registrations
(3, 4, 6, 1, 0.00, 'Confirmed', 'Completed'),
(3, 5, 6, 1, 0.00, 'Confirmed', 'Completed'),
(3, 6, 6, 1, 0.00, 'Confirmed', 'Completed'),
(3, 8, 6, 1, 0.00, 'Confirmed', 'Completed'),

-- Networking Event registrations
(4, 5, 7, 1, 75.00, 'Confirmed', 'Completed'),
(4, 6, 7, 1, 75.00, 'Pending', 'Pending'),

-- AI Seminar registrations
(5, 4, 8, 1, 50.00, 'Confirmed', 'Completed'),
(5, 8, 9, 1, 150.00, 'Confirmed', 'Completed');

-- Display summary
SELECT 'Database populated successfully!' AS Message;
SELECT COUNT(*) AS Total_Users FROM users;
SELECT COUNT(*) AS Total_Events FROM events;
SELECT COUNT(*) AS Total_Registrations FROM registrations;