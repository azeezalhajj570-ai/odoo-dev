{
    "name": "Telegram Bot Builder",
    "version": "18.0.1.0.0",
    "category": "Tools",
    "summary": "Dynamic Telegram Bot Builder for Odoo 18",
    "description": """
        Build and manage Telegram bots dynamically within Odoo.
        Features:
        - Visual Flow Builder
        - Inline Buttons & Callbacks
        - User State Persistence
        - Logic Conditions & Variables
        - Media & Delays
        - Subscriptions & Monetization
    """,
    "depends": ["base", "web"],
    "data": [
        "security/ir.model.access.csv",
        "data/cron.xml",
        "views/bot_views.xml",
        "views/flow_views.xml",
        "views/node_views.xml",
        "views/button_views.xml",
        "views/subscription_views.xml",
        "views/variable_views.xml",
        "views/condition_views.xml",
        "views/delay_views.xml",
        "views/media_views.xml",
        "views/menu_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "telegram_bot_builder/static/src/js/flow_canvas.js",
            "telegram_bot_builder/static/src/xml/flow_canvas.xml",
        ],
    },
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
