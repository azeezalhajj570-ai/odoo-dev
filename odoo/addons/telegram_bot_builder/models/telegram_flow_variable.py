from odoo import models, fields

class TelegramFlowVariable(models.Model):
    _name = "telegram.flow.variable"
    _description = "Flow Variable Operation"

    name = fields.Char(required=True)

    variable = fields.Char(required=True, help="Variable name to modify")
    operation = fields.Selection([
        ("set", "Set"),
        ("add", "Add"),
        ("sub", "Subtract"),
    ], required=True, default="set")

    value = fields.Char(required=True, help="Value to use in operation")

    next_node_id = fields.Many2one(
        "telegram.flow.node",
        string="Next Node"
    )
