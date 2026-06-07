import httpx
import os
import logging
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

BITRIX_WEBHOOK = os.getenv("BITRIX_WEBHOOK", "")


def _get_responsible_id() -> int:
    return int(os.getenv("BITRIX24_RESPONSIBLE_ID", "1"))


async def _call(method: str, params: dict) -> Optional[dict]:
    if not BITRIX_WEBHOOK:
        logger.warning("BITRIX_WEBHOOK не задан — интеграция отключена.")
        return None
    url = BITRIX_WEBHOOK.rstrip("/") + f"/{method}.json"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, json=params)
            resp.raise_for_status()
            data = resp.json()
            if "error" in data:
                logger.error("Битрикс24 вернул ошибку: %s", data)
            return data
    except Exception as exc:
        logger.error("Ошибка запроса к Битрикс24 (%s): %s", method, exc)
        return None


async def create_lead(data: dict, user_id: int) -> int | None:
    """Создаёт лид в Битрикс24 из данных заявки."""
    responsible_id = _get_responsible_id()
    full_name = f"{data.get('name', '')} {data.get('lastname', '')}".strip()
    child_name = f"{data.get('namechildren', '')} {data.get('lastnamechildren', '')}".strip()

    phone = data.get("phone", "")
    if phone and not phone.startswith("+"):
        phone = "+7" + phone.lstrip("7").lstrip("8")

    fields = {
        "TITLE": f"Заявка с MAX бота — {child_name}",
        "NAME": data.get("name", ""),
        "LAST_NAME": data.get("lastname", ""),
        "STATUS_ID": "NEW",
        "SOURCE_ID": "WEB",
        "SOURCE_DESCRIPTION": "Заявка через МАХ-бот (кнопка «Записаться на пробное занятие»)",
        "ASSIGNED_BY_ID": responsible_id,
        "COMMENTS": (
            f"Заявка на занятие из МАХ-бота.\n"
            f"Родитель: {full_name}\n"
            f"Ребёнок: {child_name}\n"
            f"Телефон: {phone}\n"
            f"Email: {data.get('email', 'Не указан')}\n"
            f"MAX user_id: {user_id}"
        ),
    }

    if phone:
        fields["PHONE"] = [{"VALUE": phone, "VALUE_TYPE": "WORK"}]

    email = data.get("email", "")
    if email and email != "Не указан":
        fields["EMAIL"] = [{"VALUE": email, "VALUE_TYPE": "WORK"}]

    result = await _call("crm.lead.add", {"fields": fields})
    lead_id = result.get("result") if result else None

    if lead_id:
        await _call("im.notify.personal.add", {
            "USER_ID": responsible_id,
            "MESSAGE": (
                f"Новая заявка на занятие из МАХ-бота!\n"
                f"Родитель: {full_name}\n"
                f"Ребёнок: {child_name}\n"
                f"Телефон: {phone}\n"
                f"MAX user_id: {user_id}\n"
                f"Лид: https://b24-eba1b3.bitrix24.ru/crm/lead/details/{lead_id}/"
            ),
            "TYPE": "SYSTEM",
        })
        logger.info("Лид заявки создан: %s", lead_id)

    return lead_id


async def update_lead(lead_id: int, data: dict, user_id: int) -> bool:
    """Обновляет лид в Битрикс24 при редактировании заявки."""
    responsible_id = _get_responsible_id()
    full_name = f"{data.get('name', '')} {data.get('lastname', '')}".strip()
    child_name = f"{data.get('namechildren', '')} {data.get('lastnamechildren', '')}".strip()

    phone = data.get("phone", "")
    if phone and not phone.startswith("+"):
        phone = "+7" + phone.lstrip("7").lstrip("8")

    fields = {
        "TITLE": f"Заявка с MAX бота — {child_name}",
        "NAME": data.get("name", ""),
        "LAST_NAME": data.get("lastname", ""),
        "COMMENTS": (
            f"Заявка на занятие из МАХ-бота (обновлено).\n"
            f"Родитель: {full_name}\n"
            f"Ребёнок: {child_name}\n"
            f"Телефон: {phone}\n"
            f"Email: {data.get('email', 'Не указан')}\n"
            f"MAX user_id: {user_id}"
        ),
    }

    if phone:
        fields["PHONE"] = [{"VALUE": phone, "VALUE_TYPE": "WORK"}]

    email = data.get("email", "")
    if email and email != "Не указан":
        fields["EMAIL"] = [{"VALUE": email, "VALUE_TYPE": "WORK"}]

    result = await _call("crm.lead.update", {
        "id": lead_id,
        "fields": fields,
    })

    success = result is not None and "error" not in result

    if success:
        await _call("im.notify.personal.add", {
            "USER_ID": responsible_id,
            "MESSAGE": (
                f"Заявка обновлена в МАХ-боте!\n"
                f"Родитель: {full_name}\n"
                f"Ребёнок: {child_name}\n"
                f"Телефон: {phone}\n"
                f"MAX user_id: {user_id}\n"
                f"Лид: https://b24-eba1b3.bitrix24.ru/crm/lead/details/{lead_id}/"
            ),
            "TYPE": "SYSTEM",
        })
        logger.info("Лид обновлён: %s", lead_id)

    return success


async def create_help_lead(user_id: int, username: str, phone: str = "не указан") -> Optional[int]:
    """Создаёт лид при вызове сотрудника через МАХ-бот."""
    responsible_id = _get_responsible_id()
    name_part = username or f"Пользователь {user_id}"

    fields = {
        "TITLE": f"Запрос помощи от {name_part}",
        "NAME": name_part,
        "STATUS_ID": "NEW",
        "SOURCE_ID": "WEB",
        "SOURCE_DESCRIPTION": "Запрос через кнопку «Помощь» в МАХ-боте",
        "ASSIGNED_BY_ID": responsible_id,
        "COMMENTS": (
            f"Пользователь запросил помощь через МАХ-бот.\n"
            f"MAX user_id: {user_id}\n"
            f"Телефон для связи: {phone}"
        ),
    }

    if phone and phone != "не указан":
        fields["PHONE"] = [{"VALUE": phone, "VALUE_TYPE": "WORK"}]

    result = await _call("crm.lead.add", {"fields": fields})
    lead_id = result.get("result") if result else None

    if lead_id:
        await _call("im.notify.personal.add", {
            "USER_ID": responsible_id,
            "MESSAGE": (
                f"Новый запрос помощи из МАХ-бота!\n"
                f"Пользователь: {name_part}\n"
                f"Телефон для связи: {phone}\n"
                f"MAX user_id: {user_id}\n"
                f"Лид: https://b24-eba1b3.bitrix24.ru/crm/lead/details/{lead_id}/"
            ),
            "TYPE": "SYSTEM",
        })
        logger.info("Лид помощи создан: %s", lead_id)

    return lead_id


async def notify_manager(user_id: int, username: str) -> bool:
    """Уведомляет менеджера о вызове через кнопку Помощь (устаревший метод)."""
    result = await _call("im.notify.system.add", {
        "USER_ID": _get_responsible_id(),
        "MESSAGE": f"Пользователь {username} (MAX user_id: {user_id}) вызвал сотрудника!",
    })
    return result is not None