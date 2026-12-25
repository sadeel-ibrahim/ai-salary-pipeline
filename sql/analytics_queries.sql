-- 1. Avg salary by ISO-3
SELECT iso3_code, AVG(salary_usd) AS avg_salary_usd FROM salaries_clean GROUP BY iso3_code;

-- 2. 2024 inflation NULL audit
SELECT iso3_code, inflation_2024 FROM country_economics_2024 WHERE iso3_code IN (CUB,LBN,LKA,SYR);

-- 3. Join salaries with economics
SELECT s.iso3_code, AVG(s.salary_usd) AS avg_salary_usd, e.inflation_2024 FROM salaries_clean s LEFT JOIN country_economics_2024 e ON s.iso3_code = e.iso3_code GROUP BY s.iso3_code, e.inflation_2024;

-- 4. Regional counts
SELECT region_group, COUNT(*) AS cnt FROM dim_country_regions GROUP BY region_group;

-- 5. Quarantine check
SELECT * FROM quarantine_records WHERE LOWER(country_name) LIKE %kosovo%;
