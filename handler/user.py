from telebot import types
from database import Session
from models import Product, User

session = Session()


def register_user_handler(bot):

    @bot.message_handler(commands=['start'])
    def start(message):
        user = session.query(User).filter_by(chat_id=message.chat.id).first()
        if not user:
            user = User(name=message.from_user.first_name,
                        chat_id=message.chat.id,
                        username=message.from_user.username,
                        phone_number=""
            )
            session.add(user)
            session.commit()
            bot.send_message(message.chat.id, "Account is created, Welcome!")
        bot.send_message(message.chat.id, "For list of products: /products")


    @bot.message_handler(commands=['products'])
    def show_products(message):
        products = session.query(Product).filter_by(is_available=True).all()

        markup = types.InlineKeyboardMarkup()
        for product in products:
            markup.add(types.InlineKeyboardButton(
                text=f"📦{product.name} - 💰{product.price} USD",
                callback_data=f"buy_{product.id}"
            ))

        bot.send_message(message.chat.id, "Our Products:", reply_markup=markup)

    @bot.callback_query_handler(func=lambda call: call.data.startswith('buy_'))
    def handle_buy(call):
        product_id = int(call.data.split('_')[1])
        product = session.query(Product).get(product_id)

        if not product:
            bot.send_message(call.message.chat.id, "❌ Couldn't find product with that ID.")
            bot.answer_callback_query(call.id)
            return

        with open(product.image_path, 'rb') as img:
            bot.send_photo(
                call.message.chat.id,
                img,
                caption=(
                    f"🆔 {product.id}\n"
                    f"📦 {product.name}\n"
                    f"💰 {product.price} USD\n"
                    f"📝 {product.description}"
                ),
            )

        bot.answer_callback_query(call.id)
