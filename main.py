from fastapi import FastAPI,status,Depends,HTTPException
from database import get_db
import schemas
import Service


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



TaskService =  Service.Taskservice()

@app.post('/task', tags=['Task'], status_code=status.HTTP_201_CREATED)
def upload_task(task: schemas.TaskCreate, db= Depends(get_db)):
    '''Upload Task'''
    res = task = task.dict()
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
        raise HTTPException(status_code=404, detail="Item not found")
    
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
    status_code=status.HTTP_200_OK
)
def delete_task(id: int, db=Depends(get_db)):

    find_task = TaskService.get_task_by_id(id, db)

    if find_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    try: 
        TaskService.delete_task(db, id)  #500 in db fail
        res = {"msg": f"task {id} is deleted "}
        return res
    except Exception as e:
            raise HTTPException(status_code=500, detail="unable to delete")
    

    




if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)