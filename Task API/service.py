from sqlalchemy import select,update,delete
from database import Task, User
from Security import hash_password,verify_password,create_access_token


class UserService:
    def create_user(self, new_user, db):
        new_user['hashed_password'] = hash_password(new_user['hashed_password'])
        # print(new_user['hashed_password'])
        # return None
        user = User(**new_user)
        try:
            db.add(user)
            db.commit() # error handling here
            res = { "user is created"}
            return res
        except Exception as e:
            raise Exception(e)

    def authenticate_user(self, user_data, db):
        identify_user_stmt = select(User).where(
            User.username == user_data['username']
        )

        find_user = db.scalars(identify_user_stmt).first()
        if not find_user: 
            print("user not found")
            return {"success": False, "msg": "username not found " }
        
        check_creditional = verify_password(user_data["password"], find_user.hashed_password)
        if not check_creditional:
            print("password is incorrect")
            return {"success": False, "msg": "password is incorrect" }
            
        return {
                    "token": create_access_token(find_user.id),
                    "success": True,
                    "data": {
                        "user_id": find_user.id
                    },
                    "msg": "User verified"
                }

        

        

 

        


class TaskService:

    def add_task(self,db, task ):
        new_task = Task(**task)
        try:
            db.add(new_task)
            db.commit()
            task['msg'] = "Added"
            print("Added")
            return task
        except Exception as e:
            db.rollback()
            raise Exception (e)

    def get_tasks(self,db):
        try:
            all_task = select(Task)
            get_all_task   = db.scalars(select(Task)).all() 
            print(get_all_task)
            return get_all_task
        except Exception as e:
            raise Exception(e)
    
    def get_task_by_id(self, id,db):
        return  db.get(Task, id)
        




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
            raise Exception(e)

    def delete_task(self, db, id):
        try: 
            task = db.get(Task, id)
            db.delete(task)
            db.commit()
            return "deleted"
        except Exception as e:
            db.rollback()
            raise Exception(e)
    
        
        
        
        



    