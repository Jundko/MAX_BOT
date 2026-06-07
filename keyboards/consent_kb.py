from maxapi.types import ButtonsPayload, CallbackButton
from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
from maxapi.types.attachments.attachment import AttachmentType

def kb_consent() -> AttachmentButton:
    return AttachmentButton(
        type=AttachmentType.INLINE_KEYBOARD,
        payload=ButtonsPayload(buttons=[
        [CallbackButton(text="✔️ Предоставить согласие", payload="consent_yes")],
        [CallbackButton(text="✖️ Отказаться", payload="consent_no")],
    ])
)