-- Normalised schema for the REST API Data Fetcher (MySQL).
-- users is the parent table; posts references it, so each author is
-- stored once instead of being repeated on every post.

CREATE DATABASE IF NOT EXISTS api_data;
USE api_data;

CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    username VARCHAR(100),
    email VARCHAR(255) NOT NULL,
    city VARCHAR(100),
    company_name VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS posts (
    id INT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(500) NOT NULL,
    body TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
