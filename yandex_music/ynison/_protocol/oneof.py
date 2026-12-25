import betterproto


def get_present_field(**fields: betterproto.Message) -> str:
    """Возвращает имя поля oneof, которое заполнено.

    :func:`betterproto.which_one_of` не видит вложенные сообщения, разобранные из JSON.

    Args:
        **fields: Все поля одной группы.

    Returns:
        :obj:`str`: Имя поля или пустая строка, если группа не заполнена.
    """
    return next((name for name, message in fields.items() if betterproto.serialized_on_wire(message)), '')
