from maxapi import Router, F
from maxapi.types import MessageCallback
from maxapi.context import MemoryContext as FSMContext

from keyboards.main_kb import kb_main

router = Router()


@router.message_callback(F.callback.payload == "menu_addresses")
async def location(event: MessageCallback):
    await event.bot.send_message(
        chat_id=event.message.recipient.chat_id,
        text=(
            "Наши филиалы:\n"
            "📍 Ленина 36, 3 этаж\n"
            "📍Красный путь, 143, 1 этаж (офис 107)\n"
            "📍 пр.Мира 33а, 3 этаж\n"
            "📍 Конева 12/3, 3 этаж\n"
            "📍 Б.Зеленый 9/3, 2 этаж\n\n"
            "2GIS: https://2gis.ru/omsk/branches/70000001066023073"
        ),
        attachments=[kb_main()],
    )
