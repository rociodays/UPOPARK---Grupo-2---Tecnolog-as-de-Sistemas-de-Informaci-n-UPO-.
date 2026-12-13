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
            domain.push(["name", "ilike", texto]);
        }
        if (this.state.filtroEstado !== "todos") {
            domain.push(["estado", "=", this.state.filtroEstado]);
        }
        this.state.sanciones = await this.orm.searchRead("upopark.sancion", domain, []);
    }

    get totalImporte() {
        return this.state.sanciones
            .reduce((acc, s) => acc + (s.importe ?? s.cuantia ?? 0), 0)
            .toFixed(2);
    }

    async cambiarFiltro(estado) {
        this.state.filtroEstado = estado;
        await this.cargarSanciones();
    }

    async actualizarEstado(sancion, nuevoEstado) {
        await this.orm.write("upopark.sancion", [sancion.id], { estado: nuevoEstado });
        this.notification.add(`Sanción ${sancion.name} actualizada a ${nuevoEstado.toUpperCase()}.`, { type: "success" });
        await this.cargarSanciones();
    }
}

registry.category("actions").add("owl.action_SancionComponente_js", SancionComponente);