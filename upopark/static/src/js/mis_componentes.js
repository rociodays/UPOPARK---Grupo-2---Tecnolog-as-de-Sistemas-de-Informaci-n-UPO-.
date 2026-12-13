/** @odoo-module **/

import { Component, onWillStart, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

class TicketsKPICard extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({ total: 0 });
        onWillStart(async () => {
            const count = await this.orm.searchCount("upopark.ticket_soporte", []);
            this.state.total = count;
        });
    }
}
TicketsKPICard.template = "upopark.TicketsKPICard";
registry.category("actions").add("upopark.tickets_kpi", TicketsKPICard);

class SensoresKPICard extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({ inactivos: 0 });
        onWillStart(async () => {
            const count = await this.orm.searchCount("upopark.sensor_ocupacion", [["dias_inactivo", ">", 0]]);
            this.state.inactivos = count;
        });
    }
}
SensoresKPICard.template = "upopark.SensoresKPICard";
registry.category("actions").add("upopark.sensores_kpi", SensoresKPICard);

class PrioridadesPanel extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({ prioridades: [] });
        onWillStart(async () => {
            this.state.prioridades = await this.orm.searchRead("upopark.prioridad", [], ["nombre", "num_tickets"]);
        });
    }
}
PrioridadesPanel.template = "upopark.PrioridadesPanel";
registry.category("actions").add("upopark.prioridades_panel", PrioridadesPanel);

class MensajesPanel extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({ mensajes: [] });
        onWillStart(async () => {
            this.state.mensajes = await this.orm.searchRead("upopark.mensaje_ticket", [], ["texto", "fecha_hora"], { limit: 5, order: "fecha_hora desc" });
        });
    }
}
MensajesPanel.template = "upopark.MensajesPanel";
registry.category("actions").add("upopark.mensajes_panel", MensajesPanel);

class CalendariosPanel extends Component {
    setup() {
        this.orm = useService("orm");
        this.state = useState({ calendarios: [] });
        onWillStart(async () => {
            this.state.calendarios = await this.orm.searchRead("upopark.calendario", [], ["nombre", "codigo", "num_franjas"]);
        });
    }
}
CalendariosPanel.template = "upopark.CalendariosPanel";
registry.category("actions").add("upopark.calendarios_panel", CalendariosPanel);