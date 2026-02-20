-- MySQL initialization script for Healthcare AI system

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS healthcare_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE healthcare_ai;

-- Create user if specified
CREATE USER IF NOT EXISTS 'healthcare_user'@'%' IDENTIFIED BY 'healthcare_pass';
GRANT ALL PRIVILEGES ON healthcare_ai.* TO 'healthcare_user'@'%';
FLUSH PRIVILEGES;

-- The tables will be created by SQLAlchemy, but we can add any additional setup here