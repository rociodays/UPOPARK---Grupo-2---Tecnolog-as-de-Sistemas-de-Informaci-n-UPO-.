/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class IncidenciaMantenimientoComponente extends Component {
    static template = "owl.IncidenciaMantenimientoComponente";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({ registros: [], filtro: "0", cargando: false });
        this.filtros = [[], [["iNumeroOrdenes", "=", 0]]];
        onWillStart(() => this.cargarRegistros());
    }

    async cargarRegistros(texto = "") {
        this.state.cargando = true;
        try {
            const domain = [...(this.filtros[Number(this.state.filtro)] || [])];
            if (texto) domain.push(["strAsunto", "ilike", texto]);
            this.state.registros = await this.orm.searchRead(
                "upopark.incidencia", domain, ["strReferencia", "strAsunto", "tipo_incidencia_id", "estado_incidencia_id", "iNumeroOrdenes", "iNumeroIndisponibilidades"], { limit: 100 }
            );
        } catch (error) {
            this.notification.add("No se pudieron cargar los registros.", { type: "danger" });
        } finally {
            this.state.cargando = false;
        }
    }

    async buscar() {
        if (this.state.cargando) return;
        await this.cargarRegistros(this.searchInput.el ? this.searchInput.el.value.trim() : "");
    }

    async abrirRegistro(registro) {
        await this.action.doAction({
            type: "ir.actions.act_window", res_model: "upopark.incidencia",
            res_id: registro.id, views: [[false, "form"]], target: "current"
        });
    }

    async accionRelacionada(registro) {
        try {
            const accion = await this.orm.call("upopark.incidencia", "action_ver_ordenes", [[registro.id]]);
            if (accion) await this.action.doAction(accion);
        } catch (error) {
            this.notification.add("No se pudo ejecutar la acción.", { type: "danger" });
        }
    }

    async abrirListado() {
        await this.action.doAction("upopark.action_mantenimiento_incidencia");
    }
}

registry.category("actions").add("owl.action_IncidenciaMantenimientoComponente_js", IncidenciaMantenimientoComponente);
