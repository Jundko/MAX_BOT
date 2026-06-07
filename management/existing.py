from maxapi import Router, F
from maxapi.types import MessageCallback
from maxapi.context import MemoryContext
from maxapi.types import ButtonsPayload, CallbackButton

from forma.states import Form
from keyboards.main_kb import kb_main
from keyboards.existing_kb import kb_existing
from keyboards.form_kb import kb_form_actions
from keyboards.edit_kb import kb_edit_field
from db import get_applications, get_application_by_id, delete_application_by_id, delete_all_applications

router = Router()


def format_application(data, index: int = None) -> str:
    prefix = f"Заявка №{index}:\n\n" if index else "Заявка:\n\n"
    d = dict(data)
    return (
        prefix +
        f"👤Имя: {d.get('name', '-')}\n"
        f"👤Фамилия: {d.get('lastname', '-')}\n"
        f"👶Имя ребёнка: {d.get('namechildren', '-')}\n"
        f"👶Фамилия ребёнка: {d.get('lastnamechildren', '-')}\n"
        f"📞Телефон: {d.get('phone', '-')}\n"
        f"✉️Email: {d.get('email', 'Не указан')}\n"
    )


def format_all_applications(apps: list) -> str:
    result = f"У вас {len(apps)} заявок(-а):\n\n"
    for i, app in enumerate(apps, start=1):
        result += format_application(app, index=i) + "\n"
    return result


def kb_choose_app(apps: list, action: str) -> ButtonsPayload:
    buttons = []
    for i, app in enumerate(apps, start=1):
        d = dict(app)
        buttons.append([
            CallbackButton(
                text=f"Заявка №{i} — {d.get('namechildren', '-')}",
                payload=f"{action}_{app['id']}"
            )
        ])
    buttons.append([CallbackButton(text="Вернуться в меню", payload="existing_back")])
    return ButtonsPayload(buttons=buttons)


@router.message_callback(F.callback.payload == "existing_add")
async def add_another(event: MessageCallback, context: MemoryContext):
    await context.update_data(editing_id=None)
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Заполним новую заявку!\n\nУкажите ваше имя:",
        attachments=[kb_form_actions()],
    )
    await context.set_state(Form.name)


@router.message_callback(F.callback.payload == "existing_edit")
async def ask_edit(event: MessageCallback, context: MemoryContext):
    user_id = event.callback.user.user_id
    chat_id = event.message.recipient.chat_id
    apps = await get_applications(user_id)

    if len(apps) == 1:
        await context.update_data(editing_id=apps[0]["id"])
        await context.set_state(Form.existing)
        await event.bot.send_message(
            chat_id=chat_id,
            text=format_application(apps[0], index=1) + "\nЧто хотите изменить?",
            attachments=[kb_edit_field()],
        )
    else:
        await event.bot.send_message(
            chat_id=chat_id,
            text=format_all_applications(apps) + "Выберите заявку для редактирования:",
        )
        from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
        from maxapi.types.attachments.attachment import AttachmentType
        await event.bot.send_message(
            chat_id=chat_id,
            text="Выберите:",
            attachments=[AttachmentButton(
                type=AttachmentType.INLINE_KEYBOARD,
                payload=kb_choose_app(apps, "do_edit")
            )],
        )


@router.message_callback(F.callback.payload.startswith("do_edit_"))
async def do_edit_chosen(event: MessageCallback, context: MemoryContext):
    app_id = int(event.callback.payload.replace("do_edit_", ""))
    app = await get_application_by_id(app_id)
    await context.update_data(editing_id=app_id)
    await context.set_state(Form.existing)
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text=format_application(app) + "\nЧто хотите изменить?",
        attachments=[kb_edit_field()],
    )


@router.message_callback(F.callback.payload == "existing_delete")
async def ask_delete(event: MessageCallback, context: MemoryContext):
    user_id = event.callback.user.user_id
    chat_id = event.message.recipient.chat_id
    apps = await get_applications(user_id)

    if len(apps) == 1:
        await delete_application_by_id(apps[0]["id"])
        await context.clear()
        await event.bot.send_message(chat_id=chat_id, text="Заявка удалена.", attachments=[kb_main()])
    else:
        buttons = kb_choose_app(apps, "do_delete")
        buttons.buttons.insert(-1, [CallbackButton(text="Удалить все заявки", payload="delete_all")])
        await event.bot.send_message(
            chat_id=chat_id,
            text=format_all_applications(apps) + "Выберите заявку для удаления:",
        )
        from maxapi.types.attachments.buttons.attachment_button import AttachmentButton
        from maxapi.types.attachments.attachment import AttachmentType
        await event.bot.send_message(
            chat_id=chat_id,
            text="Выберите:",
            attachments=[AttachmentButton(
                type=AttachmentType.INLINE_KEYBOARD,
                payload=buttons
            )],
        )


@router.message_callback(F.callback.payload.startswith("do_delete_"))
async def do_delete_chosen(event: MessageCallback, context: MemoryContext):
    app_id = int(event.callback.payload.replace("do_delete_", ""))
    await delete_application_by_id(app_id)
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Заявка удалена.",
        attachments=[kb_main()],
    )


@router.message_callback(F.callback.payload == "delete_all")
async def delete_all(event: MessageCallback, context: MemoryContext):
    user_id = event.callback.user.user_id
    await delete_all_applications(user_id)
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Все заявки удалены.",
        attachments=[kb_main()],
    )


@router.message_callback(F.callback.payload == "existing_back")
async def existing_back_to_menu(event: MessageCallback, context: MemoryContext):
    await context.clear()
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text="Возвращаю в главное меню.",
        attachments=[kb_main()],
    )