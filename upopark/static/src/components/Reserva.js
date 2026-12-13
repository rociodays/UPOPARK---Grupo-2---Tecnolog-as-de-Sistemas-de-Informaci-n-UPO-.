/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class ReservaComponente extends Component {
    setup() {
        this.state = useState({
            reservaList: [],
        });
        this.orm = useService("orm");
        this.model = "upopark.reserva";
        this.searchInput = useRef("search-input");

        onWillStart(async () => {
            await this.getAllReservas();
        });
    }

    async getAllReservas() {
        this.state.reservaList = await this.orm.searchRead(
            this.model,
            [],
            ["name", "vehiculo_id", "contacto_id", "plaza_id", "fecha_inicio", "fecha_fin", "duracion", "vigente", "estado_reserva_id"]
        );
    }

    async searchReservas() {
        const text = this.searchInput.el ? this.searchInput.el.value : "";
        this.state.reservaList = await this.orm.searchRead(
            this.model,
            [['name', 'ilike', text]],
            ["name", "vehiculo_id", "contacto_id", "plaza_id", "fecha_inicio", "fecha_fin", "duracion", "vigente", "estado_reserva_id"]
        );
    }

    async extenderReserva(e, reserva) {
        const horasExtra = e.target.value ? parseInt(e.target.value) : 0;
        e.target.value = "";
        if (!horasExtra) {
            return;
        }
        await this.orm.call(this.model, "extender_reserva", [reserva.id, horasExtra]);
        await this.searchReservas();
    }
}

ReservaComponente.template = 'owl.ReservaComponente';
registry.category('actions').add('owl.action_ReservaComponente_js', ReservaComponente);