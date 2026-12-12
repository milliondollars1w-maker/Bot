import asyncio
import logging
import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN") or "9283179292:AAE_-y0-mN6H3ds-GDgM-gkyD-Rjvjn3aF4"
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID") or "8699193349"

# ---------------------------------------------------------------------------
# НАСТРОЙКИ МЕДИАФАЙЛОВ И КАРТИНОК
# ---------------------------------------------------------------------------
AK47_PHOTO = ""
INDOR_PHOTO = ""
AMNESIA_PHOTO = ""

OPERATOR_USERNAME = "bambaleilahawai"

PENDING_ORDERS: dict[int, dict] = {}

# ---------------------------------------------------------------------------
# ПРИВЕТСТВЕННЫЙ ТЕКСТ (ЭКРАН С ВЫБОРОМ ГОРОДОВ)
# ---------------------------------------------------------------------------

WELCOME_TEXT = (
    "🌿 <b>ВІТАЄМО В НАШОМУ ІНТЕРНЕТ-МАГАЗИНІ!</b> 🌿\n\n"
    "📍 <i>Працюємо 24/7 по всій території України.</i>\n"
    "⚡️ Швидкі клади, найкраща якість продукту, безпека та повна анонімність наших покупців.\n\n"
    "📜 <b>Основні правила та умови нашого сервісу:</b>\n"
    f"1. Оплата карткою здійснюється виключно через оператора @{OPERATOR_USERNAME}.\n"
    "2. Після здійснення платежу криптою обов'язково натисніть кнопку <b>«Перевірити оплату»</b>.\n"
    f"3. У разі виникнення будь-яких форс-мажорів звертайтесь до оператора @{OPERATOR_USERNAME}.\n\n"
    "👇 <b>Оберіть ваше місто у списку нижче, щоб розпочати покупку:</b>"
)

# ---------------------------------------------------------------------------
# ДАННЫЕ МАГАЗИНА: ГОРОДА, ТОВАРЫ, ФАСОВКИ, ЦЕНЫ И НАЛИЧИЕ (СТОК)
# ---------------------------------------------------------------------------

CITIES = {
    "Київ": ["Шевченківський", "Печерський", "Оболонський", "Дарницький", "Солом'янський", "Рембаза", "Лук'янівка"],
    "Харків": ["Київський", "Шевченківський", "Салтівський", "Холодногірський"],
    "Одеса": ["Приморський", "Київський", "Малиновський", "Суворовський"],
    "Дніпро": ["Центральний", "Соборний"],
}

PRODUCTS = {
    "chernozem": {
        "name": "🌱 ШШ АК-47",
        "has_photo": False,
        "photo": AK47_PHOTO,
        "description": (
            "AK-47 — це культова класика в світі шишек, легендарний сативо-доминантный гібрид, "
            "який заслужив статус справжньої «зброї масового ураження» за свій різкий, моментальний ефект "
            "та безкомпромісну потужність.\n\n"
            "👇 <b>Оберіть бажану фасовку та актуальну ціну:</b>"
        ),
        "variants": [
            {
                "name": "1г",
                "price": 400,
                "delivery_content": "📦 Ваш товар (ШШ АК-47 1г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Шевченківський", "Дарницький", "Рембаза", "Лук'янівка"],
                    "Харків": ["Київський"],
                    "Одеса": ["Приморський", "Київський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
            {
                "name": "2г",
                "price": 750,
                "delivery_content": "📦 Ваш товар (ШШ АК-47 2г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Оболонський", "Печерський", "Дарницький", "Лук'янівка"],
                    "Харків": ["Салтівський"],
                    "Одеса": ["Малиновський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "3г",
                "price": 1100,
                "delivery_content": "📦 Ваш товар (ШШ АК-47 3г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Солом'янський", "Рембаза"],
                    "Харків": ["Шевченківський"],
                    "Одеса": ["Суворовський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "5г",
                "price": 1500,
                "delivery_content": "📦 Ваш товар (ШШ АК-47 5г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Дарницький", "Рембаза", "Лук'янівка"],
                    "Харків": ["Київський", "Салтівський"],
                    "Одеса": ["Приморський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
        ],
    },
    "indor": {
        "name": "🌿 Indor",
        "has_photo": False,
        "photo": INDOR_PHOTO,
        "description": (
            "Indor — добірні індорні шишки з щільною структурою, насиченим ароматом і м'яким, "
            "збалансованим ефектом без зайвої напруги.\n\n"
            "👇 <b>Оберіть бажану фасовку та актуальну ціну:</b>"
        ),
        "variants": [
            {
                "name": "1г",
                "price": 400,
                "delivery_content": "📦 Ваш товар (Indor 1г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Печерський", "Оболонський", "Солом'янський", "Лук'янівка"],
                    "Харків": ["Київський"],
                    "Одеса": ["Приморський", "Київський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
            {
                "name": "2г",
                "price": 750,
                "delivery_content": "📦 Ваш товар (Indor 2г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Дарницький", "Рембаза"],
                    "Харків": ["Салтівський"],
                    "Одеса": ["Малиновський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "3г",
                "price": 1100,
                "delivery_content": "📦 Ваш товар (Indor 3г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Шевченківський", "Дарницький", "Рембаза", "Лук'янівка"],
                    "Харків": ["Шевченківський"],
                    "Одеса": ["Суворовський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "5г",
                "price": 1500,
                "delivery_content": "📦 Ваш товар (Indor 5г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Шевченківський", "Печерський", "Оболонський", "Лук'янівка"],
                    "Харків": ["Київський", "Салтівський"],
                    "Одеса": ["Приморський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
        ],
    },
    "amnesia": {
        "name": "⚡️ Amnesia",
        "has_photo": False,
        "photo": AMNESIA_PHOTO,
        "description": (
            "Amnesia — яскравий сативний сорт із цитрусово-пряним профілем, бадьорою хвилею "
            "та чистим підйомом настрою.\n\n"
            "👇 <b>Оберіть бажану фасовку та актуальну ціну:</b>"
        ),
        "variants": [
            {
                "name": "1г",
                "price": 400,
                "delivery_content": "📦 Ваш товар (Amnesia 1г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Шевченківський", "Рембаза"],
                    "Харків": ["Київський"],
                    "Одеса": ["Приморський", "Київський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
            {
                "name": "2г",
                "price": 750,
                "delivery_content": "📦 Ваш товар (Amnesia 2г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Оболонський", "Солом'янський", "Рембаза", "Лук'янівка"],
                    "Харків": ["Салтівський"],
                    "Одеса": ["Малиновський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "3г",
                "price": 1100,
                "delivery_content": "📦 Ваш товар (Amnesia 3г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Печерський", "Дарницький", "Лук'янівка"],
                    "Харків": ["Шевченківський"],
                    "Одеса": ["Суворовський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "5г",
                "price": 1500,
                "delivery_content": "📦 Ваш товар (Amnesia 5г): координати складу, фото та опис місця...",
                "stock": {
                    "Київ": ["Солом'янський", "Рембаза"],
                    "Харків": ["Київський", "Салтівський"],
                    "Одеса": ["Приморський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
        ],
    },
    "pesok": {
        "name": "АМФ ❄️",
        "has_photo": False,
        "description": (
            "Амфетамин — це безупречна, звенящая искра: мгновенный взлет в зенит продуктивности, "
            "где время замирает, мысли чеканятся с идеальной точностью, а тело наполнено чистой, неукротимой энергией. "
            "Это абсолютный фокус, легендарный драйв и состояние, в котором ты кажешься себе непобедимым архитектором собственной реальности.\n\n"
            "👇 <b>Оберіть фасовку та ціну:</b>"
        ),
        "variants": [
            {
                "name": "0.5г",
                "price": 350,
                "delivery_content": "📦 Ваш товар (АМФ 0.5г): координати та опис...",
                "stock": {
                    "Київ": ["Печерський", "Оболонський"],
                    "Харків": ["Холодногірський"],
                    "Дніпро": ["Центральний"],
                },
            },
            {
                "name": "1г",
                "price": 650,
                "delivery_content": "📦 Ваш товар (АМФ 1г): координати та опис...",
                "stock": {
                    "Київ": ["Шевченківський", "Дарницький"],
                    "Одеса": ["Приморський", "Київський"],
                },
            },
            {
                "name": "2г",
                "price": 1200,
                "delivery_content": "📦 Ваш товар (АМФ 2г): координати та опис...",
                "stock": {
                    "Київ": ["Лук'янівка"],
                },
            },
            {
                "name": "3г",
                "price": 1800,
                "delivery_content": "📦 Ваш товар (АМФ 3г): координати та опис...",
                "stock": {
                    "Київ": ["Солом'янський"],
                    "Харків": ["Київський", "Салтівський"],
                    "Одеса": ["Приморський"],
                },
            },
        ],
    },
    "grunt": {
        "name": "МЕФ 🐈",
        "has_photo": False,
        "description": (
            "Мефедрон — это безупречный, ослепительный всплеск: мгновенное погружение в абсолютную, теплую эйфорию, "
            "где растворяются любые границы, тело наполняется бархатным электричеством, а каждый миг ощущается на пределе чистого, "
            "ничем не замутненного восторга. Это чистый пик свободы, где мир вокруг сужается до идеального момента, полного тепла, музыки и безусловного единения.\n\n"
            "👇 <b>Оберіть фасовку та ціну:</b>"
        ),
        "variants": [
            {
                "name": "1г",
                "price": 600,
                "delivery_content": "📦 Ваш товар (МЕФ 1г): координати та опис...",
                "stock": {
                    "Київ": ["Шевченківський", "Солом'янський"],
                    "Харків": ["Шевченківський"],
                    "Одеса": ["Приморський", "Київський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
            {
                "name": "2г",
                "price": 1100,
                "delivery_content": "📦 Ваш товар (МЕФ 2г): координати та опис...",
                "stock": {
                    "Київ": ["Печерський", "Оболонський"],
                    "Одеса": ["Малиновський", "Суворовський"],
                    "Харків": ["Шевченківський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
            {
                "name": "3г",
                "price": 1500,
                "delivery_content": "📦 Ваш товар (МЕФ 3г): координати та опис...",
                "stock": {
                    "Київ": ["Дарницький"],
                    "Харків": ["Салтівський"],
                },
            },
        ],
    },
    "opilki": {
        "name": "ALPHA-pvp white ⚪️",
        "has_photo": False,
        "description": (
            "Alpha-PVP (альфа-PVP) — это отдельная, максимально жесткая реальность: чистый, сумасшедший импульс параноидальной энергии, сносящий любые тормоза. "
            "Это мгновенный, оглушающий удар в голову, после которого реальность распадается на осколки суеты и гиперфокуса, где время теряет смысл, "
            "а мозг захлебывается в лихорадочном потоке одержимых мыслей. Это предельная, нездоровая скорость, стирающая грань между реальностью и бредом.\n\n"
            "👇 <b>Оберіть фасовку та ціну:</b>"
        ),
        "variants": [
            {
                "name": "0.5г",
                "price": 350,
                "delivery_content": "📦 Ваш товар (ALPHA-pvp 0.5г): координати та опис...",
                "stock": {
                    "Київ": ["Шевченківський", "Печерський"],
                    "Одеса": ["Приморський"],
                    "Харків": ["Шевченківський"],
                    "Дніпро": ["Центральний", "Соборний"],
                },
            },
            {
                "name": "1г",
                "price": 650,
                "delivery_content": "📦 Ваш товар (ALPHA-pvp 1г): координати та опис...",
                "stock": {
                    "Київ": ["Оболонський", "Дарницький"],
                    "Харків": ["Київський", "Холодногірський"],
                },
            },
            {
                "name": "2г",
                "price": 1200,
                "delivery_content": "📦 Ваш товар (ALPHA-pvp 2г): координати та опис...",
                "stock": {
                    "Київ": ["Солом'янський"],
                    "Харків": ["Шевченківський"],
                    "Одеса": ["Київський"],
                },
            },
        ],
    },
}

EXTRA_OPTIONS = [
    "Прикоп",
    "Магнит",
]

PAYMENT_METHODS = [
    "💳 Карта Visa/Mastercard — РУЧНАЯ ВЫДАЧА",
    "🪙 Криптовалюта (USDT-tron) — АВТОВЫДАЧА",
]

# ---------------------------------------------------------------------------
# ИНИЦИАЛИЗАЦИЯ РОУТЕРА И СОСТОЯНИЙ
# ---------------------------------------------------------------------------

router = Router()


class ShopState(StatesGroup):
    product = State()
    packaging = State()
    district = State()
    extra_tab = State()
    payment = State()
    waiting_for_check = State()


# ---------------------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ---------------------------------------------------------------------------

async def safe_delete_message(message: Message | None):
    if not message:
        return
    try:
        await message.delete()
    except Exception:
        pass


def has_valid_photo(product: dict) -> bool:
    photo = product.get("photo")
    return bool(product.get("has_photo") and photo)


# ---------------------------------------------------------------------------
# КЛАВИАТУРЫ
# ---------------------------------------------------------------------------

def cities_kb():
    b = InlineKeyboardBuilder()
    for i, city in enumerate(CITIES):
        b.button(text=city, callback_data=f"city:{i}")
    b.adjust(2)
    return b.as_markup()


def catalog_kb(city: str):
    b = InlineKeyboardBuilder()
    for pid, pdata in PRODUCTS.items():
        has_in_city = any(city in variant.get("stock", {}) for variant in pdata["variants"])
        if has_in_city:
            b.button(text=pdata["name"], callback_data=f"prod:{pid}")
    b.button(text="⬅️ Змінити місто", callback_data="cities")
    b.adjust(1)
    return b.as_markup()


def packaging_kb(pid: str, city: str):
    b = InlineKeyboardBuilder()
    product = PRODUCTS.get(pid)
    if not product:
        b.button(text="⬅️ До товарів", callback_data="back_to_catalog")
        return b.as_markup()

    for idx, var in enumerate(product["variants"]):
        stock_dict = var.get("stock", {})
        if city in stock_dict and len(stock_dict[city]) > 0:
            b.button(text=f"{var['name']} — {var['price']} грн", callback_data=f"pack:{pid}:{idx}")

    b.button(text="⬅️ До товарів", callback_data="back_to_catalog")
    b.adjust(1)
    return b.as_markup()


def filtered_districts_kb(city: str, pid: str, var_idx: int):
    b = InlineKeyboardBuilder()
    product = PRODUCTS.get(pid)
    if not product:
        b.button(text="⬅️ До фасовок", callback_data="back_to_packaging")
        return b.as_markup()

    variants = product.get("variants", [])
    if var_idx < 0 or var_idx >= len(variants):
        b.button(text="⬅️ До фасовок", callback_data="back_to_packaging")
        return b.as_markup()

    available_districts = variants[var_idx].get("stock", {}).get(city, [])
    for d in available_districts:
        b.button(text=d, callback_data=f"dist:{d}")

    b.button(text="⬅️ До фасовок", callback_data="back_to_packaging")
    b.adjust(2)
    return b.as_markup()


def extra_tab_kb():
    b = InlineKeyboardBuilder()
    for i, option in enumerate(EXTRA_OPTIONS):
        b.button(text=option, callback_data=f"extra:{i}")
    b.button(text="⬅️ До районів", callback_data="back_to_districts")
    b.adjust(1)
    return b.as_markup()


def payment_kb():
    b = InlineKeyboardBuilder()
    for i, method in enumerate(PAYMENT_METHODS):
        b.button(text=method, callback_data=f"pay:{i}")
    b.button(text="⬅️ Назад", callback_data="back_to_extra")
    b.adjust(1)
    return b.as_markup()


def admin_action_kb(user_id: int):
    b = InlineKeyboardBuilder()
    b.button(text="✅ Підтвердити і видати", callback_data=f"approve:{user_id}")
    b.button(text="❌ Відхилити", callback_data=f"reject:{user_id}")
    b.adjust(1)
    return b.as_markup()


# ---------------------------------------------------------------------------
# ОБРАБОТЧИКИ СОБЫТИЙ И ШАГОВ МАГАЗИНА
# ---------------------------------------------------------------------------

@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(WELCOME_TEXT, reply_markup=cities_kb(), parse_mode="HTML")


@router.callback_query(F.data == "cities")
async def back_to_cities(call: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_delete_message(call.message)
    if call.message:
        await call.message.answer(WELCOME_TEXT, reply_markup=cities_kb(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("city:"))
async def choose_city(call: CallbackQuery, state: FSMContext):
    try:
        city_idx = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        return await call.answer("Помилка вибору міста", show_alert=True)

    city_list = list(CITIES.keys())
    if city_idx < 0 or city_idx >= len(city_list):
        return await call.answer("Помилка вибору міста", show_alert=True)

    city = city_list[city_idx]
    await state.update_data(city=city)
    await state.set_state(ShopState.product)

    await safe_delete_message(call.message)
    if call.message:
        await call.message.answer(
            f"📍 Обране місто: <b>{city}</b>\n\nОберіть категорію товару нижче:",
            reply_markup=catalog_kb(city),
            parse_mode="HTML",
        )
    await call.answer()


@router.callback_query(F.data == "back_to_catalog")
async def back_to_catalog(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    city = data.get("city", "Київ")
    await state.set_state(ShopState.product)

    await safe_delete_message(call.message)
    if call.message:
        await call.message.answer(
            f"📍 Обране місто: <b>{city}</b>\n\nОберіть категорію товару нижче:",
            reply_markup=catalog_kb(city),
            parse_mode="HTML",
        )
    await call.answer()


async def send_packaging_screen(call: CallbackQuery, pid: str | None, city: str | None):
    product = PRODUCTS.get(pid or "", {})
    city_label = city or "Київ"
    text_content = (
        f"📍 Місто: <b>{city_label}</b>\n"
        f"📦 Товар: <b>{product.get('name', '')}</b>\n\n"
        f"{product.get('description', '')}"
    )

    await safe_delete_message(call.message)
    if not call.message:
        return

    if pid and has_valid_photo(product):
        try:
            await call.message.answer_photo(
                photo=product["photo"],
                caption=text_content,
                reply_markup=packaging_kb(pid, city_label),
                parse_mode="HTML",
            )
            return
        except Exception as e:
            logging.warning(f"Не вдалося надіслати фото товару {pid}: {e}")

    await call.message.answer(
        text_content,
        reply_markup=packaging_kb(pid or "", city_label),
        parse_mode="HTML",
    )


@router.callback_query(ShopState.product, F.data.startswith("prod:"))
async def choose_product(call: CallbackQuery, state: FSMContext):
    pid = call.data.split(":", 1)[1]
    data = await state.get_data()
    city = data.get("city")
    product = PRODUCTS.get(pid)

    if not product:
        return await call.answer("Товар не знайдено", show_alert=True)

    await state.update_data(product_id=pid, product_name=product["name"])
    await state.set_state(ShopState.packaging)
    await send_packaging_screen(call, pid, city)
    await call.answer()


@router.callback_query(ShopState.packaging, F.data == "back_to_packaging")
async def back_to_packaging_step(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await send_packaging_screen(call, data.get("product_id"), data.get("city"))
    await call.answer()


@router.callback_query(ShopState.packaging, F.data.startswith("pack:"))
async def choose_packaging(call: CallbackQuery, state: FSMContext):
    parts = call.data.split(":")
    if len(parts) < 3:
        return await call.answer("Помилка фасовки", show_alert=True)

    pid = parts[1]
    try:
        var_idx = int(parts[2])
    except ValueError:
        return await call.answer("Помилка фасовки", show_alert=True)

    product = PRODUCTS.get(pid)
    if not product or var_idx < 0 or var_idx >= len(product["variants"]):
        return await call.answer("Фасовку не знайдено", show_alert=True)

    data = await state.get_data()
    city = data.get("city", "Київ")
    variant = product["variants"][var_idx]

    await state.update_data(
        var_idx=var_idx,
        packaging=variant["name"],
        price=variant["price"],
        delivery_content=variant["delivery_content"],
    )
    await state.set_state(ShopState.district)

    await safe_delete_message(call.message)
    if call.message:
        await call.message.answer(
            f"✅ Обрано: <b>{product['name']} ({variant['name']})</b> — <code>{variant['price']} грн</code>\n\n"
            "📍 Оберіть зручний для вас район у наявності:",
            reply_markup=filtered_districts_kb(city, pid, var_idx),
            parse_mode="HTML",
        )
    await call.answer()


@router.callback_query(ShopState.district, F.data == "back_to_districts")
async def back_to_districts(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    city = data.get("city", "Київ")
    pid = data.get("product_id", "")
    var_idx = data.get("var_idx", 0)

    if call.message:
        try:
            await call.message.edit_text(
                f"📍 Оберіть район у місті <b>{city}</b>:",
                reply_markup=filtered_districts_kb(city, pid, var_idx),
                parse_mode="HTML",
            )
        except Exception:
            await call.message.answer(
                f"📍 Оберіть район у місті <b>{city}</b>:",
                reply_markup=filtered_districts_kb(city, pid, var_idx),
                parse_mode="HTML",
            )
    await call.answer()


@router.callback_query(ShopState.district, F.data.startswith("dist:"))
async def choose_district(call: CallbackQuery, state: FSMContext):
    district = call.data.split(":", 1)[1]
    await state.update_data(district=district)
    data = await state.get_data()

    await state.set_state(ShopState.extra_tab)
    if call.message:
        try:
            await call.message.edit_text(
                f"📍 Місто: <b>{data.get('city')}</b>, район: <b>{district}</b>\n\n⚙️ Оберіть додатковий параметр:",
                reply_markup=extra_tab_kb(),
                parse_mode="HTML",
            )
        except Exception:
            await call.message.answer(
                f"📍 Місто: <b>{data.get('city')}</b>, район: <b>{district}</b>\n\n⚙️ Оберіть додатковий параметр:",
                reply_markup=extra_tab_kb(),
                parse_mode="HTML",
            )
    await call.answer()


@router.callback_query(ShopState.extra_tab, F.data == "back_to_extra")
async def back_to_extra(call: CallbackQuery, state: FSMContext):
    await state.set_state(ShopState.extra_tab)
    if call.message:
        try:
            await call.message.edit_text(
                "⚙️ Оберіть додатковий параметр:",
                reply_markup=extra_tab_kb(),
                parse_mode="HTML",
            )
        except Exception:
            await call.message.answer(
                "⚙️ Оберіть додатковий параметр:",
                reply_markup=extra_tab_kb(),
                parse_mode="HTML",
            )
    await call.answer()


@router.callback_query(ShopState.extra_tab, F.data.startswith("extra:"))
async def choose_extra(call: CallbackQuery, state: FSMContext):
    try:
        extra_idx = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        return await call.answer("Помилка вибору опції", show_alert=True)

    if extra_idx < 0 or extra_idx >= len(EXTRA_OPTIONS):
        return await call.answer("Опцію не знайдено", show_alert=True)

    chosen_extra = EXTRA_OPTIONS[extra_idx]
    await state.update_data(extra_option=chosen_extra)

    await state.set_state(ShopState.payment)
    if call.message:
        try:
            await call.message.edit_text(
                f"⚙️ Обрано опцію: <b>{chosen_extra}</b>\n\n💳 Оберіть зручний спосіб оплати:",
                reply_markup=payment_kb(),
                parse_mode="HTML",
            )
        except Exception:
            await call.message.answer(
                f"⚙️ Обрано опцію: <b>{chosen_extra}</b>\n\n💳 Оберіть зручний спосіб оплати:",
                reply_markup=payment_kb(),
                parse_mode="HTML",
            )
    await call.answer()


@router.callback_query(ShopState.payment, F.data.startswith("pay:"))
async def choose_payment(call: CallbackQuery, state: FSMContext):
    try:
        pay_index = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        return await call.answer("Помилка вибору оплати", show_alert=True)

    if pay_index < 0 or pay_index >= len(PAYMENT_METHODS):
        return await call.answer("Спосіб оплати не знайдено", show_alert=True)

    chosen_payment = PAYMENT_METHODS[pay_index]
    await state.update_data(payment=chosen_payment)
    data = await state.get_data()

    if pay_index == 0:
        b = InlineKeyboardBuilder()
        b.button(text="⬅️ Назад до оплати", callback_data="back_to_payment")
        b.adjust(1)

        card_text = (
            f"💳 <b>Спосіб оплати:</b> {chosen_payment}\n"
            f"💰 <b>Сума до сплати:</b> <code>{data.get('price')} грн</code>\n\n"
            f"⚠️ <b>Щодо оплати карткою звертайтесь до оператора:</b>\n"
            f"👉 @{OPERATOR_USERNAME}\n\n"
            "Напишіть оператору для отримання реквізитів карти."
        )
        if call.message:
            try:
                await call.message.edit_text(card_text, reply_markup=b.as_markup(), parse_mode="HTML")
            except Exception:
                await call.message.answer(card_text, reply_markup=b.as_markup(), parse_mode="HTML")
        await call.answer()
        return

    await state.set_state(ShopState.waiting_for_check)

    b = InlineKeyboardBuilder()
    b.button(text="🔄 Перевірити оплату", callback_data="check_payment")
    b.button(text="⬅️ Назад до оплати", callback_data="back_to_payment")
    b.adjust(1)

    payment_text = (
        f"💳 <b>Спосіб оплати:</b> {chosen_payment}\n"
        f"💰 <b>Сума до сплати:</b> <code>{data.get('price')} грн</code>\n\n"
        "📌 <b>Реквізити для переказу (USDT):</b>\n"
        "<code>TXYZ1234567890abcdefUSDTtrc20</code>\n\n"
        "Будь ласка, сплатіть точну суму, після чого натисніть кнопку перевірки нижче:"
    )

    if call.message:
        try:
            await call.message.edit_text(payment_text, reply_markup=b.as_markup(), parse_mode="HTML")
        except Exception:
            await call.message.answer(payment_text, reply_markup=b.as_markup(), parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data == "back_to_payment")
async def back_to_payment(call: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.set_state(ShopState.payment)
    if call.message:
        try:
            await call.message.edit_text(
                f"⚙️ Обрано параметр: <b>{data.get('extra_option', '')}</b>\n\n💳 Оберіть спосіб оплати:",
                reply_markup=payment_kb(),
                parse_mode="HTML",
            )
        except Exception:
            await call.message.answer(
                f"⚙️ Обрано параметр: <b>{data.get('extra_option', '')}</b>\n\n💳 Оберіть спосіб оплати:",
                reply_markup=payment_kb(),
                parse_mode="HTML",
            )
    await call.answer()


@router.callback_query(ShopState.waiting_for_check, F.data == "check_payment")
async def check_payment(call: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    user = call.from_user

    PENDING_ORDERS[user.id] = data

    username_str = f"@{user.username}" if user.username else "—"
    order_text = (
        "🆕 <b>НОВЕ ЗАМОВЛЕННЯ НА ПЕРЕВІРКУ!</b>\n\n"
        f"📍 Локація: {data.get('city')}, р-н {data.get('district')}\n"
        f"📦 Товар: {data.get('product_name')}\n"
        f"⚖️ Фасовка: {data.get('packaging')}\n"
        f"⚙️ Опція: {data.get('extra_option')}\n"
        f"💰 Сума: <code>{data.get('price')} грн</code>\n"
        f"💳 Метод: {data.get('payment')}\n\n"
        f"👤 Клієнт: {username_str} (ID: <code>{user.id}</code>)"
    )

    if ADMIN_CHAT_ID:
        try:
            await bot.send_message(
                int(ADMIN_CHAT_ID),
                order_text,
                reply_markup=admin_action_kb(user.id),
                parse_mode="HTML",
            )
        except Exception as e:
            logging.error(f"Помилка відправки адміну: {e}")
    else:
        logging.warning("ADMIN_CHAT_ID не задано в середовищі!")

    await state.clear()
    if call.message:
        try:
            await call.message.edit_text(
                "⏳ <b>Оплату надіслано на перевірку адміністратору.</b>\n\n"
                "Будь ласка, очікуйте. Як тільки кошти надійдуть, бот автоматично видасть вам товар.",
                parse_mode="HTML",
            )
        except Exception:
            await call.message.answer(
                "⏳ <b>Оплату надіслано на перевірку адміністратору.</b>\n\n"
                "Будь ласка, очікуйте. Як тільки кошти надійдуть, бот автоматично видасть вам товар.",
                parse_mode="HTML",
            )
    await call.answer()


@router.callback_query(F.data.startswith("approve:"))
async def approve_order(call: CallbackQuery, bot: Bot):
    try:
        user_id = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        return await call.answer("Некоректний ID замовлення", show_alert=True)

    order_data = PENDING_ORDERS.get(user_id)
    if not order_data:
        return await call.answer("Дані замовлення не знайдено або вже застаріли.", show_alert=True)

    delivery_content = order_data.get("delivery_content", "Ось ваше замовлення!")

    try:
        await bot.send_message(
            user_id,
            f"✅ <b>Оплату успішно підтверджено!</b> Дякуємо за покупку.\n\n{delivery_content}",
            parse_mode="HTML",
        )

        if call.message:
            try:
                await call.message.edit_text(
                    (call.message.html_text or "") + "\n\n✅ <b>СТАТУС: Підтверджено та успішно видано</b>",
                    parse_mode="HTML",
                )
            except Exception:
                pass

        PENDING_ORDERS.pop(user_id, None)
        await call.answer("Замовлення підтверджено, товар надіслано покупцю.")
    except Exception as e:
        await call.answer(f"Помилка при видачі клієнту: {e}", show_alert=True)


@router.callback_query(F.data.startswith("reject:"))
async def reject_order(call: CallbackQuery, bot: Bot):
    try:
        user_id = int(call.data.split(":")[1])
    except (IndexError, ValueError):
        return await call.answer("Некоректний ID замовлення", show_alert=True)

    try:
        await bot.send_message(
            user_id,
            "❌ На жаль, вашу оплату не було підтверджено системою чи адміністратором. Якщо виникли питання, зверніться до підтримки.",
        )

        if call.message:
            try:
                await call.message.edit_text(
                    (call.message.html_text or "") + "\n\n❌ <b>СТАТУС: Відхилено</b>",
                    parse_mode="HTML",
                )
            except Exception:
                pass

        PENDING_ORDERS.pop(user_id, None)
        await call.answer("Замовлення відхилено.")
    except Exception as e:
        await call.answer(f"Помилка: {e}", show_alert=True)


# ---------------------------------------------------------------------------
# ЗАПУСК БОТА
# ---------------------------------------------------------------------------

async def main():
    if not BOT_TOKEN:
        raise SystemExit("Помилка: не задано BOT_TOKEN у середовищі виконання!")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    bot = Bot(BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    logging.info("Бот успішно запущено та готовий до роботи!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
