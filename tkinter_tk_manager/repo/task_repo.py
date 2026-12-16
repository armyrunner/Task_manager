   
from __future__ import annotations

import sqlite3
import uuid

from typing import List, Optional

TASK_COLUMN = (
    id,task_name,task_description,category,due_date,start_date,
                finish_date,status,priority,notes
)

    # ---------------------------------
    # TASK OPERATIONS == INITIAL TASKS 
    # ---------------------------------
class TaskRepo:
    def __init__(self,db):
        self.db = db

    def create_task(self, task: Task)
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