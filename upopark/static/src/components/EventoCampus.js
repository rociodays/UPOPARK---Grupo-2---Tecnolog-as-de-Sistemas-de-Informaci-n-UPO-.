/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class EventoCampusComponente extends Component {
    static template = "owl.EventoCampusComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({
            eventos: [],
            festivos: [],
            showModal: false,
            tipoAlta: "evento",
            nombre: "",
            fecha: new Date().toISOString().slice(0, 10),
        });

        onWillStart(async () => {
            await this.cargarAgenda();
        });
    }

    async cargarAgenda(filtro = "") {
        const domain = filtro ? [["name", "ilike", filtro]] : [];
        this.state.eventos = await this.orm.searchRead("upopark.evento_campus", domain, []);
        this.state.festivos = await this.orm.searchRead("upopark.festivo", domain, []);
    }

    async buscar() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        await this.cargarAgenda(texto);
    }

    abrirModal(tipo) {
        this.state.tipoAlta = tipo;
        this.state.nombre = "";
        this.state.fecha = new Date().toISOString().slice(0, 10);
        this.state.showModal = true;
    }

    async guardarRegistro() {
        if (!this.state.nombre || this.state.nombre.trim().length < 3) {
            this.notification.add("Introduce una denominación válida (mínimo 3 caracteres).", { type: "danger" });
            return;
        }
        if (this.state.tipoAlta === "evento") {
            await this.orm.create("upopark.evento_campus", [{
                name: this.state.nombre.trim(),
                fecha_inicio: `${this.state.fecha} 09:00:00`,
                fecha_fin: `${this.state.fecha} 20:00:00`,
            }]);
            this.notification.add("Evento de campus registrado.", { type: "success" });
        } else {
            await this.orm.create("upopark.festivo", [{
                name: this.state.nombre.trim(),
                fecha: this.state.fecha,
            }]);
            this.notification.add("Día festivo añadido al calendario.", { type: "success" });
        }
        this.state.showModal = false;
        await this.buscar();
    }
}

registry.category("actions").add("owl.action_EventoCampusComponente_js", EventoCampusComponente);