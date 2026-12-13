/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class TipoConectorRecursoComponente extends Component {
    static template = "owl.TipoConectorRecursoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");

        this.state = useState({
            tiposConector: [],
            tiposRecurso: [],
            nuevoConector: "",
            nuevoNombreConector: "",
            nuevaCorriente: "",
            nuevoRecurso: "",
            nuevoNombreRecurso: "",
        });

        onWillStart(async () => {
            await this.cargarDatos();
        });
    }

    async cargarDatos() {
        this.state.tiposConector = await this.orm.searchRead(
            "upopark.tipo_conector", [],
            ["name", "nombre", "corriente"]
        );

        this.state.tiposRecurso = await this.orm.searchRead(
            "upopark.tipo_recurso", [],
            ["name", "nombre", "total_recursos"]
        );
    }

    async crearConector() {
        if (!this.state.nuevoConector.trim()
            || !this.state.nuevoNombreConector.trim()
            || !["ca", "cc"].includes(this.state.nuevaCorriente)) {

            this.notification.add(
                "Rellena todos los campos del conector.",
                { type: "warning" }
            );
            return;
        }

        await this.orm.create("upopark.tipo_conector", [{
            name: this.state.nuevoConector.trim().toUpperCase(),
            nombre: this.state.nuevoNombreConector.trim(),
            corriente: this.state.nuevaCorriente,
        }]);

        this.notification.add(
            "Tipo de conector añadido.",
            { type: "success" }
        );

        this.state.nuevoConector = "";
        this.state.nuevoNombreConector = "";
        this.state.nuevaCorriente = "";

        await this.cargarDatos();
    }

    async crearRecurso() {
        if (!this.state.nuevoRecurso.trim()
            || !this.state.nuevoNombreRecurso.trim()) {

            this.notification.add(
                "Rellena todos los campos del recurso.",
                { type: "warning" }
            );
            return;
        }

        await this.orm.create("upopark.tipo_recurso", [{
            name: this.state.nuevoRecurso.trim().toUpperCase(),
            nombre: this.state.nuevoNombreRecurso.trim(),
        }]);

        this.notification.add(
            "Tipo de recurso añadido.",
            { type: "success" }
        );

        this.state.nuevoRecurso = "";
        this.state.nuevoNombreRecurso = "";

        await this.cargarDatos();
    }
}

registry.category("actions").add("owl.action_TipoConectorRecursoComponente_js", TipoConectorRecursoComponente);