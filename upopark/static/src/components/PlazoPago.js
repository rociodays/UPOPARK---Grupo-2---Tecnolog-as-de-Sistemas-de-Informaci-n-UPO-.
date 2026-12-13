/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class PlazoPagoComponente extends Component {
    static template = "owl.PlazoPagoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            plazos: [],
            simPlazoId: "",
            simImporte: 60.0,
            simDescuentoPct: 10,
        });

        onWillStart(async () => {
            await this.cargarPlazos();
        });
    }

    async cargarPlazos() {
        this.state.plazos = await this.orm.searchRead("upopark.plazo_pago", [], []);
        if (this.state.plazos.length && !this.state.simPlazoId) {
            this.state.simPlazoId = this.state.plazos[0].id;
        }
    }

    get fechaVencimientoEstimada() {
        const plazo = this.state.plazos.find((p) => p.id === parseInt(this.state.simPlazoId));
        const dias = plazo ? (plazo.dias ?? 15) : 15;
        const fecha = new Date();
        fecha.setDate(fecha.getDate() + parseInt(dias));
        return fecha.toLocaleDateString("es-ES");
    }

    get importeNetoSimulado() {
        const base = parseFloat(this.state.simImporte || 0);
        const dto = parseFloat(this.state.simDescuentoPct || 0);
        return Math.max(0, base * (1 - dto / 100)).toFixed(2);
    }

    async actualizarDias(plazo, nuevosDias) {
        const val = parseInt(nuevosDias);
        if (isNaN(val) || val < 0) return;
        await this.orm.write("upopark.plazo_pago", [plazo.id], { dias: val });
        this.notification.add(`Plazo "${plazo.name}" actualizado a ${val} días.`, { type: "success" });
        await this.cargarPlazos();
    }
}

registry.category("actions").add("owl.action_PlazoPagoComponente_js", PlazoPagoComponente);