/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class EstadoReservaComponente extends Component {
    setup() {
        this.state = useState({
            estado: { name: "borrador", descripcion: "" },
            estadoList: [],
            isEdit: false,
            activeId: false,
        });
        this.orm = useService("orm");
        this.model = "upopark.estado_reserva";
        this.searchInput = useRef("search-input");

        this.opcionesEstado = {
            borrador: "Borrador",
            confirmada: "Confirmada",
            activa: "Activa",
            finalizada: "Finalizada",
            cancelada: "Cancelada",
        };

        onWillStart(async () => {
            await this.getAllEstados();
        });
    }

    getNombreEstado(clave) {
        return this.opcionesEstado[clave] || clave;
    }

    async getAllEstados() {
        this.state.estadoList = await this.orm.searchRead(
            this.model,
            [],
            ["name", "descripcion", "nReservas", "bActivo"]
        );
    }

    addEstado() {
        this.resetForm();
        this.state.activeId = false;
        this.state.isEdit = false;
    }

    editEstado(estado) {
        this.state.activeId = estado.id;
        this.state.isEdit = true;
        this.state.estado = {
            name: estado.name,
            descripcion: estado.descripcion || "",
        };
    }

    async saveEstado() {
        const datos = {
            name: this.state.estado.name,
            descripcion: this.state.estado.descripcion || false,
        };

        if (!this.state.isEdit) {
            await this.orm.create(this.model, [datos]);
        } else {
            await this.orm.write(this.model, [this.state.activeId], datos);
        }

        const closeBtn = document.querySelector('#modalEstadoReserva [data-bs-dismiss="modal"]');
        if (closeBtn) closeBtn.click();

        this.resetForm();
        await this.getAllEstados();
    }

    resetForm() {
        this.state.estado = { name: "borrador", descripcion: "" };
    }

    async deleteEstado(estado) {
        await this.orm.unlink(this.model, [estado.id]);
        await this.getAllEstados();
    }

    async searchEstados() {
        const text = this.searchInput.el.value;
        this.state.estadoList = await this.orm.searchRead(
            this.model,
            ['|', ['name', 'ilike', text], ['descripcion', 'ilike', text]],
            ["name", "descripcion", "nReservas", "bActivo"]
        );
    }

    async updateDescripcion(e, estado) {
        await this.orm.call(this.model, "cambiar_descripcion", [estado.id, e.target.value || false]);
        await this.getAllEstados();
    }
}

EstadoReservaComponente.template = 'owl.EstadoReservaComponente';
registry.category('actions').add('owl.action_EstadoReservaComponente_js', EstadoReservaComponente);