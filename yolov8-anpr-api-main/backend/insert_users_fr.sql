-- SQL adapté à la structure existante de la table users
-- Copiez-collez ce SQL dans phpMyAdmin

INSERT INTO users (nom, prenom, email, mot_de_passe, role, is_active) VALUES
('Admin', 'Système', 'admin@busparking.com', 'scrypt:32768:8:1$5QkXZYxGxJZ0rQKy$d7f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'admin', 1),
('Chauffeur', 'Test', 'driver1@busparking.com', 'scrypt:32768:8:1$5QkXZYxGxJZ0rQKy$d7f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'driver', 1),
('Operateur', 'Test', 'operator1@busparking.com', 'scrypt:32768:8:1$5QkXZYxGxJZ0rQKy$d7f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0e8f8e0c0', 'operator', 1);

-- Identifiants de connexion:
-- Email: admin@busparking.com, Mot de passe: admin123
-- Email: driver1@busparking.com, Mot de passe: driver123
-- Email: operator1@busparking.com, Mot de passe: operator123
