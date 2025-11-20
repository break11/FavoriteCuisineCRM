from collections import namedtuple
from pydantic import BaseModel
from . import models as m
from .schema_utils import gen_schema_classes

UserSC = gen_schema_classes(m.User)
# пример того что выдает gen_schema_classes
# class UserSchemaClasses:
#     class UserBase(BaseModel):
#         name: str
#         email: str
#     class UserCreate(UserBase):
#         pass
#     class UserUpdate(UserBase):
#         pass
#     UserPatch = create_patch_schema(UserUpdate)
#     class UserRead(UserBase):
#         id: int

OrganizationSC = gen_schema_classes(m.Organization)
OrganizationMemberSC = gen_schema_classes(m.OrganizationMember)
ContactSC = gen_schema_classes(m.Contact)
DealSC = gen_schema_classes(m.Deal)
TaskSC = gen_schema_classes(m.Task)
ActivitySC = gen_schema_classes(m.Activity)
