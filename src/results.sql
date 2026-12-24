SELECT a.pid, g.won
FROM appearance AS a
JOIN game AS g ON g.sid = a.sid AND g.num = a.num
WHERE g.won IS NOT NULL
ORDER BY a.sid, a.num, a.role;
