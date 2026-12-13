/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class TarifaComponente extends Component {
    static template = "owl.TarifaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            tarifas: [],
            simTarifaId: "",
            simKw: 20,
            simMinutos: 45,
        });

        onWillStart(async () => {
            await this.cargarTarifas();
        });
    }

    async cargarTarifas() {
        this.state.tarifas = await this.orm.searchRead(
            "upopark.tarifa",
            [],
            ["name", "precio_kw", "precio_minuto", "num_cargos_aplicados", "total_facturado"]
        );
        if (this.state.tarifas.length && !this.state.simTarifaId) {
            this.state.simTarifaId = this.state.tarifas[0].id;
        }
    }

    get costeSimulado() {
        const tarifa = this.state.tarifas.find((t) => t.id === parseInt(this.state.simTarifaId));
        if (!tarifa) return "0.00";
        const total = (parseFloat(this.state.simKw || 0) * tarifa.precio_kw) +
                      (parseFloat(this.state.simMinutos || 0) * tarifa.precio_minuto);
        return total.toFixed(2);
    }

    async actualizarPrecioKw(tarifa, nuevoValor) {
        const val = parseFloat(nuevoValor);
        if (isNaN(val) || val < 0) return;
        await this.orm.write("upopark.tarifa", [tarifa.id], { precio_kw: val });
        this.notification.add(`Precio/kW de "${tarifa.name}" actualizado.`, { type: "success" });
        await this.cargarTarifas();
    }
}

registry.category("actions").add("owl.action_TarifaComponente_js", TarifaComponente);