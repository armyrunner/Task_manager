"""Domain models for the productivity manager.

Simple dataclasses so they serialize easily to JSON.
"""

from __future__ import annotations

import sqlite3
import uuid


def dict_factory(cursor,row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

DATABASE = "productivity.db"

class DatabaseManager():

    def __init__(self, db_filename="./productivity.db",sql_file="./schemas.sql"):
        self.db = db_filename
        self.sqlFile = sql_file
        self.conn = self.get_connection()

    def get_connection(self):
        with open(self.sqlFile,'r') as f:
            sql_script = f.read()

        self.conn = sqlite3.connect(self.db)
        self.conn.row_factory = dict_factory

        self.cursor = self.conn.cursor()
        self.cursor.executescript(sql_script)

    def close_db(self):
        if self.conn:
            self.conn.close()

    # ---------------------------------
    # TASK OPERATIONS == INITIAL TASKS 
    # ---------------------------------

    def create_task(self,
        task_name,task_description,category,
        due_date,start_date=None,
        finish_date=None, status="not started",
        priority="low",notes=None):
        task_id = str(uuid.uuid4())
        data = [task_name,task_description,category,due_date,start_date,finish_date,status,priority,notes]

        self.cursor.execute("""
            INSERT INTO tasks(
                id,task_name,task_description,category,due_date,start_date,
                finish_date,status,priority,notes 
            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,data)

        return task_id

    def update_task(self,task_name,task_description,category,
            due_date,start_date,
            finish_date, status,
            priority,notes,task_id):
        data = [task_name,task_description,category,due_date,start_date,finish_date,status,priority,notes,task_id]

        self.cursor.execute("""
            UPDATE tasks SET 
                task_name = ?, task_description, category,= ?,
                due_date = ?, start_date = ?, finish_date = ?
                status = ?, priority = ?, notes = ? WHERE id = ?
        """,data)
        
        self.conn.commit()

    def delete_task(self,task_id):
        try:
            self.cursor.execute("DELETE FROM tasks WHERE id = ?",(task_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"SQLite error during deletion : {e}")
            return False
        
    def get_one_task(self,task_id):
        self.conn.execute("""
            SELECT FROM tasks 
                task_name,task_description,category,due_date,start_date,
                finish_date,status,priority,notes   
            WHERE id = ?
        """,task_id)
        return self.cursor.fetchone()
    
    def get_one_task_category(self,category):
        self.conn.execute("""
            SELECT task_name,task_description,category,due_date,start_date,
                finish_date,status,priority,notes FROM tasks WHERE category = ?
        """,(category,))
        self.cursor.fetchone()

    def get_all_task_category(self,category):
        self.conn.execute("""
            SELECT task_name,task_description,category,due_date,start_date,
                finish_date,status,priority,notes FROM tasks WHERE category = ?
        """,(category,))
        self.cursor.fetchall()
    
    def get_all_tasks(self):
        self.conn.execute("""
             SELECT 
                task_name,task_description,category,due_date,start_date,
                finish_date,status,priority,notes FROM tasks 
        """)
        return self.cursor.fetchall()
    
    def get_task_id(self,task_name):
        self.conn.execute("""
            SELECT id FROM tasks WHERE task_name = ?
        """,(task_name,))
        return self.cursor.fetchone()

    # -----------------------------------
    # TASK OPERATIONS == COMPLETED TASKS 
    # -----------------------------------

    def create_completed_task(self,task_id,
            task_name,task_description,category,
            due_date,start_date=None,
            finish_date=None, status="not started",
            priority="low",notes=None):
        cp_task_id = str(uuid.uuid4())
        data = [cp_task_id,task_id,task_name,task_description,category,due_date,start_date,finish_date,status,priority,notes]

        self.cursor.execute("""
            INSERT INTO completed_tasks(
                id, task_id, task_name, task_description, category, due_date, start_date,
                finish_date, status, priority, notes 
            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,data)

        return task_id

    def update_completed_task(self,task_name,task_description,category,
            due_date,start_date,
            finish_date, status,
            priority,notes,cp_task_id):
        data = [task_name,task_description,category,due_date,start_date,finish_date,status,priority,notes,cp_task_id]

        self.cursor.execute("""
            UPDATE completed_tasks SET 
                task_name = ?, task_description category,= ?,
                due_date = ?, start_date = ?, finish_date = ?
                status = ?, priority = ?, notes = ? WHERE id = ?
        """,data)
        
        self.conn.commit()

    def delete_completed_task(self,cp_task_id):
        try:
            self.cursor.execute("DELETE FROM completed_tasks WHERE id = ?",(cp_task_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"SQLite error during deletion : {e}")
            return False
        
    def get_one_completed_task(self,cp_task_id):
        self.conn.execute("""
            SELECT FROM completed_tasks 
                task_name, task_description, category, due_date, start_date,
                finish_date, status, priority, notes   
            WHERE id = ?
        """,(cp_task_id,))
        return self.cursor.fetchone()
    
    def get_all_completed_tasks(self):
        self.conn.execute("""
             SELECT FROM completed_tasks 
                task_name, task_description, category, due_date, start_date,
                finish_date, status, priority, notes 
        """)
        return self.cursor.fetchall()
    
    def get_completed_task_id(self,task_id,task_name):
        data=[task_id,task_name]
        self.conn.execute("""
            SELECT id FROM completed_tasks WHERE task_id =?, task_name = ?
        """,data)
        return self.cursor.fetchone()
    
    # def get_one_completed_task_category(self,category):
    #     self.conn.execute("""
    #         SELECT task_name,task_description,category,due_date,start_date,
    #             finish_date,status,priority,notes FROM completed_tasks WHERE category = ?
    #     """,(category,))
    #     self.cursor.fetchone()

    # def get_all_completed_task_category(self,category):
    #     self.conn.execute("""
    #         SELECT task_name,task_description,category,due_date,start_date,
    #             finish_date,status,priority,notes FROM completed_tasks WHERE category = ?
    #     """,(category,))
    #     self.cursor.fetchall()

    # -------------------------
    # GOAL OPERATIONS
    # -------------------------

    def create_goals(self,
            name, description, type,
            target_date,finish_date=None,
            status="not started",
            notes=None):
        goal_id = str(uuid.uuid4())
        data = [name,description,type,target_date,finish_date,status,notes]

        self.cursor.execute("""
            INSERT INTO goals(
                id, name, description, type, target_date, finish_date,
                status, notes 
            VALUES(?, ?, ?, ?, ?, ?, ?)
        """,data)

        return goal_id

    def update_goals(self,name,description, type,
            target_date,finish_date,
            status,notes,goal_id):
        data = [name,description,type,target_date,finish_date,finish_date,status,notes,goal_id]

        self.cursor.execute("""
            UPDATE goals SET 
                name = ?, description = ?, type = ?,
                target_date = ?, finish_date = ?,
                status = ?, notes = ? WHERE id = ?
        """,data)
        
        self.conn.commit()

    def delete_goals(self,goal_id):
        try:
            self.cursor.execute("DELETE FROM goals WHERE id = ?",(goal_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"SQLite error during deletion : {e}")
            return False

    def get_one_goal(self,goal_id):

        self.cursor.execute("""
            SELECT name, description, type, target_date, finish_date, status, notes FROM goals WHERE id = ?
        """,(goal_id,))

        return self.cursor.fetchone()
    
    def get_all_goals(self):
        self.cursor.execute("""
            SELECT name, description, type, target_date, finish_date, status, notes FROM goals
        """)
        return self.cursor.fetchall()
    
    def get_goals_by_type(self,type):
        self.cursor.execute("""
            SELECT name, description, target_date, finsih_date, status, notes FROM goals WHERE type = ?
        """,(type,))
        return self.cursor.fetchall()
    
    def get_goal_id(self,name):
        self.cursor.execute('SELECT id FROM goals WHERE name = ?',(name,))
        return self.cursor.fetchone()



    # -------------------------
    # COMPLETED GOAL OPERATIONS
    # -------------------------

    def create_goals(self,goal_id,
            name, description, type,
            target_date,finish_date=None,
            status="not started",
            notes=None):
        cp_goal_id = str(uuid.uuid4())
        data = [cp_goal_id,goal_id,name,description,type,target_date,finish_date,status,notes]

        self.cursor.execute("""
            INSERT INTO completed_goals(
                id, goal_id, name, description, type, target_date, finish_date,
                status, notes 
            VALUES(?, ?, ?, ?, ?, ?, ?)
        """,data)

        return goal_id

    def update_goals(self,goal_id,name,description, type,
            target_date,finish_date,
            status,notes,cp_goal_id):
        data = [goal_id,name,description,type,target_date,finish_date,finish_date,status,notes,cp_goal_id]

        self.cursor.execute("""
            UPDATE completed_goals SET goal_id = ?
                name = ?, description = ?, type = ?,
                target_date = ?, finish_date = ?,
                status = ?, notes = ? WHERE id = ?
        """,data)
        
        self.conn.commit()

    def delete_goals(self,cp_goal_id):
        try:
            self.cursor.execute("DELETE FROM completed_goals WHERE id = ?",(cp_goal_id,))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"SQLite error during deletion : {e}")
            return False

    def get_one_completed_goal(self,cp_goal_id):
        self.cursor.execute("""
            SELECT name, description, type, target_date, finish_date, status, notes FROM completed_goals WHERE id = ?
        """,(cp_goal_id,))

        return self.cursor.fetchone()
    
    def get_all_completed_goals(self):
        self.cursor.execute("""
            SELECT name, description, type, target_date, finish_date, status, notes FROM completed_goals
        """)
        return self.cursor.fetchall()
    
    def get_completed_goals_by_type(self,type):
        self.cursor.execute("""
            SELECT name, description, target_date, finsih_date, status, notes FROM goals WHERE type = ?
        """,(type,))
        return self.cursor.fetchall()
    
    def get_goal_id(self,name):
        self.cursor.execute('SELECT id FROM completed_goals WHERE name = ?',(name,))
        return self.cursor.fetchone()



    # def update_task(task_id: str, **fields):
    #     allowed = {
    #         "title", "description", "due_date",
    #         "priority", "status"
    #     }

    #     updates = {
    #         key: value
    #         for key, value in fields.items()
    #         if key in allowed
    #     }

    #     if not updates:
    #         return

    #     updates["updated_at"] = _now_iso()

    #     assignments = ", ".join(
    #         f"{key} = ?" for key in updates
    #     )

    #     values = list(updates.values()) + [task_id]

    #     with get_connection() as conn:
    #         conn.execute(
    #             f"UPDATE tasks SET {assignments} WHERE id = ?",
    #             values
    #         )


    # # -------------------------
    # # GOAL OPERATIONS
    # # -------------------------

    # def create_goal(
    #     title: str,
    #     description: str = "",
    #     term: str = "short",
    #     target_date: Optional[str] = None,
    #     progress: int = 0
    # ):
    #     now = _now_iso()
    #     goal_id = str(uuid.uuid4())

    #     with get_connection() as conn:
    #         conn.execute("""
    #             INSERT INTO goals (
    #                 id, title, description, term,
    #                 target_date, progress, created_at, updated_at
    #             )
    #             VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    #         """, (
    #             goal_id, title, description, term,
    #             target_date, progress, now, now
    #         ))

    #     return goal_id


    # def get_goals():
    #     with get_connection() as conn:
    #         rows = conn.execute(
    #             "SELECT * FROM goals ORDER BY created_at DESC"
    #         ).fetchall()

    #     return [dict(row) for row in rows]


    # def get_goal(goal_id: str):
    #     with get_connection() as conn:
    #         row = conn.execute(
    #             "SELECT * FROM goals WHERE id = ?",
    #             (goal_id,)
    #         ).fetchone()

    #     return dict(row) if row else None


    # def update_goal(goal_id: str, **fields):
    #     allowed = {
    #         "title", "description", "term",
    #         "target_date", "progress"
    #     }

    #     updates = {
    #         key: value
    #         for key, value in fields.items()
    #         if key in allowed
    #     }

    #     if not updates:
    #         return

    #     updates["updated_at"] = _now_iso()

    #     assignments = ", ".join(
    #         f"{key} = ?" for key in updates
    #     )

    #     values = list(updates.values()) + [goal_id]

    #     with get_connection() as conn:
    #         conn.execute(
    #             f"UPDATE goals SET {assignments} WHERE id = ?",
    #             values
    #         )


    # def delete_goal(goal_id: str):
    #     with get_connection() as conn:
    #         conn.execute(
    #             "DELETE FROM goals WHERE id = ?",
    #             (goal_id,)
    #         )


    # # Initialize database
    # if __name__ == "__main__":
    #     initialize_database()
    #     print("Productivity database initialized!")

