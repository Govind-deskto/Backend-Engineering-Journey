from fastapi import FastAPI,status,Depends,HTTPException
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm
from database import get_db
import schemas
import Service
from Security import verify_token
import core.exceptions as excepetions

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
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

# Users

UserTask = Service.UserService()

@app.post("/user/resgiter", tags=["User"])
def register(user: schemas.UserCreate, db= Depends(get_db)):
     '''save user identity  in database'''
     new_user = user.dict()
     try:
        new_user = UserTask.create_user(new_user,db)
        return  {"user_id": new_user.id}
     except Exception as e:
           raise HTTPException(status_code=500, detail="Unable to signup Try another username and email ")
     

@app.post("/user/login", tags=["User"])
def login_user(user_creditional: OAuth2PasswordRequestForm = Depends(), db= Depends(get_db)):
    '''Login and give Token'''
    user_data = { "username": user_creditional.username, "password": user_creditional.password}
    try:
        verified_user = UserTask.authenticate_user(user_data,db)

    except excepetions.InvalidCreditional as e:
         raise HTTPException(
                status_code=401,
                detail="Invalid credentials"
            )
    except Exception as e:
         raise HTTPException(
                         status_code=500,
                         detail="Login Failed"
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
    task_body = task = task.model_dump()
    # task_body.pop('title', None)
    # return {"user": current_user, "task": res}
    #service
    try:
        res = TaskService.add_task(db, task_body, current_user) # 500 in fail to save in db
        return  {"task_id": res.id}
    
    except Exception as e:         
          raise HTTPException(status_code=500, detail="failed to save it")

@app.get('/tasks', tags=['Task'], status_code=status.HTTP_200_OK)
def all_tasks(current_user = Depends(get_current_user) ,db = Depends(get_db)):
    '''All task list'''
    #service
                            # 500  in fail of fetching from db
    try:        
        tasks_list = TaskService.get_tasks(db, user_id=current_user) 
        return tasks_list
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")


@app.patch('/tasks', tags=['Task'], status_code=status.HTTP_200_OK)
def update_task(id: int, task: schemas.TaskUpdate,current_user=  Depends(get_current_user), db = Depends(get_db)):
    '''Update task'''
    update_task = task.model_dump(exclude_unset=True)

    if not update_task:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        service_task = TaskService.update_task(db, update_task, id, user_id=current_user)

        if not service_task:
            raise HTTPException(status_code=404, detail="Task not found")

    except HTTPException: 
         raise
    
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to update task")


    return JSONResponse(status_code=200, content=f"task {id} updated")

    


@app.delete(
    "/tasks",
    tags=["Task"],
    status_code=status.HTTP_200_OK
)
def delete_task(id: int, current_user=Depends(get_current_user), db=Depends(get_db)):

    try: 
    
        result = TaskService.delete_task(db, id,current_user)  #500 in db fail
        if not result:
                raise HTTPException(status_code=404, detail='Task not found')
        return JSONResponse(status_code=200, content=f"task {id} deleted")
    
    except HTTPException as e:
        raise
    
    except Exception as e:
            raise HTTPException(status_code=500, detail="unable to delete")
            


    




if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)