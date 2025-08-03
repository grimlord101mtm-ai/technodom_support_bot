from config import Config

class Responses:
    @staticmethod
    def welcome():
        return "Привет! Я умный помощник ТехноДома. Задайте вопрос своими словами или выберите тему:"
    
    @staticmethod
    def delivery_q1():
        return "🚚 <b>Какие сроки доставки?</b>\n\nСтандартная доставка 1-3 дня по городу, 3-7 дней по области. Точную дату согласует менеджер после оформления."
    
    @staticmethod
    def delivery_q2():
        return "💰 <b>Сколько стоит доставка?</b>\n\n• По городу: 500₽\n• За чертой города: +30₽/км\n• Самовывоз: бесплатно"
    
    @staticmethod
    def delivery_q3():
        return f"🔄 <b>Как изменить адрес/дату доставки?</b>\n\nПозвоните нам по тел. {Config.SUPPORT_PHONE} или напишите оператору с номером заказа."
    
    @staticmethod
    def delivery_q4():
        return f"📍 <b>Где находятся пункты самовывоза?</b>\n\nАдреса пунктов: {Config.PICKUP_POINTS_URL}\nРежим работы: Пн-Вс, 10:00-21:00"
    
    @staticmethod
    def warranty_q5():
        return "📅 <b>Срок гарантии на технику?</b>\n\nГарантия 1-2 года в зависимости от бренда. Точный срок указан в гарантийном талоне и на нашем сайте."
    
    @staticmethod
    def warranty_q6():
        return f"🔧 <b>Куда обращаться по гарантии?</b>\n\n• Телефон: {Config.SUPPORT_PHONE}\n• Обратитесь в любой магазин с чеком и гарантийным талоном"
    
    @staticmethod
    def warranty_q7():
        return "📄 <b>Документы для гарантии?</b>\n\nОбязательно сохраняйте:\n• Товарный/кассовый чек\n• Заполненный гарантийный талон\n\nБез чека гарантия не предоставляется!"
    
    @staticmethod
    def products_q8():
        return "🛒 <b>Наличие товара</b>\n\nАктуальное наличие смотрите на сайте в карточке товара. Или уточните у оператора, назвав артикул/модель."
    
    @staticmethod
    def products_q9():
        return "🔒 <b>Бронь товара</b>\n\nБронь на 24 часа. Для бронирования:\n• Оформите заказ на сайте с выбором 'Самовывоз'\n• Позвоните в магазин"
    
    @staticmethod
    def products_q10():
        return "🔍 <b>Поиск аналогов</b>\n\n• Используйте фильтры по цене на сайте\n• Уточните у оператора, описав критерии"
    
    @staticmethod
    def feedback_request():
        return "Этот ответ был полезен?"
    
    @staticmethod
    def negative_feedback():
        return "Жаль, что ответ не помог. Хотите уточнить у оператора?"
    
    @staticmethod
    def operator_request():
        return f"Опишите, пожалуйста, ваш вопрос кратко (максимум {Config.MAX_QUESTION_LENGTH} символов). Оператор свяжется с вами в рабочее время ({Config.SUPPORT_HOURS})."
    
    @staticmethod
    def appeal_registered(appeal_id):
        return f"✅ Ваш запрос передан оператору. Ожидайте ответа в рабочее время.\n\nНомер обращения: <b>{appeal_id}</b>"
    
    @staticmethod
    def ai_error():
        return "⚠️ Не удалось обработать ваш вопрос. Пожалуйста, попробуйте переформулировать или выберите тему ниже."
    
    @staticmethod
    def sensitive_topic_detected():
        return "🔒 Ваш вопрос касается чувствительной темы. Для решения вопроса, пожалуйста, свяжитесь с оператором."
    
    @staticmethod
    def question_too_long():
        return f"⚠️ Ваше сообщение слишком длинное. Пожалуйста, сократите его до {Config.MAX_QUESTION_LENGTH} символов и попробуйте снова."