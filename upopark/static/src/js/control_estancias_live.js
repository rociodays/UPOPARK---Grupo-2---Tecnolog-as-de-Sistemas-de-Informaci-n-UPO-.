/** @odoo-module **/

import { Component, useState, onWillStart, onMounted, onWillUnmount } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class ControlEstanciasLive extends Component {
    static template = "upopark.ControlEstanciasLive";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            estancias: [],
            ahora: Date.now(),
            loading: true,
        });
        this.timer = null;

        onWillStart(async () => {
            await this.cargarEstancias();
        });

        onMounted(() => {
            this.timer = setInterval(() => {
                this.state.ahora = Date.now();
            }, 10000);
        });

        onWillUnmount(() => {
            if (this.timer) {
                clearInterval(this.timer);
            }
        });
    }

    async cargarEstancias() {
        this.state.loading = true;
        this.state.estancias = await this.orm.searchRead(
            "upopark.estancia",
            [["salida", "=", false]],
            ["referencia", "entrada", "cargo_id", "conector_id", "punto_acceso_entrada_id"],
            { order: "entrada asc" }
        );
        this.state.loading = false;
    }

    calcularMinutos(fechaStr) {
        if (!fechaStr) return 0;
        const entradaMs = new Date(fechaStr.replace(" ", "T") + "Z").getTime();
        const diffMin = Math.max(0, Math.round((this.state.ahora - entradaMs) / 60000));
        return diffMin;
    }

    async registrarSalida(estanciaId) {
        await this.orm.call("upopark.estancia", "action_registrar_salida_ahora", [[estanciaId]]);
        this.notification.add("Salida registrada correctamente.", { type: "success" });
        await this.cargarEstancias();
    }
}

registry.category("actions").add("upopark.control_estancias_live", ControlEstanciasLive);