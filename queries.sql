-- Example queries over the ingested data (MySQL, database api_data).
USE api_data;

-- 1. How many posts does each user have? (JOIN + GROUP BY + aggregation)
SELECT u.name, COUNT(p.id) AS post_count
FROM users u
JOIN posts p ON p.user_id = u.id
GROUP BY u.id, u.name
ORDER BY post_count DESC;

-- 2. Users whose post count is above the average (subquery)
SELECT u.name, COUNT(p.id) AS post_count
FROM users u
JOIN posts p ON p.user_id = u.id
GROUP BY u.id, u.name
HAVING COUNT(p.id) > (
    SELECT AVG(cnt) FROM (SELECT COUNT(*) AS cnt FROM posts GROUP BY user_id) t
);

-- 3. Search post titles by keyword
SELECT p.id, u.name AS author, p.title
FROM posts p
JOIN users u ON u.id = p.user_id
WHERE p.title LIKE '%qui%';

-- 4. Posts per company (join through the flattened company field)
SELECT u.company_name, COUNT(p.id) AS total_posts
FROM users u
JOIN posts p ON p.user_id = u.id
GROUP BY u.company_name
ORDER BY total_posts DESC;
