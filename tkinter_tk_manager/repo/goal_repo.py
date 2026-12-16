
from __future__ import annotations

import sqlite3
import uuid

GOALS_COLUMNS = (

)

    # -------------------------
    # GOAL OPERATIONS
    # -------------------------

class GoalRepo:

    def __init__(self,db):
        self.db = db
        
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