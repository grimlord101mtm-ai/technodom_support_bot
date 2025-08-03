import os
import logging
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)
from config import Config
from gigachat_integration import GigaChatIntegration
from database import Database
from keyboards import *
from responses import Responses
from logger import log_interaction

# --- Инициализация ---
db = Database()
ai_engine = GigaChatIntegration()

# --- Состояния ---
OPERATOR_QUESTION, AI_FEEDBACK = range(2)

# --- Настройка логов ---
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Основные обработчики ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await log_interaction(
        user_id=user.id,
        username=user.username,
        response_type="command",
        response_content="/start"
    )
    
    await update.message.reply_text(
        Responses.welcome(),
        reply_markup=main_menu(),
        parse_mode='HTML'
    )
    return ConversationHandler.END

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help - показывает справку по боту"""
    help_text = """
🤖 <b>ТехноДом Бот-помощник</b>
    
Я помогаю быстро получать информацию по магазину бытовой техники "ТехноДом". Вот что я умею:

🛎 <b>Основные команды:</b>
/start - начать работу с ботом
/help - показать эту справку

🔍 <b>Как я работаю:</b>
1. Выберите нужную категорию в меню
2. Я отвечу на ваш вопрос автоматически
3. Если ответ не помог - нажмите "Нет" и перейдите к оператору

🤖 <b>Искусственный интеллект:</b>
- Можете задать вопрос в свободной форме
- Я постараюсь понять и дать точный ответ
- Не отвечаю на вопросы о гарантии, возвратах, юр. вопросах - их сразу передаю оператору

🕒 <b>Оператор поддержки:</b>
- Работает: {support_hours}
- Телефон: {support_phone}
- Пишите кратко и по делу - так оператор быстрее поможет

👉 Просто начните вводить свой вопрос или выберите категорию ниже:
""".format(
        support_hours=Config.SUPPORT_HOURS,
        support_phone=Config.SUPPORT_PHONE
    )

    user = update.effective_user
    await log_interaction(
        user_id=user.id,
        username=user.username,
        response_type="command",
        response_content="/help"
    )
    
    await update.message.reply_text(
        help_text,
        reply_markup=main_menu(),
        parse_mode='HTML'
    )
    return ConversationHandler.END

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user = query.from_user
    data = query.data
    
    # Логирование нажатия кнопки
    await log_interaction(
        user_id=user.id,
        username=user.username,
        response_type="button",
        response_content=data
    )
    
    # Главное меню
    if data == "main":
        await query.edit_message_text(
            Responses.welcome(),
            reply_markup=main_menu(),
            parse_mode='HTML'
        )
        return ConversationHandler.END
    
    # Разделы
    elif data == "delivery":
        await query.edit_message_text(
            "🚚 Выберите вопрос по доставке:",
            reply_markup=delivery_menu(),
            parse_mode='HTML'
        )
    
    elif data == "warranty":
        await query.edit_message_text(
            "🔧 Выберите вопрос по гарантии:",
            reply_markup=warranty_menu(),
            parse_mode='HTML'
        )
    
    elif data == "products":
        await query.edit_message_text(
            "📦 Выберите вопрос по товарам:",
            reply_markup=products_menu(),
            parse_mode='HTML'
        )
    
    # Вопросы доставки
    elif data == "delivery_q1":
        await show_answer(query, Responses.delivery_q1(), "delivery")
    
    elif data == "delivery_q2":
        await show_answer(query, Responses.delivery_q2(), "delivery")
    
    elif data == "delivery_q3":
        await show_answer(query, Responses.delivery_q3(), "delivery")
    
    elif data == "delivery_q4":
        await show_answer(query, Responses.delivery_q4(), "delivery")
    
    # Вопросы гарантии
    elif data == "warranty_q5":
        await show_answer(query, Responses.warranty_q5(), "warranty")
    
    elif data == "warranty_q6":
        await show_answer(query, Responses.warranty_q6(), "warranty")
    
    elif data == "warranty_q7":
        await show_answer(query, Responses.warranty_q7(), "warranty")
    
    # Вопросы товаров
    elif data == "products_q8":
        await show_answer(query, Responses.products_q8(), "products")
    
    elif data == "products_q9":
        await show_answer(query, Responses.products_q9(), "products")
    
    elif data == "products_q10":
        await show_answer(query, Responses.products_q10(), "products")
    
    # Обратная связь
    elif data.startswith("feedback_"):
        feedback_type, section = data.split("_")[1], data.split("_")[2]
        
        if feedback_type == "no":
            await query.edit_message_text(
                Responses.negative_feedback(),
                reply_markup=operator_confirmation(),
                parse_mode='HTML'
            )
        else:
            await query.edit_message_text(
                "Рады, что помогли! Чем еще помочь?",
                reply_markup=main_menu(),
                parse_mode='HTML'
            )
    
    # Связь с оператором
    elif data == "operator" or data == "operator_confirm":
        await ask_operator_assistance(query, context)
        return OPERATOR_QUESTION
    
    # Отмена операции
    elif data == "cancel":
        await query.edit_message_text(
            "Операция отменена",
            reply_markup=main_menu()
        )
        return ConversationHandler.END
    
    # Обратная связь для ИИ
    elif data.startswith("ai_feedback_"):
        return await handle_ai_feedback(update, context)
    
    return ConversationHandler.END

async def show_answer(query, answer, section):
    await query.edit_message_text(
        answer,
        reply_markup=feedback_menu(section),
        parse_mode='HTML'
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_question = update.message.text
    
    # Если мы в состоянии ожидания вопроса для оператора
    if context.user_data.get('waiting_for_operator'):
        return await handle_operator_question(update, context)
    
    # Логирование вопроса
    await log_interaction(
        user_id=user.id,
        username=user.username,
        question=user_question
    )
    
    # Проверка на чувствительные темы
    if ai_engine.requires_operator(user_question):
        context.user_data['current_question'] = user_question
        await update.message.reply_text(
            Responses.sensitive_topic_detected(),
            reply_markup=operator_confirmation(),
            parse_mode='HTML'
        )
        return OPERATOR_QUESTION
    
    # Обработка ИИ
    return await handle_ai_question(update, context, user_question)

async def handle_ai_question(update: Update, context: ContextTypes.DEFAULT_TYPE, user_question: str):
    user = update.effective_user
    
    # Сохраняем вопрос для возможной обратной связи
    context.user_data['current_question'] = user_question
    
    # Получение ответа от ИИ
    ai_response = await ai_engine.get_ai_response(user_question)
    
    if ai_response:
        # Сохраняем ответ для обратной связи
        context.user_data['ai_response'] = ai_response
        
        await update.message.reply_text(
            f"🤖 Автоматический ответ:\n\n{ai_response}",
            reply_markup=feedback_ai_menu(),
            parse_mode='HTML'
        )
        
        # Логирование ответа ИИ
        await log_interaction(
            user_id=user.id,
            username=user.username,
            question=user_question,
            response_type="ai",
            response_content=ai_response,
            ai_confidence=0.8
        )
        
        return AI_FEEDBACK
    else:
        await update.message.reply_text(
            Responses.ai_error(),
            reply_markup=main_menu(),
            parse_mode='HTML'
        )
        return ConversationHandler.END

async def ask_operator_assistance(query, context: ContextTypes.DEFAULT_TYPE):
    # Устанавливаем флаг, что ожидаем вопрос для оператора
    context.user_data['waiting_for_operator'] = True
    
    await query.edit_message_text(
        Responses.operator_request(),
        reply_markup=cancel_button(),
        parse_mode='HTML'
    )
    return OPERATOR_QUESTION

async def handle_operator_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    question = update.message.text
    
    # Убираем флаг ожидания
    context.user_data.pop('waiting_for_operator', None)
    
    # Проверка длины вопроса
    if len(question) > Config.MAX_QUESTION_LENGTH:
        await update.message.reply_text(
            Responses.question_too_long(),
            reply_markup=cancel_button(),
            parse_mode='HTML'
        )
        return OPERATOR_QUESTION
    
    # Регистрация обращения
    appeal_id = await db.log_appeal(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        question=question
    )
    
    # Логирование обращения
    await log_interaction(
        user_id=user.id,
        username=user.username,
        question=question,
        response_type="operator",
        response_content=f"Обращение зарегистрировано: {appeal_id}",
        appeal_id=appeal_id
    )
    
    await update.message.reply_text(
        Responses.appeal_registered(appeal_id),
        reply_markup=main_menu(),
        parse_mode='HTML'
    )
    
    return ConversationHandler.END

async def handle_ai_feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    feedback_type = query.data.split("_")[-1]
    user = query.from_user
    
    # Получаем сохраненные данные
    question = context.user_data.get('current_question', '')
    ai_response = context.user_data.get('ai_response', '')
    
    if feedback_type == "no":
        # Регистрируем обращение как ошибку ИИ
        appeal_id = await db.log_appeal(
            user_id=user.id,
            username=user.username,
            first_name=user.first_name,
            question=f"AI_ERROR: {question}"
        )
        
        await query.edit_message_text(
            "⚠️ Спасибо за обратную связь! Ваш вопрос передан оператору для анализа.",
            reply_markup=main_menu(),
            parse_mode='HTML'
        )
        
        # Логируем отрицательную обратную связь
        await log_interaction(
            user_id=user.id,
            username=user.username,
            question=question,
            response_type="ai",
            response_content=ai_response,
            ai_confidence=0.8,
            feedback="negative",
            appeal_id=appeal_id
        )
    
    elif feedback_type == "yes":
        await query.edit_message_text(
            "✅ Спасибо, что подтвердили полезность ответа! Чем еще помочь?",
            reply_markup=main_menu(),
            parse_mode='HTML'
        )
        
        # Логируем положительную обратную связь
        await log_interaction(
            user_id=user.id,
            username=user.username,
            question=question,
            response_type="ai",
            response_content=ai_response,
            ai_confidence=0.8,
            feedback="positive"
        )
    
    elif feedback_type == "operator":
        # Переводим к оператору
        context.user_data['current_question'] = question
        await ask_operator_assistance(query, context)
        return OPERATOR_QUESTION
    
    # Очищаем временные данные
    context.user_data.pop('current_question', None)
    context.user_data.pop('ai_response', None)
    
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Очищаем временные данные
    context.user_data.pop('waiting_for_operator', None)
    context.user_data.pop('current_question', None)
    context.user_data.pop('ai_response', None)
    
    await update.message.reply_text(
        "Операция отменена",
        reply_markup=main_menu()
    )
    return ConversationHandler.END

async def init_db():
    """Инициализация базы данных при запуске"""
    await db.create_tables()

def main():
    """Функция для запуска бота"""
    # Создаем директорию для базы знаний, если её нет
    os.makedirs("knowledge_base", exist_ok=True)
    
    # Создаем базовые файлы знаний, если их нет
    if not os.path.exists("knowledge_base/main_kb.txt"):
        with open("knowledge_base/main_kb.txt", "w", encoding="utf-8") as f:
            f.write("# База знаний ТехноДома\n\n")
            f.write("## Контакты\n- Телефон: 8-800-555-XXXX\n")
            f.write("## Доставка\n- Сроки: 1-3 дня по городу\n")
    
    # Инициализация приложения
    application = Application.builder().token(Config.BOT_TOKEN).build()
    
    # Инициализация БД
    application.job_queue.run_once(lambda ctx: asyncio.create_task(init_db()), when=0)
    
    # Обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    
    # Основной обработчик колбэков
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    # Обработчик связи с оператором
    operator_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(handle_callback, pattern="^(operator|operator_confirm)$"),
            MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
        ],
        states={
            OPERATOR_QUESTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_operator_question)
            ],
            AI_FEEDBACK: [
                CallbackQueryHandler(handle_ai_feedback, pattern=r"^ai_feedback_(yes|no|operator)$")
            ]
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            CallbackQueryHandler(handle_callback, pattern="^cancel$")
        ]
    )
    application.add_handler(operator_handler)
    
    # Общий обработчик текста
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    # Запуск бота
    application.run_polling()

if __name__ == "__main__":
    main()