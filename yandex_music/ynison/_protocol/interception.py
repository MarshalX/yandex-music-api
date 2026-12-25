import enum


class Interception(enum.Enum):
    """Просьба сделать отправителя активным устройством.

    Attributes:
        NONE: Активность не меняется.
        IF_NO_ONE_ACTIVE: Стать активным, если активного устройства нет.
    """

    NONE = 'none'
    IF_NO_ONE_ACTIVE = 'if_no_one_active'
