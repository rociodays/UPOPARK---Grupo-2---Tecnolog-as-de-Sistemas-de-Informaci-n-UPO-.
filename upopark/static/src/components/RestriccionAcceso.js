/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class RestriccionAccesoComponente extends Component {
    setup() {
        this.state = useState({
            restriccionList: [],
        });
        this.orm = useService("orm");
        this.model = "upopark.restriccion_acceso";
        this.searchInput = useRef("search-input");

        onWillStart(async () => {
            await this.getAllRestricciones();
        });
    }

    async getAllRestricciones() {
        this.state.restriccionList = await this.orm.searchRead(
            this.model,
            [],
            ["name", "vehiculo_id", "motivo_restriccion_id", "fecha_inicio", "fecha_fin", "duracion", "activo"]
        );
    }

    async searchRestricciones() {
        const text = this.searchInput.el ? this.searchInput.el.value : "";
        this.state.restriccionList = await this.orm.searchRead(
            this.model,
            [['name', 'ilike', text]],
            ["name", "vehiculo_id", "motivo_restriccion_id", "fecha_inicio", "fecha_fin", "duracion", "activo"]
        );
    }

    async deleteRestriccion(restriccion) {
        await this.orm.call(this.model, "eliminar_restriccion", [restriccion.id]);
        await this.searchRestricciones();
    }
}

RestriccionAccesoComponente.template = 'owl.RestriccionAccesoComponente';
registry.category('actions').add('owl.action_RestriccionAccesoComponente_js', RestriccionAccesoComponente);