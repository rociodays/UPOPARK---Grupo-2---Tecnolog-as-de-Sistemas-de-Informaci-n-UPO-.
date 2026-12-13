/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class IndisponibilidadMantenimientoComponente extends Component {
    static template = "owl.IndisponibilidadMantenimientoComponente";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({ registros: [], filtro: "0", cargando: false });
        this.filtros = [[], [["dtFin", "=", false]]];
        onWillStart(() => this.cargarRegistros());
    }

    async cargarRegistros(texto = "") {
        this.state.cargando = true;
        try {
            const domain = [...(this.filtros[Number(this.state.filtro)] || [])];
            if (texto) domain.push(["strMotivo", "ilike", texto]);
            this.state.registros = await this.orm.searchRead(
                "upopark.indisponibilidad", domain, ["strReferencia", "recurso_id", "strMotivo", "dtInicio", "dtFin", "fDuracionHoras"], { limit: 100 }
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
            type: "ir.actions.act_window", res_model: "upopark.indisponibilidad",
            res_id: registro.id, views: [[false, "form"]], target: "current"
        });
    }

    async accionRelacionada(registro) {
        try {
            const accion = await this.orm.call("upopark.indisponibilidad", "action_ver_inspecciones", [[registro.id]]);
            if (accion) await this.action.doAction(accion);
        } catch (error) {
            this.notification.add("No se pudo ejecutar la acción.", { type: "danger" });
        }
    }

    async abrirListado() {
        await this.action.doAction("upopark.action_mantenimiento_indisponibilidad");
    }
}

registry.category("actions").add("owl.action_IndisponibilidadMantenimientoComponente_js", IndisponibilidadMantenimientoComponente);
