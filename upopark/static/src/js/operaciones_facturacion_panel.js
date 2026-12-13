/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { KpiCard } from "./kpi_card";

export class OperacionesFacturacionPanel extends Component {
    static template = "upopark.OperacionesFacturacionPanel";
    static components = { KpiCard };

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");
        this.state = useState({
            loading: true,
            estanciasActivas: 0,
            totalCargos: 0,
            cargosPendientes: 0,
            totalInfracciones: 0,
            permisosPendientes: 0,
            resolucionesCount: 0,
        });

        onWillStart(async () => {
            await this.cargarIndicadores();
        });
    }

    async cargarIndicadores() {
        this.state.loading = true;
        const [
            estanciasActivas,
            totalCargos,
            cargosPendientes,
            totalInfracciones,
            permisosPendientes,
            resolucionesCount,
        ] = await Promise.all([
            this.orm.searchCount("upopark.estancia", [["salida", "=", false]]),
            this.orm.searchCount("upopark.cargo", []),
            this.orm.searchCount("upopark.cargo", [["estado_cargo_id.estado", "=", "pendiente"]]),
            this.orm.searchCount("upopark.infraccion", []),
            this.orm.searchCount("upopark.estado_permiso", [["estado", "=", "pendiente"]]),
            this.orm.searchCount("upopark.resolucion_alegacion", []),
        ]);

        Object.assign(this.state, {
            estanciasActivas,
            totalCargos,
            cargosPendientes,
            totalInfracciones,
            permisosPendientes,
            resolucionesCount,
            loading: false,
        });
    }

    abrirModelo(resModel, title, domain = []) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: title,
            res_model: resModel,
            view_mode: "list,form",
            views: [[false, "list"], [false, "form"]],
            domain,
            target: "current",
        });
    }

    abrirClienteOwl(tag, title) {
        this.action.doAction({
            type: "ir.actions.client",
            name: title,
            tag,
        });
    }
}

registry.category("actions").add("upopark.operaciones_facturacion_panel", OperacionesFacturacionPanel);