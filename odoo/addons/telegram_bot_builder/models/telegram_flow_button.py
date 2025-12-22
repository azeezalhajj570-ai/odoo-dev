from odoo import models, fields
import uuid

class TelegramFlowButton(models.Model):
    _name = "telegram.flow.button"
    _description = "Telegram Flow Button"

    label = fields.Char(required=True)
    callback_data = fields.Char(required=True, default=lambda self: str(uuid.uuid4())[:8])

    node_id = fields.Many2one(
        "telegram.flow.node",
        required=True,
        ondelete="cascade"
    )

    next_node_id = fields.Many2one(
        "telegram.flow.node",
        string="Next Node",
        help="Node to execute when this button is clicked"
    )
