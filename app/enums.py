from enum import IntEnum, auto
from sqlalchemy import CheckConstraint

# ф-я генерации констрейнта по энаму
def enum_check_constraint(enum_cls : IntEnum, column_name : str) -> CheckConstraint:
    values = ','.join(str(i.value) for i in enum_cls)
    return CheckConstraint(f"{column_name} IN ({values})", name=f"check_{column_name}_valid")

# !!! При дополнении значений энамов - если энам используется в БД - необходимо создать вручную миграцию обновляющую CheckConstraint !!!
# Это особенность, но это нормально, т.к. по интам будут быстрее работать фильтры, констрейнты, меньше вероятность ошибок
# при желании для любого энама можно сделать строковую функцию отображения имени (если не хватит встроенного name)
class RoleEnum(IntEnum):
    owner   = auto()
    admin   = auto()
    manager = auto()
    member  = auto()

    # пример строкового отображения - может использоваться например в отчетах - может содержать переводы через gettext proxy
    # пример вызова displayName --> print( RoleEnum.owner.displayName() )
    def displayName(enum_code):
        return _role_enum_display_names[enum_code]
    
_role_enum_display_names = {
    RoleEnum.owner: "Владелец",
    RoleEnum.admin: "Админнистратор",
    RoleEnum.manager: "Управляющий",
    RoleEnum.member: "Участник"
}

class DealStatus(IntEnum):
    new         = auto()
    in_progress = auto()
    won         = auto()
    lost        = auto()

class DealStage(IntEnum):
    qualification = auto()
    proposal      = auto()
    negotiation   = auto()
    closed        = auto()

class ActivityType(IntEnum):
    comment        = auto()
    status_changed = auto()
    task_created   = auto()
    system         = auto()