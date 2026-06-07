from maxapi.context import State, StatesGroup


class Form(StatesGroup):
    # Согласие на обработку персональных данных
    consent          = State()

    # Поля заявки
    name             = State()
    lastname         = State()
    namechildren     = State()
    lastnamechildren = State()
    phone            = State()
    email            = State()

    # Управление заявками
    existing         = State()
    choose_delete    = State()

    # Редактирование конкретного поля
    edit_field       = State()   # ожидание нового значения выбранного поля

    # Помощь
    help_confirm     = State()
    help_phone       = State()
    waiting_operator = State()
