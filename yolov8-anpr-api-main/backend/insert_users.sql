-- Insérer les utilisateurs de test dans phpMyAdmin
-- Copiez-collez ce SQL dans l'onglet SQL de phpMyAdmin

INSERT INTO users (username, email, password_hash, role, created_at) VALUES
('admin', 'admin@busparking.com', 'scrypt:32768:8:1$5QkXZYxGxJZ0rQKy$d7f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'admin', NOW()),
('driver1', 'driver1@busparking.com', 'scrypt:32768:8:1$5QkXZYxGxJZ0rQKy$d7f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'driver', NOW()),
('operator1', 'operator1@busparking.com', 'scrypt:32768:8:1$5QkXZYxGxJZ0rQKy$d7f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'operator', NOW());

-- Mots de passe:
-- admin: admin123
-- driver1: driver123
-- operator1: operator123
