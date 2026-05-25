from collections import defaultdict

from fastapi import WebSocket

from app.schemas import Task, TaskCreate, TaskStatus


class TaskStorage:
    def __init__(self) -> None:
        self.tasks: dict[int, Task] = {}
        self.next_id = 1

    def clear(self) -> None:
        self.tasks.clear()
        self.next_id = 1

    def create(self, payload: TaskCreate, owner_id: int) -> Task:
        task = Task(id=self.next_id, owner_id=owner_id, **payload.model_dump())
        self.tasks[task.id] = task
        self.next_id += 1
        return task

    def list_for_user(
        self,
        owner_id: int,
        status: TaskStatus | None = None,
        min_priority: int | None = None,
    ) -> list[Task]:
        result = [task for task in self.tasks.values() if task.owner_id == owner_id]
        if status is not None:
            result = [task for task in result if task.status == status]
        if min_priority is not None:
            result = [task for task in result if task.priority >= min_priority]
        return result

    def get(self, task_id: int) -> Task | None:
        return self.tasks.get(task_id)

    def delete(self, task_id: int) -> bool:
        return self.tasks.pop(task_id, None) is not None

    def update_status(self, task_id: int, status: TaskStatus) -> Task | None:
        task = self.tasks.get(task_id)
        if task is None:
            return None
        updated = task.model_copy(update={"status": status})
        self.tasks[task_id] = updated
        return updated

    def stats(self) -> dict:
        by_status = {"todo": 0, "in_progress": 0, "done": 0}
        for task in self.tasks.values():
            by_status[task.status] += 1
        return {"total_tasks": len(self.tasks), "by_status": by_status}


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, list[WebSocket]]] = defaultdict(lambda: defaultdict(list))

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room_id][username].append(websocket)
        await self.broadcast(room_id, {"type": "join", "room_id": room_id, "username": username})

    def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        room = self.rooms.get(room_id)
        if room is None:
            return
        connections = room.get(username, [])
        if websocket in connections:
            connections.remove(websocket)
        if not connections:
            room.pop(username, None)
        if not room:
            self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: str, payload: dict) -> None:
        room = self.rooms.get(room_id, {})
        for connections in list(room.values()):
            for websocket in list(connections):
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self.rooms.get(room_id, {}).keys())

    def clear(self) -> None:
        self.rooms.clear()


storage = TaskStorage()
room_manager = RoomManager()
