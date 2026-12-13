/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class AlegacionComponente extends Component {
    static template = "owl.AlegacionComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            alegaciones: [],
            filtroEstado: "todos",
        });

        onWillStart(async () => {
            await this.cargarAlegaciones();
        });
    }

    async cargarAlegaciones() {
        const domain = this.state.filtroEstado === "todos"
            ? []
            : [["estado", "=", this.state.filtroEstado]];
        this.state.alegaciones = await this.orm.searchRead(
            "upopark.alegacion",
            domain,
            ["name", "usuario_id", "argumento", "longitud_argumento", "estado"]
        );
    }

    async cambiarFiltro(estado) {
        this.state.filtroEstado = estado;
        await this.cargarAlegaciones();
    }

    async cambiarEstadoAlegacion(alegacion, nuevoEstado) {
        await this.orm.write("upopark.alegacion", [alegacion.id], { estado: nuevoEstado });
        this.notification.add(`Alegación ${alegacion.name} marcada como ${nuevoEstado}.`, { type: "success" });
        await this.cargarAlegaciones();
    }
}

registry.category("actions").add("owl.action_AlegacionComponente_js", AlegacionComponente);