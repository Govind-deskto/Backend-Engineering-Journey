from fastapi import FastAPI,status,Depends,HTTPException, Response
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from database import get_db
import schemas
import Service
from Security import verify_token


app = FastAPI(
    title="Task API",
    version="0.1.0",
    description="Simple CRUD Task  API",
)


@app.get("/", tags=["Root"])
def root():
    return {"message": "Task API is running"}

@app.get("/health", tags=["Health"], status_code=status.HTTP_200_OK)
def health_check():
    return {"status": "ok"}


#JWT Token verification 
from  jwt.exceptions import InvalidTokenError

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/user/login" ## Token extract first time from login  
)

def get_current_user(token: str =  Depends(oauth2_scheme)):
    # return token
    try:
        return verify_token(token)
    
    except (InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired toke     n",
            headers={"WWW-Authenticate": "Bearer"}
        )

# Users

UserTask = Service.UserService()

@app.post("/user/resgiter", tags=["User"])
def register(user: schemas.UserCreate, db= Depends(get_db)):
     '''save user identity  in database'''
     new_user = user.dict()
     add_user_res = UserTask.create_user(new_user,db)
     return add_user_res

@app.post("/user/login", tags=["User"])
def login_user(user_creditional: OAuth2PasswordRequestForm = Depends(), db= Depends(get_db)):
     '''Login and give Token'''
     user_data = { "username": user_creditional.username, "password": user_creditional.password}
     verified_user = UserTask.authenticate_user(user_data,db)
     
     if not verified_user["success"]:
            raise HTTPException(
                status_code=401,
                detail="Invalid credentials"
            )

     return {
    "access_token": verified_user["token"],
    "token_type": "bearer"
        }

@app.get('/user/current_user', tags=["User"])
def current_user(user = Depends(get_current_user)):
     return {"current_user": user}
    

   
     

     
     

TaskService =  Service.TaskService()


@app.post('/task', tags=['Task'], status_code=status.HTTP_201_CREATED)
def upload_task( task: schemas.TaskCreate ,current_user = Depends( get_current_user), db= Depends(get_db)):
    '''Upload Task'''
    res = task = task.dict()
    # return {"user": current_user, "task": res}
    #service
    try:
        save_task = TaskService.add_task(db, task) # 500 in fail to save in db
        print ("Added")
        res['msg'] = "Added"
        return res
    except Exception as e:
         raise HTTPException(status_code=500, detail="failed to save it")

@app.get('/tasks', tags=['Task'], status_code=status.HTTP_200_OK)
def all_tasks(db = Depends(get_db)):
    '''All task list'''
    #service
                            # 500  in fail of fetching from db
    try:        
        tasks_list = TaskService.get_tasks(db) 
        return tasks_list
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetach tasks")


@app.patch('/tasks', tags=['Task'], status_code=status.HTTP_200_OK)
def update_task(id: int, task: schemas.TaskUpdate, db = Depends(get_db)):
    '''Update task'''
    res = update_task = task.model_dump(exclude_unset=True)
    if not update_task : 
        raise HTTPException(status_code=400, detail="no fields provide to update")
    find_task_to_update = TaskService.get_task_by_id(id,db)
    if find_task_to_update is None:
        raise HTTPException(status_code=404, detail=f"Task {id} not found")

    try: 
        service_task = TaskService.update_task(db,update_task,id) 
        res['msg'] = "Updated"
        print("updatd")
        return res
    except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update task")
    
        

    


@app.delete(
    "/tasks",
    tags=["Task"],
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task(id: int, db=Depends(get_db)):

    find_task = TaskService.get_task_by_id(id, db)

    if find_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found "
        )

    try: 
        TaskService.delete_task(db, id)  #500 in db fail
        return Response(status_code=204)
    except Exception as e:
            raise HTTPException(status_code=500, detail="unable to delete")
    

    




if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)