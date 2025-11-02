
select * from users;
select * from goals;
select * from investments;
select * from goal_investment_allocation;

-- View all goals with current progress
SELECT 
    g.goal_name,
    g.goal_amount,
    g.current_value,
    ROUND((g.current_value / g.goal_amount) * 100, 2) AS progress_percent
FROM goals g
WHERE g.user_id = 1;

-- See total investments linked to each goal
SELECT 
    g.goal_name,
    SUM(i.current_value * (a.allocation_percentage / 100)) AS allocated_value
FROM goals g
JOIN goal_investment_allocation a ON g.goal_id = a.goal_id
JOIN investments i ON a.investment_id = i.investment_id
WHERE g.user_id = 1
GROUP BY g.goal_name;

-- Check all investments and how they’re distributed across goals
SELECT 
    i.investment_name,
    g.goal_name,
    a.allocation_percentage
FROM investments i
JOIN goal_investment_allocation a ON i.investment_id = a.investment_id
JOIN goals g ON a.goal_id = g.goal_id
WHERE i.user_id = 1;
