from collections import namedtuple

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from .exceptions import NotFoundError
from typing import Type

ExceptionHandlerDesc = namedtuple("ExceptionHandlerDesc", "exceptionType exceptionHandler")
all_exception_handlers: list[ExceptionHandlerDesc] = []

def register_exception_handler(exc_type: Type[BaseException], status_code: int, default_detail: str):
    """
    Регистрирует обработчик для исключения exc_type с указанным статусом и сообщением.
    """
    async def handler(request: Request, exc: BaseException):
        # если у исключения есть detail и это не пустой список например, используем его
        detail = getattr(exc, "detail", None)
        if not detail:
            detail = default_detail
        return JSONResponse(
            status_code=status_code,
            content={"detail": detail}
        )
    all_exception_handlers.append(ExceptionHandlerDesc(exc_type, handler))

# IntegrityError -> 400
register_exception_handler(IntegrityError, 400, "Нарушение уникальности записи или ограничение БД")

# HTTPException -> используем его detail и статус
register_exception_handler(HTTPException, 400, "Ошибка запроса")  # detail будет из exc, если есть

# NotFoundError -> 404
register_exception_handler(NotFoundError, 404, "Объект не найден")

# Любая непредвиденная ошибка -> 500
register_exception_handler(Exception, 500, "Внутренняя ошибка сервера")

