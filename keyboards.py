from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🚚 Доставка и Самовывоз", callback_data="delivery")],
        [InlineKeyboardButton("🔧 Гарантия и Ремонт", callback_data="warranty")],
        [InlineKeyboardButton("📦 Товары и Наличие", callback_data="products")],
        [InlineKeyboardButton("👨‍💻 Связаться с оператором", callback_data="operator")]
    ])

def delivery_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Какие сроки доставки?", callback_data="delivery_q1")],
        [InlineKeyboardButton("Сколько стоит доставка?", callback_data="delivery_q2")],
        [InlineKeyboardButton("Как изменить адрес/дату доставки?", callback_data="delivery_q3")],
        [InlineKeyboardButton("Где пункты самовывоза?", callback_data="delivery_q4")],
        [InlineKeyboardButton("⬅️ Главное меню", callback_data="main")]
    ])

def warranty_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Срок гарантии на технику?", callback_data="warranty_q5")],
        [InlineKeyboardButton("Куда обращаться по гарантии?", callback_data="warranty_q6")],
        [InlineKeyboardButton("Документы для гарантии?", callback_data="warranty_q7")],
        [InlineKeyboardButton("⬅️ Главное меню", callback_data="main")]
    ])

def products_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Проверить наличие товара", callback_data="products_q8")],
        [InlineKeyboardButton("Забронировать товар", callback_data="products_q9")],
        [InlineKeyboardButton("Найти аналоги дешевле", callback_data="products_q10")],
        [InlineKeyboardButton("⬅️ Главное меню", callback_data="main")]
    ])

def feedback_menu(section):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Да", callback_data=f"feedback_yes_{section}"),
            InlineKeyboardButton("❌ Нет", callback_data=f"feedback_no_{section}")
        ],
        [InlineKeyboardButton("⬅️ Назад в раздел", callback_data=section)],
        [InlineKeyboardButton("⬅️ Главное меню", callback_data="main")]
    ])

def operator_confirmation():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👨‍💻 Да, связать с оператором", callback_data="operator_confirm")],
        [InlineKeyboardButton("⬅️ Главное меню", callback_data="main")]
    ])

def cancel_button():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("❌ Отмена", callback_data="cancel")]
    ])

def feedback_ai_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Ответ помог", callback_data="ai_feedback_yes"),
            InlineKeyboardButton("❌ Ответ неверен", callback_data="ai_feedback_no"),
        ],
        [InlineKeyboardButton("👨‍💻 С оператором", callback_data="ai_feedback_operator")]
    ])