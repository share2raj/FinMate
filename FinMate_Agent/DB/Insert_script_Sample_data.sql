-- Insert demo user
INSERT INTO users (name, email, phone, risk_profile)
VALUES ('Raj Kumar', 'raj.kumar@example.com', '9876543210', 'Moderate');

-- Insert sample goals
INSERT INTO goals (user_id, goal_name, goal_amount, current_value, target_date, category)
VALUES
(1, 'Buy a Dream Car', 1000000, 250000, '2026-12-31', 'Other'),
(1, 'Child Education Fund', 1500000, 400000, '2030-06-30', 'Education');

-- Insert sample investments
INSERT INTO investments (user_id, investment_name, investment_type, invested_amount, current_value, start_date, risk_level)
VALUES
(1, 'Axis Bluechip Fund', 'Mutual Fund', 150000, 175000, '2023-01-15', 'Medium'),
(1, 'SBI Equity Fund', 'Mutual Fund', 200000, 220000, '2022-10-01', 'Medium'),
(1, 'HDFC Fixed Deposit', 'Fixed Deposit', 300000, 310000, '2024-01-01', 'Low');

-- Link investments to goals with allocation %
INSERT INTO goal_investment_allocation (goal_id, investment_id, allocation_percentage)
VALUES
-- Car Goal
(1, 1, 40.00),
(1, 2, 30.00),
(1, 3, 30.00),
-- Child Education Goal
(2, 1, 30.00),
(2, 2, 50.00),
(2, 3, 20.00);
