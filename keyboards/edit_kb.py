from maxapi.types import ButtonsPayload, CallbackButton
from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
from maxapi.types.attachments.attachment import AttachmentType

def kb_edit_field() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
        [
            CallbackButton(text="👤 Изменить имя", payload="edit_name"),
            CallbackButton(text="👤 Изменить фамилию", payload="edit_lastname"),
        ],
        [
            CallbackButton(text="👶 Имя ребёнка", payload="edit_namechildren"),
            CallbackButton(text="👶 Фамилия ребёнка", payload="edit_lastnamechildren"),
        ],
        [
            CallbackButton(text="📞 Изменить телефон", payload="edit_phone"),
            CallbackButton(text="✉️ Изменить email", payload="edit_email"),
        ],
        [CallbackButton(text="↩️ Вернуться в меню", payload="existing_back")],
    ])
)