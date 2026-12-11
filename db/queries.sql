-- Үлгі сұраулар (SQLite). schema.sql алдын ала орындалған болуы керек.

-- 1. Пәндер бойынша орташа қорытынды балл (JOIN + GROUP BY)
SELECT s.name AS subject,
       COUNT(g.id)                  AS grades_count,
       ROUND(AVG(g.final_score), 1) AS avg_final
FROM subjects s
JOIN grades g ON g.subject_id = s.id
GROUP BY s.id, s.name
ORDER BY avg_final DESC;

-- 2. Топтар бойынша орташа балл (JOIN + GROUP BY + HAVING)
SELECT st.group_name,
       COUNT(DISTINCT st.id)        AS students,
       ROUND(AVG(g.final_score), 1) AS avg_final
FROM students st
JOIN grades g ON g.student_id = st.id
GROUP BY st.group_name
HAVING COUNT(g.id) >= 1
ORDER BY avg_final DESC;

-- 3. Әр студент бойынша болжамдар саны, орташа болжам және қауіп саны (JOIN + GROUP BY)
SELECT st.full_name,
       COUNT(p.id)                       AS predictions_count,
       ROUND(AVG(p.predicted_score), 1)  AS avg_predicted,
       SUM(p.risk)                       AS risk_count
FROM students st
JOIN predictions p ON p.student_id = st.id
GROUP BY st.id, st.full_name
ORDER BY avg_predicted;

-- 4. Оқытушылардың жүктемесі: пән саны, кредит қосындысы және орташа балл (3 кестені JOIN + GROUP BY)
SELECT u.username                       AS teacher,
       COUNT(DISTINCT s.id)             AS subjects_count,
       (SELECT SUM(credits) FROM subjects WHERE teacher_id = u.id) AS credits_sum,
       ROUND(AVG(g.final_score), 1)     AS avg_final
FROM users u
JOIN subjects s    ON s.teacher_id = u.id
LEFT JOIN grades g ON g.subject_id = s.id
WHERE u.role = 'teacher'
GROUP BY u.id, u.username
ORDER BY subjects_count DESC;

-- 5. Болжам мен нақты баллдың айырмасы пән бойынша (3 кестені JOIN + GROUP BY)
SELECT s.name AS subject,
       COUNT(*)                                               AS compared,
       ROUND(AVG(ABS(p.predicted_score - g.final_score)), 2)  AS mean_abs_error
FROM predictions p
JOIN grades g   ON g.student_id = p.student_id AND g.subject_id = p.subject_id
JOIN subjects s ON s.id = p.subject_id
GROUP BY s.id, s.name
ORDER BY mean_abs_error;
