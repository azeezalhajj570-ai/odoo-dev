from odoo import models, fields

class TelegramUserState(models.Model):
    _name = "telegram.user.state"
    _description = "Telegram User State"
    _rec_name = "chat_id"

    bot_id = fields.Many2one("telegram.bot", required=True, ondelete="cascade")
    chat_id = fields.Char(required=True, index=True)
    
    current_node_id = fields.Many2one("telegram.flow.node", string="Current Node")
    
    # Store variables as simple dictionary in JSON
    data = fields.Json(default=dict, string="User Variables")
