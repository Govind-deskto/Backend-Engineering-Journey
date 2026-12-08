from sqlalchemy import select,update,delete
from sqlalchemy.exc import SQLAlchemyError
from database import Task, User
from Security import hash_password,verify_password,create_access_token

from core.logger import logger
import core.exceptions  as exceptions
class UserService:
    def create_user(self, new_user, db):
        new_user['hashed_password'] = hash_password(new_user['hashed_password'])
        # print(new_user['hashed_password'])
        # return None
        new_user = User(**new_user)
        try:
            db.add(new_user)
            db.commit() # error handling here
            return new_user
        except SQLAlchemyError as e:
            db.rollback()
            logger.exception("Database operation failed")
            raise SQLAlchemyError(e)

        except Exception as e:
                logger.exception("Application error")
        
    def authenticate_user(self, user_data, db):
        identify_user_stmt = select(User).where(
            User.username == user_data['username']
        )

        find_user = db.scalars(identify_user_stmt).first()
        if not find_user: 
            logger.warning("Login failed : User Not Found")
            raise exceptions.InvalidCreditional(" user not found in db") 
        
        check_creditional = verify_password(user_data["password"], find_user.hashed_password)
        if not check_creditional:
            logger.warning('Login failed: incorrect password')
            raise exceptions.InvalidCreditional(" incorrect password ") 
            
            
        return {
                    "token": create_access_token(find_user.id),
                    "success": True,
                    "data": {
                        "user_id": find_user.id
                    },
                    "msg": "User verified"
                }

        

        

 

        


class TaskService:

    def add_task(self,db, task,user_id) :
        task['user_id'] = user_id
        print(task)
        try:
            new_task = Task(**task)
            db.add(new_task)
            db.commit()
            print("Added") # logger 
            return new_task
        
        except SQLAlchemyError as e:
            db.rollback()
            logger.exception("task Not Added: Db Operation failed")
            raise
        
        except Exception as e:
            db.rollback()
            logger.exception("Apllication Error")
            raise

    def get_tasks(self,db, user_id):
        try:
            all_task = select(Task).where(Task.user_id == user_id)
            get_all_task   = db.scalars(all_task).all() 
            print(get_all_task)
            return get_all_task
        except SQLAlchemyError as e:
            logger.exception("Fetch task Failed : Task table is empty")
            raise 
        except Exception as e:
            logger.exception("Appliaction  failed")
            raise 
    
    def get_task_by_id(self, id,db, user_id):
            find_user_task_stmt = select(Task).where(Task.id== id, Task.user_id == user_id)
            task = db.scalars(find_user_task_stmt).first()
            return  task
       
        
    
        




    def update_task(self, db, update_task, id, user_id):
        try:
            find_task = self.get_task_by_id(id,db, user_id)

            if find_task is None:
                return False

            stmt = update(Task).where(Task.id == id, Task.user_id == user_id).values(**update_task)

            db.execute(stmt)
            db.commit()
            return True

        except Exception:
            db.rollback()
            logger.exception("Failed to update task")
            raise
        

    def delete_task(self, db, id,user_id):
        try: 
            stmt = delete(Task).where(Task.id == id, Task.user_id == user_id)
            result = db.execute(stmt)
            if result.rowcount ==0:  
                return False
            
            db.commit()
            return True
        except SQLAlchemyError as e:
            db.rollback()
            logger.exception("DB Error : unable to delete")
            raise
    
        except Exception as e:
            db.rollback()
            logger.exception("Application Error")
            raise
    
        
        
        
        


    