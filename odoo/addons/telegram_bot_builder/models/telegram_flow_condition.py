from odoo import models, fields

class TelegramFlowCondition(models.Model):
    _name = "telegram.flow.condition"
    _description = "Telegram Flow Condition"

    name = fields.Char(required=True)

    variable = fields.Char(required=True, help="Variable name to check from user state")
    operator = fields.Selection([
        ("==", "Equals"),
        ("!=", "Not Equals"),
        (">", "Greater Than"),
        ("<", "Less Than"),
        ("exists", "Exists"),
    ], required=True, default="==")

    value = fields.Char(help="Value to compare against")

    true_node_id = fields.Many2one(
        "telegram.flow.node", 
        string="If True",
        help="Node to go to if condition is met"
    )
    false_node_id = fields.Many2one(
        "telegram.flow.node", 
        string="If False",
        help="Node to go to if condition is NOT met"
    )
