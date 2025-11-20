from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import NoResultFound
from typing import Type
from pydantic import BaseModel
from .exceptions import NotFoundError
from sqlalchemy.orm import DeclarativeBase

def create_crud_router(
    model: DeclarativeBase,
    schema_read: Type[BaseModel],
    schema_create: Type[BaseModel],
    schema_update: Type[BaseModel],
    schema_patch: Type[BaseModel],
    db_dep,
    prefix: str
):
    router = APIRouter(prefix=prefix, tags=[prefix.strip("/")])

    # --- GET / ---
    @router.get("/", response_model=list[schema_read])
    async def list_items(db: AsyncSession = Depends(db_dep)):
        result = await db.execute(select(model))
        return result.scalars().all()

    # --- GET /{id} ---
    @router.get("/{item_id}", response_model=schema_read)
    async def get_item(item_id: int, db: AsyncSession = Depends(db_dep)):
        result = await db.execute(select(model).where(model.id == item_id))
        obj = result.scalar_one_or_none()
        if not obj:
            raise NotFoundError(item_id)
        return obj

    # --- POST / ---
    @router.post("/", response_model=schema_read)
    async def create_item(data: schema_create, db: AsyncSession = Depends(db_dep)):
        obj = model(**data.dict())
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    # --- PUT /{id} ---
    @router.put("/{item_id}", response_model=schema_read)
    async def update_item(item_id: int, data: schema_update, db: AsyncSession = Depends(db_dep)):
        result = await db.execute(select(model).where(model.id == item_id))
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        for k, v in data.dict().items():
            setattr(obj, k, v)
        await db.commit()
        await db.refresh(obj)
        return obj

    # --- PATCH /{id} ---
    @router.patch("/{item_id}", response_model=schema_read)
    async def patch_item(item_id: int, data: schema_patch, db: AsyncSession = Depends(db_dep)):
        result = await db.execute(select(model).where(model.id == item_id))
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        update_data = data.dict(exclude_unset=True)
        for k, v in update_data.items():
            setattr(obj, k, v)
        await db.commit()
        await db.refresh(obj)
        return obj

    # --- DELETE /{id} ---
    @router.delete("/{item_id}")
    async def delete_item(item_id: int, db: AsyncSession = Depends(db_dep)):
        result = await db.execute(select(model).where(model.id == item_id))
        obj = result.scalar_one_or_none()
        if not obj:
            raise HTTPException(status_code=404, detail=f"{model.__name__} not found")
        await db.delete(obj)
        await db.commit()
        return {"status": "deleted"}

    return router
