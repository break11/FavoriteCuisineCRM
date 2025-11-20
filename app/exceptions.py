from fastapi import HTTPException

# Кастомная ошибка CRUD (пример)
class NotFoundError(HTTPException):
    """Вызывается, если объект не найден в базе."""
    def __init__(self, _id: int):
        super().__init__(status_code=404, detail=f"Объект с id={_id} не найден")
