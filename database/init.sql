-- MySQL initialization script for Healthcare AI system

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS healthcare_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE healthcare_ai;

-- User creation is handled by Docker MYSQL_USER / MYSQL_PASSWORD env vars.
-- Do NOT hardcode credentials here.

-- The tables will be created by SQLAlchemy, but we can add any additional setup here