from maxapi import Router, F
from maxapi.types import MessageCallback, MessageCreated
from maxapi.context import MemoryContext
from datetime import datetime, timezone, timedelta

from keyboards.main_kb import kb_main
from keyboards.help_kb import kb_help_confirm, kb_help_actions
from forma.states import Form
from forma.validators import is_valid_phone, SKIP_WORDS
from db import get_operator_call, set_operator_call
from bitrix import notify_manager, create_help_lead

router = Router()

COOLDOWN_MINUTES = 5


@router.message_callback(F.callback.payload == "menu_help")
async def help_handler(event: MessageCallback, context: MemoryContext):
    await context.set_state(Form.help_confirm)
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Вы хотите позвать сотрудника?",
        attachments=[kb_help_confirm()],
    )


@router.message_callback(F.callback.payload == "help_yes")
async def help_yes(event: MessageCallback, context: MemoryContext):
    current_state = await context.get_state()
    if current_state != "Form:help_confirm":
        return

    user_id = event.callback.user.user_id
    chat_id = event.message.recipient.chat_id
    last_call = await get_operator_call(user_id)

    if last_call:
        called_at = datetime.fromisoformat(last_call["called_at"]).replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        diff = now - called_at

        if diff < timedelta(minutes=COOLDOWN_MINUTES):
            remaining = COOLDOWN_MINUTES - int(diff.total_seconds() // 60)
            await context.clear()
            await event.bot.send_message(
                chat_id=chat_id,
                text=f"Ваше обращение уже зарегистрировано.\n\nПовторный вызов через {remaining} мин.",
                attachments=[kb_main()],
            )
            return

    await context.set_state(Form.help_phone)
    await event.bot.send_message(
        chat_id=chat_id,
        text="Предоставьте Ваш номер телефона, чтобы сотрудник мог связаться с Вами.\n\nНапишите «пропустить», чтобы не указывать номер телефона.",
        attachments=[kb_help_actions()],
    )


@router.message_callback(F.callback.payload == "help_no")
async def help_no(event: MessageCallback, context: MemoryContext):
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Хорошо, если понадобится помощь — нажмите «Помощь».",
        attachments=[kb_main()],
    )