from maxapi.types import ButtonsPayload, CallbackButton
from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
from maxapi.types.attachments.attachment import AttachmentType

def kb_existing() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
        [CallbackButton(text="Добавить заявку на ещё одного ребёнка", payload="existing_add")],
        [
            CallbackButton(text="Редактировать заявку", payload="existing_edit"),
            CallbackButton(text="Удалить заявку", payload="existing_delete"),
        ],
        [CallbackButton(text="Вернуться в меню", payload="existing_back")],
    ])
)