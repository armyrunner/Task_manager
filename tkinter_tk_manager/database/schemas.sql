-- Task Table
CREATE TABLE IF NOT EXISTS tasks(
    id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT, -- Work, Home, Church etc..
    due_date TEXT NOT NULL,
    start_date TEXT,
    finish_date TEXT,
    status TEXT, -- Not Started, In Progress, Completed
    priority TEXT, -- Low, Medium, High
    notes TEXT
    );

-- Completed Task Table				
CREATE TABLE IF NOT EXISTS completed_tasks(
    id TEXT PRIMARY KEY NOT NULL,
    task_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT, -- Work, Home, Church etc..
    due_date TEXT NOT NULL,
    start_date TEXT,
    finish_date TEXT,
    status TEXT, -- Not Started, In Progress, Completed
    priority TEXT, -- Low, Medium, High
    notes TEXT
    FORIEGN KEY (task_id) REFERENCES task(id)
    );

CREATE TABLE IF NOT EXISTS goals(
    id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    type TEXT NOT NULL, -- Short, Mid, Long term 
    target_date TEXT NOT NULL,
    start_date TEXT,
    finish_date TEXT,
    status TEXT, -- Not Started, In Progress, Completed
    notes TEXT,

)

CREATE TABLE IF NOT EXISTS completed_goals(
    id TEXT PRIMARY KEY NOT NULL,
    goals_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    type TEXT NOT NULL, -- Short, Mid, Long term 
    target_date TEXT NOT NULL,
    start_date TEXT,
    finish_date TEXT,
    status TEXT, -- Not Started, In Progress, Completed
    notes TEXT,
    FORIEGN KEY (goals_id) REFERENCES goals(id)
)
