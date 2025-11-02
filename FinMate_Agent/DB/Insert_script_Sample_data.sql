-- 👤 USERS TABLE
INSERT INTO users (user_id, name, email, created_at)
VALUES
(101, 'Raj Kumar', 'raj.kumar@example.com', NOW()),
(102, 'Priya Sharma', 'priya.sharma@example.com', NOW());

-- 🎯 GOALS TABLE
INSERT INTO goals (
    goal_id, user_id, goal_name, goal_amount, current_value, monthly_contribution, target_date, created_at
) VALUES
(1, 101, 'Buy Dream Car', 1000000, 250000, 5000, '2026-12-31', NOW()),
(2, 101, 'Buy a New House', 5000000, 1200000, 25000, '2030-06-30', NOW()),
(3, 101, 'Child Education Fund', 2000000, 400000, 10000, '2029-03-31', NOW()),
(4, 101, 'Europe Vacation', 500000, 100000, 8000, '2027-06-30', NOW()),
(5, 102, 'Retirement Corpus', 10000000, 3000000, 15000, '2045-12-31', NOW());

-- 💰 INVESTMENTS TABLE
INSERT INTO investments (
    user_id, investment_name, investment_type, invested_amount, current_value, start_date, risk_level
) VALUES
-- Raj Kumar’s investments
(101, 'HDFC Equity Fund', 'Mutual Fund', 120000.00, 150000.00, '2023-05-10', 'High'),
(101, 'SBI Fixed Deposit', 'Fixed Deposit', 100000.00, 105000.00, '2022-09-01', 'Low'),
(101, 'Axis Bluechip Fund', 'Mutual Fund', 180000.00, 200000.00, '2023-01-15', 'Medium'),
(101, 'Bitcoin Wallet', 'Crypto', 80000.00, 95000.00, '2024-03-10', 'High'),

-- Priya Sharma’s investments
(102, 'ICICI Balanced Advantage Fund', 'Mutual Fund', 250000.00, 280000.00, '2022-11-20', 'Medium'),
(102, 'LIC Policy – Endowment Plan', 'Others', 300000.00, 310000.00, '2021-04-10', 'Low'),
(102, 'EPF Account', 'Fixed Deposit', 500000.00, 550000.00, '2020-01-01', 'Low');

-- 🔗 GOAL ↔ INVESTMENT ALLOCATION
INSERT INTO goal_investment_allocation (
    goal_id, investment_id, allocation_percentage
) VALUES
-- 🚗 Dream Car (Goal 1)
(1, 1, 60.00),
(1, 2, 40.00),

-- 🏠 New House (Goal 2)
(2, 3, 50.00),
(2, 2, 25.00),
(2, 4, 25.00),

-- 🎓 Child Education (Goal 3)
(3, 3, 70.00),
(3, 1, 30.00),

-- 🌴 Europe Vacation (Goal 4)
(4, 2, 100.00),

-- 👩‍💼 Retirement Corpus (Goal 5 – Priya)
(5, 5, 40.00),
(5, 6, 30.00),
(5, 7, 30.00);
