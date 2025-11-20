from typing import Optional, get_type_hints, Dict, Type, Any
from sqlalchemy.orm import DeclarativeMeta
from pydantic import BaseModel, create_model

def create_patch_schema(schema_update: type, name: str = None) -> type:
    """
    Создаёт Pydantic модель для PATCH с опциональными полями на основе schema_update
    """
    name = name or f"{schema_update.__name__}Patch"
    annotations = {}
    for field_name, field_type in get_type_hints(schema_update).items():
        annotations[field_name] = (Optional[field_type], None)  # делаем поле опциональным
    PatchSchema = create_model(name, **annotations)  # type: ignore
    PatchSchema.model_config = {"from_attributes": True}    
    return PatchSchema

def pydantic_model_from_sqlalchemy(
    sa_model: Type[DeclarativeMeta],
    name: str,
    exclude_pk: bool = True
) -> Type[BaseModel]:
    """
    Создаёт Pydantic-модель на основе SQLAlchemy модели.
    exclude_pk=True — чтобы не включать первичный ключ (для Base/Create схем)
    """
    annotations: Dict[str, Any] = {}
    for column in sa_model.__table__.columns:
        if exclude_pk and column.primary_key:
            continue
        python_type = column.type.python_type
        annotations[column.name] = (python_type, ...)
    model = create_model(name, **annotations)
    model.model_config = {"from_attributes": True}
    return model

def gen_schema_classes(model:DeclarativeMeta) -> Type:
    class SchemaClasses:
        Base = pydantic_model_from_sqlalchemy(model, model.__name__)
        Create = Base  # можно использовать напрямую
        Update = Base  # или создать копию
        Patch = create_patch_schema(Update)
        Read = type(
            f"{model.__name__}Read",
            (Base,),
            {
                "__annotations__": {"id": int},
                "model_config": {"from_attributes": True, "title": f"{model.__name__}Read"}
            }
        )
        # код выше динамическое создание класса,т.к. в пайдантик со 2 версии изменился АПИ:
        # class Read(Base):
        #     id: int
            # class Config:
            #     from_attributes = True
            #     title = f"{model.__name__}Read"     
    return SchemaClasses
