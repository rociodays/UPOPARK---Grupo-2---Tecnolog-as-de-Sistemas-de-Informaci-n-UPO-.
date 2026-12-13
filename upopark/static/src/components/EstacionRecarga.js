/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class EstacionRecargaComponente extends Component {
    static template = "owl.EstacionRecargaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({
            estaciones: [],
            showModal: false,
            nuevoCodigo: "",
            nuevoEstado: "operativa",
        });

        onWillStart(async () => {
            await this.cargarEstaciones();
        });
    }

    async cargarEstaciones(filtro = "") {
        const domain = filtro ? [["name", "ilike", filtro]] : [];
        this.state.estaciones = await this.orm.searchRead(
            "upopark.estacion_recarga",
            domain,
            ["name", "estado", "num_conectores", "potencia_total_kw"]
        );
    }

    async buscar() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        await this.cargarEstaciones(texto);
    }

    async alternarEstado(estacion) {
        const nuevoEstado = estacion.estado === "operativa" ? "mantenimiento" : "operativa";
        await this.orm.write("upopark.estacion_recarga", [estacion.id], { estado: nuevoEstado });
        this.notification.add(`Estación ${estacion.name} pasada a ${nuevoEstado.toUpperCase()}`, { type: "info" });
        await this.buscar();
    }

    abrirModal() {
        this.state.nuevoCodigo = "";
        this.state.nuevoEstado = "operativa";
        this.state.showModal = true;
    }

    cerrarModal() {
        this.state.showModal = false;
    }

    async crearEstacion() {
        if (!this.state.nuevoCodigo || this.state.nuevoCodigo.trim().length < 3) {
            this.notification.add("El código debe tener al menos 3 caracteres.", { type: "danger" });
            return;
        }
        await this.orm.create("upopark.estacion_recarga", [{
            name: this.state.nuevoCodigo.trim().toUpperCase(),
            estado: this.state.nuevoEstado,
        }]);
        this.notification.add("Estación creada correctamente.", { type: "success" });
        this.cerrarModal();
        await this.buscar();
    }
}

registry.category("actions").add("owl.action_EstacionRecargaComponente_js", EstacionRecargaComponente);