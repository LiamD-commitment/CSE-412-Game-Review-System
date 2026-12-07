SELECT r.reviewid, u.username, g.title,
		r.rating, r.comment, r.reviewdate
FROM review r
JOIN users u ON r.userid = u.userid
JOIN game g ON r.gameid = g.gameid;

SELECT g.gameid, g.title, AVG(r.rating) AS average_rating
FROM game g
JOIN review r ON g.gameid = r.gameid
GROUP BY g.gameid, g.title;

INSERT INTO review
(rating, comment, reviewdate, userid, gameid)
VALUES (5, 'Really good game', CURRENT_DATE, 1, 3)
RETURNING reviewid;

UPDATE review
SET rating = 4, comment = 'Good game but pretty difficult'
WHERE reviewid = 2;

DELETE FROM review 
WHERE reviewid =8;

SELECT gameid, title, releasedate, description
FROM game
ORDER BY title;

SELECT userid, username
FROM users 
ORDER BY username;

SELECT g.gameid, g.title, ge.genrename
FROM game g
JOIN game_genre gg ON g.gameid = gg.gameid
JOIN genre ge ON gg.genreid = ge.genreid
ORDER BY g.title;

SELECT g.gameid, g.title, d.developername
FROM game g
JOIN developer_game dg ON g.gameid = dg.gameid
JOIN developer d ON dg.developerid = d.developerid 
ORDER BY g.title;

SELECT *
FROM game
WHERE title ILIKE '%Minecraft%';

SELECT r.reviewid, u.username, r.rating,
	   r.comment, r.reviewdate
FROM review r
JOIN users u ON r.userid = u.userid
WHERE r.gameid = 1
ORDER By r.reviewdate DESC;

SELECT g.gameid, g.title, 
		COUNT(r.reviewid) AS total_reviews,
		ROUND(AVG(r.rating), 2) AS average_rating
FROM game g
LEFT JOIN review r ON g.gameid = r.gameid
GROUP BY g.gameid, g.title
ORDER BY average_rating DESC NULLS LAST;