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
        this.festivoNameField = "nombre";
        this.state = useState({
            eventos: [],
            festivos: [],
            calendarios: [],
            showModal: false,
            tipoAlta: "evento",
            nombre: "",
            fecha: new Date().toISOString().slice(0, 10),
            calendarioId: "",
        });

        onWillStart(async () => {
            const festivoFields = await this.orm.call("upopark.festivo", "fields_get", [], { attributes: ["string"] });
            if (festivoFields.name && !festivoFields.nombre) {
                this.festivoNameField = "name";
            }
            this.state.calendarios = await this.orm.searchRead("upopark.calendario", [], []);
            await this.cargarAgenda();
        });
    }

    async cargarAgenda(filtro = "") {
        const domainEvento = filtro ? [["nombre", "ilike", filtro]] : [];
        const domainFestivo = filtro ? [[this.festivoNameField, "ilike", filtro]] : [];
        this.state.eventos = await this.orm.searchRead(
            "upopark.evento_campus",
            domainEvento,
            ["nombre", "fecha_inicio", "fecha_fin", "calendario_id", "duracion_horas"]
        );
        this.state.festivos = await this.orm.searchRead("upopark.festivo", domainFestivo, []);
    }

    async buscar() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        await this.cargarAgenda(texto);
    }

    abrirModal(tipo) {
        this.state.tipoAlta = tipo;
        this.state.nombre = "";
        this.state.fecha = new Date().toISOString().slice(0, 10);
        this.state.calendarioId = this.state.calendarios.length ? this.state.calendarios[0].id : "";
        this.state.showModal = true;
    }

    async guardarRegistro() {
        if (!this.state.nombre || this.state.nombre.trim().length < 3) {
            this.notification.add("Introduce una denominación válida (mínimo 3 caracteres).", { type: "danger" });
            return;
        }
        if (this.state.tipoAlta === "evento") {
            if (!this.state.calendarioId) {
                this.notification.add("Debes seleccionar un calendario para el evento.", { type: "danger" });
                return;
            }
            await this.orm.create("upopark.evento_campus", [{
                nombre: this.state.nombre.trim(),
                fecha_inicio: `${this.state.fecha} 09:00:00`,
                fecha_fin: `${this.state.fecha} 18:00:00`,
                calendario_id: parseInt(this.state.calendarioId),
            }]);
            this.notification.add("Evento de campus registrado.", { type: "success" });
        } else {
            await this.orm.create("upopark.festivo", [{
                [this.festivoNameField]: this.state.nombre.trim(),
                fecha: this.state.fecha,
            }]);
            this.notification.add("Día festivo añadido al calendario.", { type: "success" });
        }
        this.state.showModal = false;
        await this.buscar();
    }
}

registry.category("actions").add("owl.action_EventoCampusComponente_js", EventoCampusComponente);