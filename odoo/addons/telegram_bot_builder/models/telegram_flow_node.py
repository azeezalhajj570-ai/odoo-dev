from odoo import models, fields

class TelegramFlowNode(models.Model):
    _name = "telegram.flow.node"
    _description = "Telegram Flow Node"

    name = fields.Char(required=True)
    flow_id = fields.Many2one("telegram.flow", required=True, ondelete="cascade")

    node_type = fields.Selection([
        ("message", "Message"),
        ("condition", "Condition"),
        ("delay", "Delay"),
        ("variable", "Variable Operation"),
        ("media", "Media"),
    ], default="message", required=True)

    # Message Type
    message = fields.Text(help="Message text to send")
    button_ids = fields.One2many(
        "telegram.flow.button",
        "node_id",
        string="Buttons"
    )

    # Link to specialized models (will be created later)
    condition_id = fields.Many2one("telegram.flow.condition", string="Condition Logic")
    delay_id = fields.Many2one("telegram.flow.delay", string="Delay Config")
    variable_id = fields.Many2one("telegram.flow.variable", string="Variable Logic")
    media_id = fields.Many2one("telegram.flow.media", string="Media Config")
