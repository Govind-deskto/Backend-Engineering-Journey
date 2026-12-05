from sqlalchemy import select,update,delete
from database import Task, User

class UserTask:
    pass

class Taskservice:

    def add_task(self,db, task ):
        new_task = Task(**task)
        try:
            db.add(new_task)
            db.commit()
            task['msg'] = "Added"
            print("Added")
            return task
        except Exception as e:
            print(e)
            db.rollback()
            return e

    def get_tasks(self,db):
        try:
            all_task = select(Task)
            get_all_task   = db.scalars(select(Task)).all() 
            print(get_all_task)
            return get_all_task
        except Exception as e:
            raise Exception(e)
            return "unable to fetch"

    def update_task(self, db, update_task,id):
        find_task = db.get(Task, id)
        if not find_task: return "task not found"
        try:
            update_stmt = update(Task).where(Task.id ==id).values(**update_task)
            db.execute(update_stmt)
            db.commit()
            print(update_task)
            return "updated"
        except Exception as e:
            db.rollback()
            print(f"\nError ji: ", e)

    def delete_task(self, db, id):
        try: 
            task = db.get(Task, id)
            if not task: return "task not found"
            db.delete(task)
            db.commit()
            return "deleted"
        except Exception as e:
            db.rollback()
            print(f"Error ji: ", e)

        if task is  None:
            return "not found"
    
        
        
        
        



    