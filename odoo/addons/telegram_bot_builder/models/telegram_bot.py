from odoo import models, fields

class TelegramBot(models.Model):
    _name = "telegram.bot"
    _description = "Telegram Bot"

    name = fields.Char(required=True)
    token = fields.Char(required=True, help="Telegram Bot Token from BotFather")
    active = fields.Boolean(default=True)

    command_ids = fields.One2many(
        "telegram.command",
        "bot_id",
        string="Commands"
    )

    flow_ids = fields.One2many(
        "telegram.flow",
        "bot_id",
        string="Flows"
    )
