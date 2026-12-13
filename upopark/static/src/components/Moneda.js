/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class MonedaComponente extends Component {
    static template = "owl.MonedaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");

        this.state = useState({
            monedas: [],
            nuevaMoneda: "",
            nuevoNombre: "",
            nuevoSimbolo: "",
            importeBase: 10.0,
            factorCambio: 1.08,
        });

        onWillStart(async () => {
            await this.cargarMonedas();
        });
    }

    async cargarMonedas() {
        this.state.monedas = await this.orm.searchRead(
            "upopark.moneda",
            [],
            ["name", "nombre", "simbolo", "tasa_cambio"]
        );
    }

    get importeConvertido() {
        const base = parseFloat(this.state.importeBase || 0);
        const factor = parseFloat(this.state.factorCambio || 0);
        return (base * factor).toFixed(2);
    }

    async crearMoneda() {
        const codigo = this.state.nuevaMoneda.trim().toUpperCase();
        const nombre = this.state.nuevoNombre.trim();
        const simbolo = this.state.nuevoSimbolo.trim();

        if (!/^[A-Z]{3}$/.test(codigo) || !nombre || !simbolo) {
            this.notification.add(
                "Introduce un código ISO de tres letras, un nombre y un símbolo.",
                { type: "danger" }
            );
            return;
        }

        await this.orm.create("upopark.moneda", [{
            name: codigo,
            nombre: nombre,
            simbolo: simbolo,
        }]);

        this.notification.add("Moneda añadida al catálogo.", { type: "success" });

        this.state.nuevaMoneda = "";
        this.state.nuevoNombre = "";
        this.state.nuevoSimbolo = "";

        await this.cargarMonedas();
    }
}

registry.category("actions").add("owl.action_MonedaComponente_js", MonedaComponente);