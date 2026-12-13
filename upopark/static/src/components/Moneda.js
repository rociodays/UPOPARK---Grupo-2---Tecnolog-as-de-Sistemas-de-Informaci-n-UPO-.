/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class MonedaComponente extends Component {
    static template = "owl.MonedaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.nameField = "name";
        this.state = useState({
            monedas: [],
            nuevaMoneda: "",
            importeBase: 10.0,
            factorCambio: 1.08,
        });

        onWillStart(async () => {
            const fields = await this.orm.call("upopark.moneda", "fields_get", [], { attributes: ["string"] });
            if (fields.nombre && !fields.name) {
                this.nameField = "nombre";
            }
            await this.cargarMonedas();
        });
    }

    async cargarMonedas() {
        this.state.monedas = await this.orm.searchRead("upopark.moneda", [], []);
    }

    get importeConvertido() {
        const base = parseFloat(this.state.importeBase || 0);
        const factor = parseFloat(this.state.factorCambio || 1);
        return (base * factor).toFixed(2);
    }

    async crearMoneda() {
        if (!this.state.nuevaMoneda || this.state.nuevaMoneda.trim().length < 2) {
            this.notification.add("Introduce el código o nombre de la moneda (ej. EUR, USD).", { type: "danger" });
            return;
        }
        await this.orm.create("upopark.moneda", [{
            [this.nameField]: this.state.nuevaMoneda.trim().toUpperCase(),
        }]);
        this.notification.add("Moneda añadida al catálogo.", { type: "success" });
        this.state.nuevaMoneda = "";
        await this.cargarMonedas();
    }
}

registry.category("actions").add("owl.action_MonedaComponente_js", MonedaComponente);