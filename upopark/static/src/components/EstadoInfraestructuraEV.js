/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class EstadoInfraestructuraEVComponente extends Component {
    static template = "owl.EstadoInfraestructuraEVComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.fieldMap = { estacion: "name", conector: "name" };
        this.state = useState({
            estadosEstacion: [],
            estadosConector: [],
            nuevoEstadoEstacion: "",
            nuevoEstadoConector: "",
        });

        onWillStart(async () => {
            const fe = await this.orm.call("upopark.estado_estacion_recarga", "fields_get", [], { attributes: ["string"] });
            if (fe.nombre && !fe.name) this.fieldMap.estacion = "nombre";
            const fc = await this.orm.call("upopark.estado_conector", "fields_get", [], { attributes: ["string"] });
            if (fc.nombre && !fc.name) this.fieldMap.conector = "nombre";
            await this.cargarEstados();
        });
    }

    async cargarEstados() {
        this.state.estadosEstacion = await this.orm.searchRead("upopark.estado_estacion_recarga", [], []);
        this.state.estadosConector = await this.orm.searchRead("upopark.estado_conector", [], []);
    }

    async crearEstadoEstacion() {
        if (!this.state.nuevoEstadoEstacion.trim()) return;
        await this.orm.create("upopark.estado_estacion_recarga", [{
            [this.fieldMap.estacion]: this.state.nuevoEstadoEstacion.trim(),
        }]);
        this.notification.add("Estado de estación añadido.", { type: "success" });
        this.state.nuevoEstadoEstacion = "";
        await this.cargarEstados();
    }

    async crearEstadoConector() {
        if (!this.state.nuevoEstadoConector.trim()) return;
        await this.orm.create("upopark.estado_conector", [{
            [this.fieldMap.conector]: this.state.nuevoEstadoConector.trim(),
        }]);
        this.notification.add("Estado de conector añadido.", { type: "success" });
        this.state.nuevoEstadoConector = "";
        await this.cargarEstados();
    }
}

registry.category("actions").add("owl.action_EstadoInfraestructuraEVComponente_js", EstadoInfraestructuraEVComponente);