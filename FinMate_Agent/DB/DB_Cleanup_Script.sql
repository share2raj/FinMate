-- Switch to your database
USE finmate_db;

-- Disable foreign key checks to avoid dependency errors
SET FOREIGN_KEY_CHECKS = 0;

-- 🧹 Clear data from dependent tables first
DELETE FROM finmate_db.goal_investment_allocation;
DELETE FROM finmate_db.investments;
DELETE FROM finmate_db.goals;
DELETE FROM finmate_db.users;

-- ✅ Re-enable foreign key checks
SET FOREIGN_KEY_CHECKS = 1;

-- Optional: Reset auto-increment counters for cleaner test data
ALTER TABLE finmate_db.users AUTO_INCREMENT = 1;
ALTER TABLE finmate_db.goals AUTO_INCREMENT = 1;
ALTER TABLE finmate_db.investments AUTO_INCREMENT = 1;
ALTER TABLE finmate_db.goal_investment_allocation AUTO_INCREMENT = 1;

-- Verify cleanup
SELECT 
    (SELECT COUNT(*) FROM finmate_db.users) AS user_count,
    (SELECT COUNT(*) FROM finmate_db.goals) AS goal_count,
    (SELECT COUNT(*) FROM finmate_db.investments) AS investment_count,
    (SELECT COUNT(*) FROM finmate_db.goal_investment_allocation) AS goal_investment_count;
