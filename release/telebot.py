import dotenv
import asyncio
import base64
import io
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext
from gen import Gen
import threading
import time
from styles import styles  # Import styles if needed
# Load environment variables
dotenv.load_dotenv()
TOKEN = dotenv.get_key(dotenv.find_dotenv(), "BOT_TOKEN")
SECOND_BOT_TOKEN = dotenv.get_key(dotenv.find_dotenv(), "SECOND_BOT_TOKEN")  # Add this to your .env file

# Global variable to store second bot's chat ID
second_bot_chat_id = None
second_bot_instance = None
generator = None  # Initialize the generator variable

async def start(update: Update, context: CallbackContext) -> None:
    """Send a message when the command /start is issued."""
    print("Start command received")  # Debug print
    context.user_data["step"] = "prompt"
    await update.message.reply_text(
        "Welcome to the Image Generator Bot! Please enter your prompt for the image generation:"
    )

async def second_bot_start(update: Update, context: CallbackContext) -> None:
    """Handle /start command for the second bot and store chat ID."""
    global second_bot_chat_id
    second_bot_chat_id = update.effective_chat.id
    await update.message.reply_text(
        "Second bot is now connected! You will receive images generated from the main bot here."
    )

async def handle_message(update: Update, context: CallbackContext) -> None:
    """Handle messages based on the current step in the conversation."""
    print(f"Message received: {update.message.text}")  # Debug print
    print(f"Current step: {context.user_data.get('step', 'None')}")  # Debug print
    
    if context.user_data.get("step") == "prompt":
        prompt = update.message.text
        context.user_data["prompt"] = prompt
        context.user_data["step"] = "style"
        print(f"Prompt saved: {prompt}")  # Debug print
        
        # Show style options as numbered list
        styles_text = "Please select a style for your image by typing the number:\n"
        for i, style in enumerate(styles, start=1):
            styles_text += f"{i}. {style}\n"

        await update.message.reply_text(styles_text)

    elif context.user_data.get("step") == "style":
        style_choice = update.message.text.strip()
        
        # Map numbers to style names
        style_map = {str(i + 1): style for i, style in enumerate(styles)}
        
        if style_choice in style_map:
            selected_style = style_map[style_choice]
            context.user_data["style"] = selected_style
            await update.message.reply_text(f"You selected the style: {selected_style}")
            await update.message.reply_text("Please wait while I generate your image...")
            
            # Get the prompt from user data
            prompt = context.user_data.get("prompt", "girl")
            img = generator.play(prompt, selected_style)  # returning base64 data
            print(f"Image generated with style {selected_style} for prompt '{prompt}'")  # Debug print
            
            # Send to main bot
            if img:
                # Convert base64 to bytes for Telegram
                image_bytes = base64.b64decode(img)
                image_file = io.BytesIO(image_bytes)
                image_file.name = 'generated_image.png'
                await update.message.reply_photo(photo=image_file, caption="Here's your generated image!")
            
            # Send to second bot if chat ID is available
            global second_bot_chat_id, second_bot_instance
            if second_bot_chat_id and second_bot_instance and img:
                try:
                    # Convert base64 to bytes for second bot too
                    image_bytes = base64.b64decode(img)
                    image_file = io.BytesIO(image_bytes)
                    image_file.name = 'generated_image.png'
                    await second_bot_instance.send_photo(
                        chat_id=second_bot_chat_id,
                        photo=image_file,
                        caption=f"Generated image with style: {selected_style}\nPrompt: {context.user_data.get('prompt', 'N/A')}"
                    )
                except Exception as e:
                    print(f"Failed to send image to second bot: {e}")
            
            # Reset user data and ask if they want to start again
            context.user_data.clear()
            await update.message.reply_text("Would you like to generate another image? Send /start to begin again.")
        else:
            await update.message.reply_text("Please enter a valid number (1-5) to select a style.")

def main() -> None:
    """Start both bots in separate threads."""
    global second_bot_instance, generator
    
    # Initialize the driver for image generation
    generator = Gen()
    
    # Store the second bot instance for sending messages
    second_bot_instance = Bot(token=SECOND_BOT_TOKEN)
    
    # Define function to run the main bot
    def run_main_bot():
        # Create a new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        main_application = Application.builder().token(TOKEN).build()
        main_application.add_handler(CommandHandler("start", start))
        main_application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        main_application.run_polling()
    
    # Define function to run the second bot
    def run_second_bot():
        # Create a new event loop for this thread
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        second_application = Application.builder().token(SECOND_BOT_TOKEN).build()
        second_application.add_handler(CommandHandler("start", second_bot_start))
        second_application.run_polling()
    
    # Create and start threads
    
    main_bot_thread = threading.Thread(target=run_main_bot)
    second_bot_thread = threading.Thread(target=run_second_bot)
    
    main_bot_thread.daemon = True
    second_bot_thread.daemon = True
    
    main_bot_thread.start()
    second_bot_thread.start()
    
    # Keep the main thread running
    try:
        # Keep the main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Bot stopped")

if __name__ == "__main__":
    main()