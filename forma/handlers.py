from maxapi import Router, F
from maxapi.types import MessageCreated, MessageCallback
from maxapi.context import MemoryContext

from forma.states import Form
from forma.validators import is_valid_russian_name, is_valid_phone, is_valid_email, SKIP_WORDS
from keyboards.main_kb import kb_main
from keyboards.form_kb import kb_form_actions
from keyboards.edit_kb import kb_edit_field
from keyboards.help_kb import kb_help_actions
from db import add_application, update_application, get_applications, get_application_by_id, set_operator_call, save_lead_id
from bitrix import create_lead, create_help_lead, update_lead
from ai_assistant import ask_ai

import sys
sys.stderr.write("HANDLERS.PY ЗАГРУЖЕН\n")
sys.stderr.flush()

router = Router()

FIELD_NAMES = {
    "name": "имя",
    "lastname": "фамилию",
    "namechildren": "имя ребёнка",
    "lastnamechildren": "фамилию ребёнка",
    "phone": "телефон",
    "email": "email",
}


def format_application(data: dict) -> str:
    return (
        "Ваша заявка:\n\n"
        f"👤Имя: {data.get('name', chr(8212))}\n"
        f"👤Фамилия: {data.get('lastname', chr(8212))}\n"
        f"👶Имя ребёнка: {data.get('namechildren', chr(8212))}\n"
        f"👶Фамилия ребёнка: {data.get('lastnamechildren', chr(8212))}\n"
        f"📞Телефон: {data.get('phone', chr(8212))}\n"
        f"✉️Email: {data.get('email', 'Не указан')}\n"
    )


@router.message_callback(F.callback.payload == "form_cancel")
async def form_cancel(event: MessageCallback, context: MemoryContext):
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Заполнение отменено. Возвращаю в главное меню.",
        attachments=[kb_main()],
    )


@router.message_callback(F.callback.payload == "form_restart")
async def form_restart(event: MessageCallback, context: MemoryContext):
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Начнём заново!\n\nУкажите ваше имя:",
        attachments=[kb_form_actions()],
    )
    await context.set_state(Form.name)


@router.message_callback(F.callback.payload == "form_to_menu")
async def form_to_menu(event: MessageCallback, context: MemoryContext):
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Возвращаю в главное меню.",
        attachments=[kb_main()],
    )


@router.message_created()
async def form_router(event: MessageCreated, context: MemoryContext):
    current = await context.get_state()
    text = (event.message.body.text or "").strip()
    chat_id = event.message.recipient.chat_id

    if not current or current == "None":
        if not text:
            return
        await event.bot.send_message(chat_id=chat_id, text="Думаю над ответом...")
        answer = await ask_ai(text)
        await event.bot.send_message(chat_id=chat_id, text=answer, attachments=[kb_main()])
        return

    if current == "Form:name":
        if not is_valid_russian_name(text):
            await event.bot.send_message(
                chat_id=chat_id,
                text="Введите корректное имя (только русские буквы).",
                attachments=[kb_form_actions()],
            )
            return True
        await context.update_data(name=text)
        await event.bot.send_message(
            chat_id=chat_id,
            text="Укажите вашу фамилию:",
            attachments=[kb_form_actions()],
        )
        await context.set_state(Form.lastname)
        return True

    elif current == "Form:lastname":
        if not is_valid_russian_name(text):
            await event.bot.send_message(
                chat_id=chat_id,
                text="Введите корректную фамилию (только русские буквы).",
                attachments=[kb_form_actions()],
            )
            return True
        await context.update_data(lastname=text)
        await event.bot.send_message(
            chat_id=chat_id,
            text="Укажите имя ребёнка:",
            attachments=[kb_form_actions()],
        )
        await context.set_state(Form.namechildren)
        return True

    elif current == "Form:namechildren":
        if not is_valid_russian_name(text):
            await event.bot.send_message(
                chat_id=chat_id,
                text="Введите корректное имя ребёнка (только русские буквы).",
                attachments=[kb_form_actions()],
            )
            return True
        await context.update_data(namechildren=text)
        await event.bot.send_message(
            chat_id=chat_id,
            text="Укажите фамилию ребёнка:",
            attachments=[kb_form_actions()],
        )
        await context.set_state(Form.lastnamechildren)
        return True

    elif current == "Form:lastnamechildren":
        if not is_valid_russian_name(text):
            await event.bot.send_message(
                chat_id=chat_id,
                text="Введите корректную фамилию ребёнка (только русские буквы).",
                attachments=[kb_form_actions()],
            )
            return True
        await context.update_data(lastnamechildren=text)
        await event.bot.send_message(
            chat_id=chat_id,
            text="Укажите номер телефона (10 цифр):\nПример: 9123456789",
            attachments=[kb_form_actions()],
        )
        await context.set_state(Form.phone)
        return True

    elif current == "Form:phone":
        ok, err = is_valid_phone(text)
        if not ok:
            await event.bot.send_message(
                chat_id=chat_id,
                text=err,
                attachments=[kb_form_actions()],
            )
            return True
        await context.update_data(phone=text)
        await event.bot.send_message(
            chat_id=chat_id,
            text="Укажите email (или напишите «пропустить»):",
            attachments=[kb_form_actions()],
        )
        await context.set_state(Form.email)
        return True

    elif current == "Form:email":
        if text.lower() in SKIP_WORDS:
            email = "Не указан"
        else:
            ok, err = is_valid_email(text)
            if not ok:
                await event.bot.send_message(
                    chat_id=chat_id,
                    text=err,
                    attachments=[kb_form_actions()],
                )
                return True
            email = text

        await context.update_data(email=email)
        data = await context.get_data()
        editing_id = data.get("editing_id")
        user_id = event.message.sender.user_id

        if editing_id:
            await update_application(editing_id, data)
            app = await get_application_by_id(editing_id)
            if app and dict(app).get("bitrix_lead_id"):
                await update_lead(dict(app)["bitrix_lead_id"], data, user_id)
            msg = "Заявка обновлена!\n\n" + format_application(data)
        else:
            app_id = await add_application(user_id, data)
            lead_id = await create_lead(data, user_id)
            if lead_id:
                await save_lead_id(app_id, lead_id)
            msg = "Спасибо! Заявка принята!\n\n" + format_application(data)

        msg += "\nСкоро с вами свяжется наш сотрудник!"
        await context.clear()
        await event.bot.send_message(chat_id=chat_id, text=msg, attachments=[kb_main()])
        return True

    elif current == "Form:help_phone":
        if text.lower() in SKIP_WORDS:
            phone = None
        else:
            ok, err = is_valid_phone(text)
            if not ok:
                await event.bot.send_message(
                    chat_id=chat_id,
                    text=err,
                    attachments=[kb_help_actions()],
                )
                return True
            phone = text

        user_id = event.message.sender.user_id
        username = getattr(event.message.sender, 'first_name', None) or str(user_id)
        phone_display = f"+7{phone}" if phone else "не указан"

        await set_operator_call(user_id)
        await context.clear()

        await event.bot.send_message(
            chat_id=chat_id,
            text="Ваше обращение передано сотруднику.\n\nСотрудник свяжется с Вами через официальный аккаунт «ЦО Махаон» или позвонит на номер, который Вы предоставили.",
            attachments=[kb_main()],
        )

        await create_help_lead(user_id, username, phone_display)
        return True

    elif current == "Form:edit_field":
        data = await context.get_data()
        field = data.get("edit_field")
        editing_id = data.get("editing_id")

        if field in ("name", "lastname", "namechildren", "lastnamechildren"):
            if not is_valid_russian_name(text):
                await event.bot.send_message(
                    chat_id=chat_id,
                    text="Введите корректное значение (только русские буквы).",
                    attachments=[kb_form_actions()],
                )
                return True
        elif field == "phone":
            ok, err = is_valid_phone(text)
            if not ok:
                await event.bot.send_message(chat_id=chat_id, text=err, attachments=[kb_form_actions()])
                return True
        elif field == "email":
            if text.lower() not in SKIP_WORDS:
                ok, err = is_valid_email(text)
                if not ok:
                    await event.bot.send_message(chat_id=chat_id, text=err, attachments=[kb_form_actions()])
                    return True
            else:
                text = "Не указан"

        app = await get_application_by_id(editing_id)
        if app:
            app_data = dict(app)
            app_data[field] = text
            await update_application(editing_id, app_data)
            if app_data.get("bitrix_lead_id"):
                user_id = event.message.sender.user_id
                await update_lead(app_data["bitrix_lead_id"], app_data, user_id)

        await context.clear()
        await event.bot.send_message(
            chat_id=chat_id,
            text=f"{FIELD_NAMES.get(field, 'Поле').capitalize()} обновлено!",
            attachments=[kb_main()],
        )
        return True


EDIT_PAYLOAD_TO_FIELD = {
    "edit_name": "name",
    "edit_lastname": "lastname",
    "edit_namechildren": "namechildren",
    "edit_lastnamechildren": "lastnamechildren",
    "edit_phone": "phone",
    "edit_email": "email",
}

EDIT_PROMPTS = {
    "name": "Введите новое имя:",
    "lastname": "Введите новую фамилию:",
    "namechildren": "Введите новое имя ребёнка:",
    "lastnamechildren": "Введите новую фамилию ребёнка:",
    "phone": "Введите новый номер телефона (10 цифр):",
    "email": "Введите новый email (или «пропустить»):",
}


@router.message_callback(F.callback.payload.in_(list(EDIT_PAYLOAD_TO_FIELD.keys())))
async def choose_edit_field(event: MessageCallback, context: MemoryContext):
    field = EDIT_PAYLOAD_TO_FIELD[event.callback.payload]
    await context.update_data(edit_field=field)
    await context.set_state(Form.edit_field)
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text=EDIT_PROMPTS[field],
        attachments=[kb_form_actions()],
    )