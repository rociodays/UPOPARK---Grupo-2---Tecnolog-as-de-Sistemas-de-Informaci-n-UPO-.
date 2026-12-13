/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class ConectorComponente extends Component {
    static template = "owl.ConectorComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({
            conectores: [],
        });

        onWillStart(async () => {
            await this.cargarConectores();
        });
    }

    async cargarConectores(filtro = "") {
        const domain = filtro ? [["name", "ilike", filtro]] : [];
        this.state.conectores = await this.orm.searchRead(
            "upopark.conector",
            domain,
            ["name", "potencia_kw", "estacion_id", "tipo_conector_id", "num_sesiones", "energia_total_kw"]
        );
    }

    async buscar() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        await this.cargarConectores(texto);
    }

    async ajustarPotencia(conector, nuevaPotencia) {
        const valor = parseFloat(nuevaPotencia);
        if (isNaN(valor) || valor <= 0 || valor > 500) {
            this.notification.add("La potencia debe estar entre 0.1 y 500 kW.", { type: "danger" });
            return;
        }
        await this.orm.write("upopark.conector", [conector.id], { potencia_kw: valor });
        this.notification.add(`Potencia de ${conector.name} actualizada a ${valor} kW`, { type: "success" });
        await this.buscar();
    }
}

registry.category("actions").add("owl.action_ConectorComponente_js", ConectorComponente);