from odoo import models, fields

class TelegramCommand(models.Model):
    _name = "telegram.command"
    _description = "Telegram Command"

    name = fields.Char(required=True, help="Command name (e.g. /start)")
    response = fields.Text(required=True, help="Response text")

    bot_id = fields.Many2one(
        "telegram.bot",
        required=True,
        ondelete="cascade"
    )
