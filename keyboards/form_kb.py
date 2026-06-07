from maxapi.types import ButtonsPayload, CallbackButton
from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
from maxapi.types.attachments.attachment import AttachmentType


def kb_form_actions() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
            [CallbackButton(text="Отменить заполнение", payload="form_cancel")],
            [
                CallbackButton(text="Начать заново", payload="form_restart"),
                CallbackButton(text="Вернуться в меню", payload="form_to_menu"),
            ],
        ])
    )