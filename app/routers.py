
from fastapi import APIRouter
from .database import get_db
from . import models as m
from . import schemas as s
from .crud_utils import create_crud_router
from sqlalchemy.orm import DeclarativeBase
from typing import Type

api_v1_router = APIRouter(prefix="/api/v1")

def gen_CRUD_Router(model:DeclarativeBase, schema_classes: Type, prefix:str) -> None:
    router = create_crud_router(
        model=model,
        schema_read=schema_classes.Read,
        schema_create=schema_classes.Create,
        schema_update=schema_classes.Update,
        schema_patch=schema_classes.Patch,
        db_dep=get_db,
        prefix=prefix,
    )

    api_v1_router.include_router(router)

gen_CRUD_Router(m.User, s.UserSC, "/users")
gen_CRUD_Router(m.Organization, s.OrganizationSC, "/organizations")
gen_CRUD_Router(m.OrganizationMember, s.OrganizationMemberSC, "/organization_members")
gen_CRUD_Router(m.Contact, s.ContactSC, "/contacts")
gen_CRUD_Router(m.Deal, s.DealSC, "/deals")
gen_CRUD_Router(m.Task, s.TaskSC, "/tasks")
gen_CRUD_Router(m.Activity, s.ActivitySC, "/activity")
