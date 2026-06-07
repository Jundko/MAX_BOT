from maxapi import Router, F
from maxapi.types import MessageCreated, MessageCallback
from maxapi.types.updates.bot_started import BotStarted
from maxapi.context import MemoryContext
 
from keyboards.main_kb import kb_main
from keyboards.consent_kb import kb_consent
from forma.states import Form
from db import get_applications
 
import sys
sys.stderr.write("MENU.PY ЗАГРУЖЕН\n")
sys.stderr.flush()
 
router = Router()


@router.bot_started()
async def on_start(event: BotStarted):
    await event.bot.send_message(
        chat_id=event.chat_id,
        text="Добро пожаловать в чат-бот центра обучения «Махаон»!🚀\n\n"
        "Здесь вы сможете быстро и удобно узнать всё о нашем центре. Я помогу вам сориентироваться😊\n\n"
        "Что я умею:\n"
        "📌 Расскажу общую информацию о центре «Махаон»\n"
        "🚌 Познакомлю с нашими образовательными программами (IT, робототехника, подготовка к экзаменам, дизайн и многое другое)\n"
        "📍 Подскажу адреса всех классов по городу\n"
        "📩 Помогу задать вопрос администратору\n"
        "✍️Запишу на пробное занятие или курс\n\n"
        "Чтобы начать, выберите нужный пункт в меню ниже⤵️",
        attachments=[kb_main()],
    )


@router.message_callback(F.callback.payload == "menu_form")
async def start_form(event: MessageCallback, context: MemoryContext):
    chat_id = event.message.recipient.chat_id
    user_id = event.callback.user.user_id
 
    apps = await get_applications(user_id)
    if apps:
        await context.set_state(Form.existing)
        from keyboards.existing_kb import kb_existing
        from management.existing import format_all_applications
        text = format_all_applications(apps) + "\nЧто хотите сделать?"
        await event.bot.send_message(chat_id=chat_id, text=text, attachments=[kb_existing()])
        return
 
    await context.update_data(editing_id=None)
    await context.set_state(Form.consent)
    await event.bot.send_message(
        chat_id=chat_id,
        text=(
            "Перед заполнением заявки предоставьте согласие на обработку персональных данных.\n\n"
            "Нажимая «Предоставить согласие», вы соглашаетесь на обработку персональных данных в соответствии с ФЗ №152."
        ),
        attachments=[kb_consent()],
    )
 
 
@router.message_callback(F.callback.payload == "consent_yes")
async def consent_given(event: MessageCallback, context: MemoryContext):
    await context.set_state(Form.name)
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Спасибо! Согласие получено.\n\nУкажите ваше имя:",
        attachments=[],
    )
 
 
@router.message_callback(F.callback.payload == "consent_no")
async def consent_declined(event: MessageCallback, context: MemoryContext):
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Вы отказались от обработки данных. Возвращаю в главное меню.",
        attachments=[kb_main()],
    )