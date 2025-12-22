from odoo import models, fields

class TelegramFlowDelay(models.Model):
    _name = "telegram.flow.delay"
    _description = "Telegram Flow Delay"

    name = fields.Char(required=True)
    delay_seconds = fields.Integer(required=True, default=60)

    next_node_id = fields.Many2one(
        "telegram.flow.node", 
        string="Next Node",
        help="Node to execute after delay"
    )
