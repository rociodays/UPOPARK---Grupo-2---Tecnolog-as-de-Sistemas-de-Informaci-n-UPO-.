/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class VisorCargosPendientes extends Component {
    static template = "upopark.VisorCargosPendientes";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            cargos: [],
            filtroTexto: "",
            filtroEstado: "pendiente",
            loading: true,
        });

        onWillStart(async () => {
            await this.cargarCargos();
        });
    }

    async cargarCargos() {
        this.state.loading = true;
        const domain = [];
        if (this.state.filtroEstado !== "todos") {
            domain.push(["estado_cargo_id.estado", "=", this.state.filtroEstado]);
        }
        this.state.cargos = await this.orm.searchRead(
            "upopark.cargo",
            domain,
            ["referencia", "emision", "importe", "contacto_id", "tipo_servicio_cargo_id", "estado_cargo_id"],
            { order: "emision desc" }
        );
        this.state.loading = false;
    }

    get cargosFiltrados() {
        const q = this.state.filtroTexto.trim().toLowerCase();
        if (!q) return this.state.cargos;
        return this.state.cargos.filter((c) => {
            const ref = (c.referencia || "").toLowerCase();
            const contacto = (c.contacto_id ? c.contacto_id[1] : "").toLowerCase();
            return ref.includes(q) || contacto.includes(q);
        });
    }

    async cambiarFiltroEstado(nuevoEstado) {
        this.state.filtroEstado = nuevoEstado;
        await this.cargarCargos();
    }

    async cobrarCargo(cargoId) {
        await this.orm.call("upopark.cargo", "action_marcar_pagado", [[cargoId]]);
        this.notification.add("Cargo marcado como pagado.", { type: "success" });
        await this.cargarCargos();
    }
}

registry.category("actions").add("upopark.visor_cargos_pendientes", VisorCargosPendientes);