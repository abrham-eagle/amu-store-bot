import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, ConversationHandler

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Define states for conversation
PRODUCT_CODE, USERNAME, GENDER, BLOCK, ROOM, PHONE, PAYMENT = range(7)

# Mock product database - USE REAL IMAGE URLs!
products = {
    "001": {"name": "Cool T-Shirt", "price": "$20", "image_url": "https://via.placeholder.com/300x300.png?text=T-Shirt"},
    "002": {"name": "Awesome Cap", "price": "$15", "image_url": "https://via.placeholder.com/300x300.png?text=Cap"},
}

# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome! Please send me the product code (e.g., 001, 002, etc.):")
    return PRODUCT_CODE

# Handle product code - FIXED!
async def product_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()
    if code not in products:
        await update.message.reply_text("❌ Invalid product code. Try again:")
        return PRODUCT_CODE

    product = products[code]
    context.user_data['product_code'] = code
    
    # Try to send photo, if fails send text only
    try:
        await update.message.reply_photo(
            photo=product['image_url'],
            caption=f"✅ Product Found!\nName: {product['name']}\nPrice: {product['price']}\n\nNow, please enter your username:"
        )
    except Exception as e:
        logger.error(f"Error sending photo: {e}")
        await update.message.reply_text(
            f"✅ Product Found!\nName: {product['name']}\nPrice: {product['price']}\n\nNow, please enter your username:"
        )
    
    return USERNAME

# Handle username
async def username(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['username'] = update.message.text
    await update.message.reply_text("Please enter your gender (Male/Female/Other):")
    return GENDER

# Handle gender
async def gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['gender'] = update.message.text
    await update.message.reply_text("Enter your Block Number:")
    return BLOCK

# Handle block number
async def block(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['block'] = update.message.text
    await update.message.reply_text("Enter your Room Number:")
    return ROOM

# Handle room number
async def room(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['room'] = update.message.text
    await update.message.reply_text("Please share your phone number:")
    return PHONE

# Handle phone number
async def phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['phone'] = update.message.text
    await update.message.reply_text("Please send a screenshot of your payment:")
    return PAYMENT

# Handle payment screenshot - UPDATED FOR GROUP!
async def payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['payment_photo'] = update.message.photo[-1].file_id
        user_data = context.user_data

        # Format order summary
        order_summary = f"""
🛍️ NEW ORDER RECEIVED!
━━━━━━━━━━━━━━━━━━
**Product Code:** {user_data['product_code']}
**Username:** {user_data['username']}
**Gender:** {user_data['gender']}
**Block:** {user_data['block']}
**Room:** {user_data['room']}
**Phone:** {user_data['phone']}
━━━━━━━━━━━━━━━━━━
        """

        # Send order to GROUP 
        group_chat_id = "-1003081268106"  # ✅ YOUR GROUP ID
        
        # Send order info to group
        await context.bot.send_message(
            chat_id=group_chat_id, 
            text=order_summary,
            parse_mode="Markdown"  # Makes it look better!
        )
        
        # Send payment screenshot to group
        await context.bot.send_photo(
            chat_id=group_chat_id, 
            photo=user_data['payment_photo'],
            caption="💰 Payment Screenshot"
        )

        await update.message.reply_text("✅ Order received! We'll verify and notify you shortly.\n\nType /start to order again.")
        
    except Exception as e:
        logger.error(f"Error in payment: {e}")
        print(f"ERROR: {e}")  # Debug
        await update.message.reply_text("❌ Error processing payment. Please try again with /start")
    
    return ConversationHandler.END

# Cancel command
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Order canceled.")
    return ConversationHandler.END

# Main function
def main():
    # Get token from environment variable (for cloud)
    token = os.environ.get('BOT_TOKEN', "8452004258:AAE5rJvGdDGZmo4F5YFhgcCjNQPLcQM6kAE")
    application = Application.builder().token(token).build()
    # Set up conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler('start', start)],
        states={
            PRODUCT_CODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, product_code)],
            USERNAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, username)],
            GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, gender)],
            BLOCK: [MessageHandler(filters.TEXT & ~filters.COMMAND, block)],
            ROOM: [MessageHandler(filters.TEXT & ~filters.COMMAND, room)],
            PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, phone)],
            PAYMENT: [MessageHandler(filters.PHOTO, payment)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )

    application.add_handler(conv_handler)
    
    # Start the bot
    print("🤖 Bot is starting...")
    application.run_polling()

if __name__ == '__main__':
    main()