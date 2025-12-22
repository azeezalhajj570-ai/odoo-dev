import requests
import logging
from odoo import models, fields, api

_logger = logging.getLogger(__name__)

class TelegramRuntime(models.AbstractModel):
    _name = "telegram.runtime"
    _description = "Telegram Bot Runtime Engine"

    # -------------------------
    # UTILITIES
    # -------------------------
    def _get_state(self, bot, chat_id):
        state = self.env["telegram.user.state"].search([
            ("bot_id", "=", bot.id),
            ("chat_id", "=", str(chat_id))
        ], limit=1)

        if not state:
            state = self.env["telegram.user.state"].create({
                "bot_id": bot.id,
                "chat_id": str(chat_id),
                "data": {}
            })
        return state

    def _send_message(self, bot, chat_id, text, buttons=None):
        payload = {
            "chat_id": chat_id,
            "text": text,
        }
        if buttons:
            payload["reply_markup"] = {"inline_keyboard": buttons}

        url = f"https://api.telegram.org/bot{bot.token}/sendMessage"
        try:
            res = requests.post(url, json=payload, timeout=10)
            res.raise_for_status()
        except Exception as e:
            _logger.error(f"Failed to send message: {e}")

    # -------------------------
    # NODE EXECUTION
    # -------------------------
    def execute_node(self, bot, chat_id, node):
        state = self._get_state(bot, chat_id)
        # Update current node
        state.current_node_id = node.id

        if node.node_type == "message":
            keyboard = []
            # Group buttons (simplified: 1 per row for now, or all in rows)
            # Users might want grid layout later, but stacking is safe.
            for btn in node.button_ids:
                keyboard.append([{
                    "text": btn.label,
                    "callback_data": btn.callback_data
                }])

            self._send_message(bot, chat_id, node.message, keyboard)

        elif node.node_type == "condition":
            self._execute_condition(bot, chat_id, node, state)

        elif node.node_type == "variable":
            self._execute_variable(bot, chat_id, node, state)

        elif node.node_type == "media":
            self._execute_media(bot, chat_id, node)

        elif node.node_type == "delay":
            self._execute_delay(bot, chat_id, node)

    # -------------------------
    # LOGIC HANDLERS
    # -------------------------
    def _execute_condition(self, bot, chat_id, node, state):
        cond = node.condition_id
        if not cond:
            return 
            
        value = state.data.get(cond.variable)
        # Convert to string for comparison if needed, or keep type.
        # Simple comparison logic:
        result = False
        comp_val = cond.value

        if cond.operator == "exists":
            result = cond.variable in state.data
        else:
            # Type casting for math
            try:
                val_float = float(value) if value is not None else 0.0
                comp_float = float(comp_val) if comp_val else 0.0
                is_num = True
            except:
                is_num = False
            
            s_val = str(value) if value is not None else ""
            s_comp = str(comp_val) if comp_val else ""

            if cond.operator == "==":
                result = s_val == s_comp
            elif cond.operator == "!=":
                result = s_val != s_comp
            elif cond.operator == ">":
                result = val_float > comp_float if is_num else False
            elif cond.operator == "<":
                result = val_float < comp_float if is_num else False

        next_node = cond.true_node_id if result else cond.false_node_id
        if next_node:
            self.execute_node(bot, chat_id, next_node)

    def _execute_variable(self, bot, chat_id, node, state):
        var = node.variable_id
        current = state.data.get(var.variable, 0)
        
        # Helper to safely cast to int/float
        def to_num(x):
            try: return float(x)
            except: return 0.0

        if var.operation == "set":
            state.data[var.variable] = var.value
        elif var.operation == "add":
            state.data[var.variable] = to_num(current) + to_num(var.value)
        elif var.operation == "sub":
            state.data[var.variable] = to_num(current) - to_num(var.value)

        # Force write to save JSON
        state.write({"data": state.data})

        if var.next_node_id:
            self.execute_node(bot, chat_id, var.next_node_id)

    def _execute_media(self, bot, chat_id, node):
        media = node.media_id
        endpoint = f"send{media.media_type.capitalize()}" # sendPhoto, sendVideo...

        payload = {
            "chat_id": chat_id,
            media.media_type: media.file_url,
            "caption": media.caption or ""
        }
        
        url = f"https://api.telegram.org/bot{bot.token}/{endpoint}"
        try:
            requests.post(url, json=payload, timeout=20)
        except Exception as e:
            _logger.error(f"Failed to send media: {e}")

        if media.next_node_id:
            self.execute_node(bot, chat_id, media.next_node_id)

    def _execute_delay(self, bot, chat_id, node):
        delay = node.delay_id
        execute_at = fields.Datetime.now() + fields.Date.to_timedelta(delay.delay_seconds) # Odoo helper
        # Or standard timedelta:
        # execute_at = datetime.now() + timedelta(seconds=delay.delay_seconds)
        # Odoo 17/18 prefers fields.Datetime.now() + timedelta

        # Create Cron
        # We need a Unique Name to avoid clutter? Or just one-off cron.
        # One-off cron is best.
        self.env["ir.cron"].create({
            "name": f"Telegram Delay {node.id} - {chat_id}",
            "model_id": self.env.ref("telegram_bot_builder.model_telegram_runtime").id,
            "state": "code",
            "code": f"model.resume_flow({bot.id}, '{chat_id}', {delay.next_node_id.id})",
            "nextcall": execute_at,
            "numbercall": 1,
            "active": True,
            "interval_number": 1,
            "interval_type": "minutes", # Minimal unit, but nextcall handles preciseness
        })

    @api.model
    def resume_flow(self, bot_id, chat_id, node_id):
        bot = self.env["telegram.bot"].browse(bot_id)
        node = self.env["telegram.flow.node"].browse(node_id)
        if bot.exists() and node.exists():
            self.execute_node(bot, chat_id, node)

    # -------------------------
    # MAIN ROUTER
    # -------------------------
    def process_update(self, bot, update):
        if "message" in update:
            self.handle_message(bot, update)
        elif "callback_query" in update:
            self.handle_callback(bot, update)

    def handle_message(self, bot, update):
        msg = update.get("message", {})
        chat_id = str(msg.get("chat", {}).get("id"))
        text = msg.get("text", "")

        # Check for commands
        command = self.env["telegram.command"].search([
            ("bot_id", "=", bot.id),
            ("name", "=", text.split()[0]) # Simple match /start
        ], limit=1)

        if command:
            self._send_message(bot, chat_id, command.response)
            return

        # Check for /start to trigger flow
        if text == "/start":
            flow = self.env["telegram.flow"].search([
                ("bot_id", "=", bot.id)
            ], limit=1) # Pick first flow for now
            
            if flow and flow.start_node_id:
                self.execute_node(bot, chat_id, flow.start_node_id)
            else:
                self._send_message(bot, chat_id, "No flow configured.")

    def handle_callback(self, bot, update):
        callback = update["callback_query"]
        data = callback["data"]
        chat_id = str(callback["message"]["chat"]["id"])

        # Answer callback to stop loading animation
        requests.post(f"https://api.telegram.org/bot{bot.token}/answerCallbackQuery", json={
            "callback_query_id": callback["id"]
        })

        button = self.env["telegram.flow.button"].search([
            ("callback_data", "=", data)
        ], limit=1)

        if button and button.next_node_id:
            self.execute_node(bot, chat_id, button.next_node_id)
