from odoo import models, fields

class TelegramFlow(models.Model):
    _name = "telegram.flow"
    _description = "Telegram Bot Flow"

    name = fields.Char(required=True)
    bot_id = fields.Many2one("telegram.bot", required=True, ondelete="cascade")

    start_node_id = fields.Many2one(
        "telegram.flow.node",
        string="Start Node",
        help="The first node to execute when this flow starts"
    )

    node_ids = fields.One2many(
        "telegram.flow.node",
        "flow_id",
        string="Nodes"
    )
