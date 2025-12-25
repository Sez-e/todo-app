from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from bson import ObjectId
import os

app = FastAPI()

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(MONGO_URL)
db = client["todo_db"]
collection = db["todos"]


def todo_serializer(todo):
    return {
        "id": str(todo["_id"]),
        "title": todo["title"],
        "completed": todo["completed"]
    }


@app.get("/todos")
def get_todos():
    todos = collection.find()
    return [todo_serializer(todo) for todo in todos]


@app.post("/todos")
def create_todo(todo: dict):
    result = collection.insert_one({
        "title": todo["title"],
        "completed": False
    })
    return {"id": str(result.inserted_id)}


@app.get("/todos/{id}")
def get_todo(id: str):
    todo = collection.find_one({"_id": ObjectId(id)})
    if not todo:
        raise HTTPException(status_code=404, detail="Not found")
    return todo_serializer(todo)


@app.put("/todos/{id}")
def update_todo(id: str, todo: dict):
    result = collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": todo}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "updated"}


@app.delete("/todos/{id}")
def delete_todo(id: str):
    result = collection.delete_one({"_id": ObjectId(id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Not found")
    return {"status": "deleted"}

