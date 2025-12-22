from odoo import models, fields

class TelegramPlan(models.Model):
    _name = "telegram.plan"
    _description = "Subscription Plan"

    name = fields.Char(required=True)
    price = fields.Float(required=True)

    max_bots = fields.Integer(default=1, help="Maximum number of bots allowed")
    max_users = fields.Integer(default=1000, help="Maximum number of users/chats allowed")
