from maxapi.types import ButtonsPayload, CallbackButton
from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
from maxapi.types.attachments.attachment import AttachmentType


def kb_help_confirm() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
            [
                CallbackButton(text="Да", payload="help_yes"),
                CallbackButton(text="Нет", payload="help_no"),
            ],
        ])
    )

def kb_help_actions() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
            [CallbackButton(text="Отменить", payload="form_cancel")],
            [CallbackButton(text="Вернуться в меню", payload="form_to_menu")],
        ])
    )