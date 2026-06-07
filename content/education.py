from maxapi import Router, F
from maxapi.types import MessageCallback
from maxapi.context import MemoryContext as FSMContext

from keyboards.main_kb import kb_main

router = Router()


@router.message_callback(F.callback.payload == "menu_education")
async def training(event: MessageCallback):
    chat_id = event.message.recipient.chat_id

    await event.bot.send_message(
        chat_id=chat_id,
        text=(
            "В нашем центре обучения есть 2 уровня образования:\n"
            "📗Базовый и 📕Профильный\n\n"
            "📍 Базовый уровень включает в себя 2 модуля:\n\n"
            "-- Основы информационных технологий --\n\n"
            "3 - 5 класс - 3 года\n"
            "5 - 6 класс - 2 года\n"
            "6 - 8 класс - 1 год\n"
            "Продолжительность: 1-3 года\n\n"
            "-- Основы создания сайтов, алгоритмизации и программирования --\n\n"
            "6 - 7 класс - 2 года\n"
            "7 - 9 класс - 1 год\n"
            "Продолжительность: 1-2 года\n\n"
            "📍 Профильный уровень — для школьников 8-11 классов:\n\n"
            "-- Теория и практика программирования -- (2 года)\n"
            "-- Теория и практика веб-разработки -- (2 года)\n"
            "-- Технологии мультимедиа и графического дизайна -- (2 года)\n\n"
            "- По окончании базового уровня: свидетельство по специальности «Оператор ПК»\n\n"
            "- По окончании профильного уровня: свидетельство по специальностям «Оператор ПК. Программист» или «Оператор ПК. Веб-разработчик»\n\n"
            "Краткосрочные спецкурсы: https://www.mahaon55.ru/courses\n\n"
            "Подробнее: https://www.mahaon55.ru\n\n"
            "🌐 Наши соц.сети:\n"
            "ВК - https://vk.com/co_mahaon55\n"
            "OK - https://ok.ru/mahaon55\n"
            "ТГ - https://t.me/mahaon55\n"
            "☎️ Телефон: 599-342"
        ),
        attachments=[kb_main()],
    )
