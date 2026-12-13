/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class EstadoOperativoParkingComponente extends Component {
    static template = "owl.EstadoOperativoParkingComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.fieldMap = { punto: "name", estancia: "name" };
        this.state = useState({
            estadosPunto: [],
            estadosEstancia: [],
            nuevoEstadoPunto: "",
            nuevoEstadoEstancia: "",
        });

        onWillStart(async () => {
            const fp = await this.orm.call("upopark.estado_punto_acceso", "fields_get", [], { attributes: ["string"] });
            if (fp.nombre && !fp.name) this.fieldMap.punto = "nombre";
            const fe = await this.orm.call("upopark.estado_estancia", "fields_get", [], { attributes: ["string"] });
            if (fe.nombre && !fe.name) this.fieldMap.estancia = "nombre";
            await this.cargarEstados();
        });
    }

    async cargarEstados() {
        this.state.estadosPunto = await this.orm.searchRead("upopark.estado_punto_acceso", [], []);
        this.state.estadosEstancia = await this.orm.searchRead("upopark.estado_estancia", [], []);
    }

    async crearEstadoPunto() {
        if (!this.state.nuevoEstadoPunto.trim()) return;
        await this.orm.create("upopark.estado_punto_acceso", [{
            [this.fieldMap.punto]: this.state.nuevoEstadoPunto.trim(),
        }]);
        this.notification.add("Estado de punto de acceso añadido.", { type: "success" });
        this.state.nuevoEstadoPunto = "";
        await this.cargarEstados();
    }

    async crearEstadoEstancia() {
        if (!this.state.nuevoEstadoEstancia.trim()) return;
        await this.orm.create("upopark.estado_estancia", [{
            [this.fieldMap.estancia]: this.state.nuevoEstadoEstancia.trim(),
        }]);
        this.notification.add("Estado de estancia añadido.", { type: "success" });
        this.state.nuevoEstadoEstancia = "";
        await this.cargarEstados();
    }
}

registry.category("actions").add("owl.action_EstadoOperativoParkingComponente_js", EstadoOperativoParkingComponente);