from fastapi import FastAPI,status,Depends
from database import get_db
import schemas
import Service


app = FastAPI(
    title="Task API",
    version="0.1.0",
    description="Simple CRUD Task & User API",
)


@app.get("/", tags=["Root"])
def root():
    return {"message": "Task API is running"}

@app.get("/health", tags=["Health"], status_code=status.HTTP_200_OK)
def health_check():
    return {"status": "ok"}



TaskService =  Service.Taskservice()

@app.post('/task', tags=['Task'])
def upload_task(task: schemas.TaskCreate, db= Depends(get_db)):
    '''Upload Task'''
    task = task.dict()
    print (task)
    #service
    save_task = TaskService.add_task(db, task)
    return task

@app.get('/tasks', tags=['Task'])
def all_tasks(db = Depends(get_db)):
    '''All task list'''
    #service
    tasks_list = TaskService.get_tasks(db)
    return tasks_list


@app.put('/tasks', tags=['Task'])
def update_task(id: int, task: schemas.TaskUpdate, db = Depends(get_db)):
    '''Update task'''
    update_task = task.model_dump(exclude_unset=True)
    service_task = TaskService.update_task(db,update_task,id)
    res = {"task": update_task, "msg": service_task}
    print("updatd")
    return res

    


@app.delete('/tasks', tags=['Task'])
def delete_task(id: int, db = Depends(get_db)):
    '''Delete Task'''
    # print("deleted")
    # return None
    #service
    delete = TaskService.delete_task(db, id)

    res = {"msg": delete}
    return res



if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)