from fastapi import FastAPI,status
import schemas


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


@app.post('/task', tags=['Task'])
def upload_task(task: schemas.TaskCreate):
    new_task = task.dict()
    print (new_task)
    #service
    ...
    return "recieved"

@app.post('/task', tags=['Task'])
def upload_task(task: schemas.TaskCreate):
    new_task = task.dict()
    print (new_task)
    #service
    ...
    return "recieved"

@app.get('/tasks', tags=['Task'])
def all_tasks():
    #service
    ...

@app.put('/tasks', tags=['Task'])
def update_task(id: int, task: schemas.TaskUpdate):
    update_task = task.model_dump(exclude_unset=True)

    print("updatd")
    return update_task
    #service
    ...


@app.delete('/tasks', tags=['Task'])
def delete_task(id: int):
    print("deleted")
    return None
    #service
    ...


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)