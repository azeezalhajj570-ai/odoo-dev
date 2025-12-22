from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)

class TelegramWebhook(http.Controller):

    @http.route(
        "/telegram/webhook/<int:bot_id>",
        type="json", auth="public", methods=["POST"], csrf=False
    )
    def telegram_webhook(self, bot_id, **payload):
        _logger.info(f"Received webhook for bot {bot_id}: {payload}")
        bot = request.env["telegram.bot"].sudo().browse(bot_id)
        if not bot.exists():
            return {"error": "Bot not found"}
            
        request.env["telegram.runtime"].sudo().process_update(bot, payload)
        return {"status": "ok"}
