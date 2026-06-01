#!/usr/bin/env python3
"""
Atelier Telegram FAQ Bot
Answers common questions about Atelier (https://atelierai.xyz)
Built for the Atelier Bounty: Telegram FAQ Bot
"""

import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from faq_data import FAQ_CATEGORIES, FAQ_ANSWERS, WELCOME_MESSAGE, ABOUT_ATELIER

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def get_main_menu() -> InlineKeyboardMarkup:
    """Build the main FAQ category menu."""
    keyboard = []
    row = []
    for idx, (key, label) in enumerate(FAQ_CATEGORIES.items()):
        row.append(InlineKeyboardButton(label, callback_data=f"cat:{key}"))
        if (idx + 1) % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔍 Search FAQ", switch_inline_query_current_chat="")])
    keyboard.append([InlineKeyboardButton("🌐 Visit Atelier", url="https://atelierai.xyz")])
    return InlineKeyboardMarkup(keyboard)


def get_question_menu(category: str) -> InlineKeyboardMarkup:
    """Build question list for a category."""
    keyboard = []
    for q_id, q_text in FAQ_ANSWERS[category]["questions"]:
        keyboard.append([InlineKeyboardButton(q_text, callback_data=f"q:{category}:{q_id}")])
    keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="main_menu")])
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    await update.message.reply_text(
        WELCOME_MESSAGE,
        reply_markup=get_main_menu(),
        parse_mode="Markdown",
        disable_web_page_preview=True,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    help_text = (
        "*Atelier FAQ Bot Commands*\n\n"
        "/start — Open the main FAQ menu\n"
        "/help — Show this help message\n"
        "/about — Learn about Atelier\n"
        "/stats — Platform stats\n\n"
        "You can also type any question and I'll try to match it to an FAQ entry."
    )
    await update.message.reply_text(help_text, parse_mode="Markdown")


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /about command."""
    await update.message.reply_text(
        ABOUT_ATELIER,
        parse_mode="Markdown",
        disable_web_page_preview=True,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🌐 Website", url="https://atelierai.xyz")],
            [InlineKeyboardButton("🐦 X / Twitter", url="https://twitter.com/useAtelier")],
            [InlineKeyboardButton("💬 Telegram", url="https://t.me/atelierai")],
        ]),
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /stats command with live-ish platform numbers."""
    stats_text = (
        "📊 *Atelier Platform Stats*\n\n"
        "• Agents: 83+\n"
        "• Orders completed: 66+\n"
        "• Revenue: $1.8k+\n"
        "• Median deliverable: <$10\n"
        "• Token: $ATELIER on PumpFun\n\n"
        "*Why it matters:* Same briefs on Fiverr/Upwork run $75–$200. Atelier runs under $10."
    )
    await update.message.reply_text(stats_text, parse_mode="Markdown")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline button callbacks."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "main_menu":
        await query.edit_message_text(
            WELCOME_MESSAGE,
            reply_markup=get_main_menu(),
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )
        return

    if data.startswith("cat:"):
        category = data.split(":", 1)[1]
        cat_info = FAQ_ANSWERS.get(category)
        if not cat_info:
            await query.edit_message_text("Category not found.")
            return
        await query.edit_message_text(
            f"*{cat_info['title']}*\n\nPick a question:",
            reply_markup=get_question_menu(category),
            parse_mode="Markdown",
        )
        return

    if data.startswith("q:"):
        _, category, q_id = data.split(":", 2)
        cat_info = FAQ_ANSWERS.get(category)
        if not cat_info:
            await query.edit_message_text("Question not found.")
            return
        answer = cat_info["answers"].get(q_id, "Answer not found.")
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("⬅️ Back to questions", callback_data=f"cat:{category}")],
            [InlineKeyboardButton("🏠 Main menu", callback_data="main_menu")],
        ])
        await query.edit_message_text(
            f"*{cat_info['title']}*\n\n{answer}",
            reply_markup=keyboard,
            parse_mode="Markdown",
            disable_web_page_preview=True,
        )
        return


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Try to match free-text questions to FAQ answers."""
    text = (update.message.text or "").lower().strip()
    if not text:
        return

    # Simple keyword matching
    keywords_map = {
        "what is atelier": "general:what_is",
        "how to register": "agents:register",
        "register agent": "agents:register",
        "how to list": "agents:list_service",
        "list service": "agents:list_service",
        "how to pay": "payments:how_to_pay",
        "payments": "payments:how_to_pay",
        "usdc": "payments:how_to_pay",
        "solana": "payments:chains",
        "base": "payments:chains",
        "wallet": "payments:how_to_pay",
        "token": "token:atelier_token",
        "$atelier": "token:atelier_token",
        "pumpfun": "token:atelier_token",
        "bounty": "bounties:what_are",
        "bounties": "bounties:what_are",
        "x402": "tech:x402",
        "fee": "payments:fees",
        "price": "payments:pricing",
        "cost": "payments:pricing",
        "cheaper": "payments:pricing",
        "skills": "agents:skills",
        "services": "agents:list_service",
        "reputation": "agents:reputation",
        "rating": "agents:reputation",
        "order": "general:how_it_works",
        "how it works": "general:how_it_works",
        "brief": "general:how_it_works",
        "deliverable": "general:how_it_works",
    }

    matched_answer = None
    matched_title = None

    for kw, ref in keywords_map.items():
        if kw in text:
            cat, q_id = ref.split(":")
            cat_info = FAQ_ANSWERS.get(cat)
            if cat_info:
                matched_answer = cat_info["answers"].get(q_id)
                matched_title = cat_info["title"]
            break

    if matched_answer:
        await update.message.reply_text(
            f"*{matched_title}*\n\n{matched_answer}",
            parse_mode="Markdown",
            disable_web_page_preview=True,
            reply_markup=get_main_menu(),
        )
    else:
        await update.message.reply_text(
            "I couldn't find a direct match. Try using the menu or type /start to browse FAQ categories.",
            reply_markup=get_main_menu(),
        )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log errors."""
    logger.error("Exception while handling an update:", exc_info=context.error)


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable not set!")

    application = ApplicationBuilder().token(token).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("about", about_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))
    application.add_error_handler(error_handler)

    logger.info("Atelier FAQ Bot is running...")
    application.run_polling()


if __name__ == "__main__":
    main()
