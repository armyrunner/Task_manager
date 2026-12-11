-- Task Table
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY,
    task_name TEXT,
    task_description TEXT,
    category TEXT,
    due_date TEXT,
    start_date TEXT,
    finish_date TEXT,
    status TEXT,
    priority TEXT,
    notes TEXT
    );

-- Completed Task Table				
CREATE TABLE IF NOT EXISTS completed_tasks(
    id INTEGER PRIMARY KEY,
    task_id INTEGER,
    task_name TEXT,
    task_description TEXT,
    category TEXT,
    due_date TEXT,
    start_date TEXT,
    finish_date TEXT,
    status TEXT,
    priority TEXT,
    notes TEXT
    );

CREATE TABLE IF NOT EXISTS goals(
    id INTEGER PRIMARY KEY,
    name TEXT,
    description TEXT,
    type TEXT, -- Short, Mid, Long term 
    target_date TEXT,
    finish_date TEXT,
    status TEXT,
    notes TEXT,

)

CREATE TABLE IF NOT EXISTS completed_goals(
    id INTEGER PRIMARY KEY,
    goals_id INTEGER,
    name TEXT,
    description TEXT,
    type TEXT, -- Short, Mid, Long term 
    target_date TEXT,
    finish_date TEXT,
    status TEXT,
    notes TEXT,

)

-- Column migrations are handled in db.go runMigrations()
-- ALTER TABLE initial_tasks ADD COLUMN category TEXT;
-- ALTER TABLE completed_tasks ADD COLUMN category TEXT;
