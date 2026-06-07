from maxapi.types import ButtonsPayload, CallbackButton
from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
from maxapi.types.attachments.attachment import AttachmentType

def kb_main() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
        [
            CallbackButton(text="Образовательная программа", payload="menu_education"),
            CallbackButton(text="О нас", payload="menu_about"),
        ],
        [
            CallbackButton(text="Адреса", payload="menu_addresses"),
            CallbackButton(text="Помощь", payload="menu_help"),
        ],
        [
            CallbackButton(text="Записаться на пробное занятие", payload="menu_form"),
        ],
    ])
)