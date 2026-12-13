/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class OrdenTrabajoMantenimientoComponente extends Component {
    static template = "owl.OrdenTrabajoMantenimientoComponente";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({ registros: [], filtro: "0", cargando: false });
        this.filtros = [[], [["iNumeroTareas", "=", 0]], [["dtInicioPrevisto", "=", false]]];
        onWillStart(() => this.cargarRegistros());
    }

    async cargarRegistros(texto = "") {
        this.state.cargando = true;
        try {
            const domain = [...(this.filtros[Number(this.state.filtro)] || [])];
            if (texto) domain.push(["strAsunto", "ilike", texto]);
            this.state.registros = await this.orm.searchRead(
                "upopark.orden_trabajo", domain, ["strReferencia", "strAsunto", "responsable_id", "dtInicioPrevisto", "iNumeroTareas", "iTareasCompletadas"], { limit: 100 }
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
            type: "ir.actions.act_window", res_model: "upopark.orden_trabajo",
            res_id: registro.id, views: [[false, "form"]], target: "current"
        });
    }

    async accionRelacionada(registro) {
        try {
            const accion = await this.orm.call("upopark.orden_trabajo", "action_ver_tareas", [[registro.id]]);
            if (accion) await this.action.doAction(accion);
        } catch (error) {
            this.notification.add("No se pudo ejecutar la acción.", { type: "danger" });
        }
    }

    async abrirListado() {
        await this.action.doAction("upopark.action_mantenimiento_orden_trabajo");
    }
}

registry.category("actions").add("owl.action_OrdenTrabajoMantenimientoComponente_js", OrdenTrabajoMantenimientoComponente);
