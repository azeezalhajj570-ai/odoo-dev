/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class TelegramFlowCanvas extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({
            nodes: [],
            loading: true,
        });
        
        // Context from the view
        this.flowId = this.props.record ? this.props.record.resId : null; 

        onWillStart(async () => {
             if (this.flowId) {
                await this.loadNodes();
             }
        });
    }

    async loadNodes() {
        this.state.loading = true;
        try {
            const nodes = await this.orm.searchRead(
                "telegram.flow.node",
                [["flow_id", "=", this.flowId]],
                ["name", "node_type", "message"]
            );
            this.state.nodes = nodes;
        } catch (e) {
            console.error("Error loading nodes", e);
        } finally {
            this.state.loading = false;
        }
    }
}

TelegramFlowCanvas.template = "telegram_bot_builder.FlowCanvas";

// Register as a widget (field) to use in Form View
export const telegramFlowCanvasField = {
    component: TelegramFlowCanvas,
};

// Register as a field widget so it can be used where fields are expected
registry.category("fields").add("telegram_flow_canvas", telegramFlowCanvasField);

// Also register as a view widget so it can be used with <widget name="..."/> in form views
// (the view system looks up widgets in the "view_widgets" registry)
registry.category("view_widgets").add("telegram_flow_canvas", telegramFlowCanvasField);
