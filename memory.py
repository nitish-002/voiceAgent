import time
from typing import List, Dict, Optional, Any

# In-memory storage for the todo list
# Format: { "id": int, "title": str, "priority": str, "due_date": str|None, "done": bool, "created_at": float }
todo_db: List[Dict[str, Any]] = []
_next_id = 1

def add_task(title: str, priority: str = "medium", due_date: Optional[str] = None) -> Dict[str, Any]:
    global _next_id
    task = {
        "id": _next_id,
        "title": title,
        "priority": priority,
        "due_date": due_date,
        "done": False,
        "created_at": time.time()
    }
    todo_db.append(task)
    _next_id += 1
    return task

def delete_task(task_id: int) -> bool:
    global todo_db
    initial_len = len(todo_db)
    todo_db = [t for t in todo_db if t["id"] != task_id]
    return len(todo_db) < initial_len

def update_task(task_id: int, title: Optional[str] = None, priority: Optional[str] = None, due_date: Optional[str] = None, done: Optional[bool] = None) -> Optional[Dict[str, Any]]:
    for task in todo_db:
        if task["id"] == task_id:
            if title is not None:
                task["title"] = title
            if priority is not None:
                task["priority"] = priority
            if due_date is not None:
                task["due_date"] = due_date
            if done is not None:
                task["done"] = done
            return task
    return None

def list_tasks(filter_status: str = "all") -> List[Dict[str, Any]]:
    if filter_status == "done":
        return [t for t in todo_db if t["done"]]
    elif filter_status == "pending":
        return [t for t in todo_db if not t["done"]]
    return todo_db

def mark_done(task_id: int) -> Optional[Dict[str, Any]]:
    return update_task(task_id, done=True)

def get_todo_snapshot() -> str:
    if not todo_db:
        return "The to-do list is currently empty."
    
    snapshot = "Current To-Do List:\n"
    for task in todo_db:
        status = "[x]" if task["done"] else "[ ]"
        due = f" (Due: {task['due_date']})" if task["due_date"] else ""
        snapshot += f"{task['id']}. {status} {task['title']} - Priority: {task['priority']}{due}\n"
    return snapshot
