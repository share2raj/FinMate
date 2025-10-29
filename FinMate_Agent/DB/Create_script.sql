-- 1. USERS
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    risk_profile ENUM('Conservative', 'Moderate', 'Aggressive') DEFAULT 'Moderate',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. GOALS
CREATE TABLE goals (
    goal_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    goal_name VARCHAR(100) NOT NULL,
    goal_amount DECIMAL(15,2) NOT NULL,
    current_value DECIMAL(15,2) DEFAULT 0,
    target_date DATE,
    category ENUM('Retirement', 'Education', 'Vacation', 'House', 'Other') DEFAULT 'Other',
    status ENUM('Active', 'Completed', 'Paused') DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 3. INVESTMENTS
CREATE TABLE investments (
    investment_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    investment_name VARCHAR(100) NOT NULL,
    investment_type ENUM('Mutual Fund', 'Stock', 'Fixed Deposit', 'Crypto', 'Others') DEFAULT 'Others',
    invested_amount DECIMAL(15,2) NOT NULL,
    current_value DECIMAL(15,2) DEFAULT 0,
    start_date DATE,
    risk_level ENUM('Low', 'Medium', 'High') DEFAULT 'Medium',
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- 4. GOAL ↔ INVESTMENT ALLOCATION
CREATE TABLE goal_investment_allocation (
    id INT AUTO_INCREMENT PRIMARY KEY,
    goal_id INT NOT NULL,
    investment_id INT NOT NULL,
    allocation_percentage DECIMAL(5,2) CHECK (allocation_percentage >= 0 AND allocation_percentage <= 100),
    FOREIGN KEY (goal_id) REFERENCES goals(goal_id),
    FOREIGN KEY (investment_id) REFERENCES investments(investment_id)
);
