import json
import memory

# JSON Schema definitions for the Groq API
tool_definitions = [
    {
        "type": "function",
        "function": {
            "name": "add_task",
            "description": "Add a new task to the to-do list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The title or description of the task."
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "The priority level of the task."
                    },
                    "due_date": {
                        "type": "string",
                        "description": "The due date of the task, if any (e.g., 'tomorrow', '2023-12-01')."
                    }
                },
                "required": ["title", "priority"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Delete a task from the to-do list by its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to delete."
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Update an existing task in the to-do list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to update."
                    },
                    "title": {
                        "type": "string",
                        "description": "The new title of the task."
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "The new priority level."
                    },
                    "due_date": {
                        "type": "string",
                        "description": "The new due date."
                    },
                    "done": {
                        "type": "boolean",
                        "description": "Whether the task is completed."
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_tasks",
            "description": "Get a list of tasks, optionally filtered by status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filter": {
                        "type": "string",
                        "enum": ["all", "done", "pending"],
                        "description": "The filter to apply to the task list."
                    }
                },
                "required": ["filter"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_done",
            "description": "Mark a task as completed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to mark as done."
                    }
                },
                "required": ["task_id"]
            }
        }
    }
]

def execute_tool(tool_call):
    """Executes the tool call and returns the result as a string."""
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)
    
    try:
        if name == "add_task":
            result = memory.add_task(
                title=args.get("title"),
                priority=args.get("priority", "medium"),
                due_date=args.get("due_date")
            )
            return json.dumps({"status": "success", "task": result})
            
        elif name == "delete_task":
            success = memory.delete_task(args.get("task_id"))
            if success:
                return json.dumps({"status": "success", "message": f"Task {args.get('task_id')} deleted."})
            else:
                return json.dumps({"status": "error", "message": f"Task {args.get('task_id')} not found."})
                
        elif name == "update_task":
            result = memory.update_task(
                task_id=args.get("task_id"),
                title=args.get("title"),
                priority=args.get("priority"),
                due_date=args.get("due_date"),
                done=args.get("done")
            )
            if result:
                return json.dumps({"status": "success", "task": result})
            else:
                return json.dumps({"status": "error", "message": f"Task {args.get('task_id')} not found."})
                
        elif name == "list_tasks":
            tasks = memory.list_tasks(args.get("filter", "all"))
            return json.dumps({"status": "success", "tasks": tasks})
            
        elif name == "mark_done":
            result = memory.mark_done(args.get("task_id"))
            if result:
                return json.dumps({"status": "success", "task": result})
            else:
                return json.dumps({"status": "error", "message": f"Task {args.get('task_id')} not found."})
        else:
            return json.dumps({"status": "error", "message": f"Unknown tool: {name}"})
    except Exception as e:
        return json.dumps({"status": "error", "message": str(e)})
