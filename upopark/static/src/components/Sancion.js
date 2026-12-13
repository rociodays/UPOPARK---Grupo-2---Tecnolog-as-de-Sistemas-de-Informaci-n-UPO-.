/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SancionComponente extends Component {
    static template = "owl.SancionComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({
            sanciones: [],
            filtroEstado: "todos",
        });

        onWillStart(async () => {
            await this.cargarSanciones();
        });
    }

    async cargarSanciones() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        const domain = [];
        if (texto) {
            domain.push(["contacto_id", "ilike", texto]);
        }
        if (this.state.filtroEstado !== "todos") {
            domain.push(["estado", "=", this.state.filtroEstado]);
        }
        this.state.sanciones = await this.orm.searchRead(
            "upopark.sancion",
            domain,
            ["tipo_sancion_id", "contacto_id", "fecha_inicio", "fecha_fin", "duracion_dias", "motivos", "estado"]
        );
    }

    get totalDias() {
        return this.state.sanciones.reduce((acc, s) => acc + (s.duracion_dias || 0), 0);
    }

    async cambiarFiltro(estado) {
        this.state.filtroEstado = estado;
        await this.cargarSanciones();
    }

    async ejecutarAccion(sancion, metodo, etiqueta) {
        await this.orm.call("upopark.sancion", metodo, [[sancion.id]]);
        this.notification.add(`Sanción #${sancion.id} marcada como ${etiqueta}.`, { type: "success" });
        await this.cargarSanciones();
    }
}

registry.category("actions").add("owl.action_SancionComponente_js", SancionComponente);