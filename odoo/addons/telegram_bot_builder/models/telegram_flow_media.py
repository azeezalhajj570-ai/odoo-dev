from odoo import models, fields

class TelegramFlowMedia(models.Model):
    _name = "telegram.flow.media"
    _description = "Media Node"

    media_type = fields.Selection([
        ("photo", "Photo"),
        ("video", "Video"),
        ("document", "Document"),
    ], required=True, default="photo")

    file_url = fields.Char(required=True, help="Public URL of the file")
    caption = fields.Text()

    next_node_id = fields.Many2one(
        "telegram.flow.node",
        string="Next Node"
    )
