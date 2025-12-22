from odoo import models, fields

class TelegramSubscription(models.Model):
    _name = "telegram.subscription"
    _description = "User Subscription"

    user_id = fields.Many2one("res.users", required=True)
    plan_id = fields.Many2one("telegram.plan", required=True)
    active = fields.Boolean(default=True)
