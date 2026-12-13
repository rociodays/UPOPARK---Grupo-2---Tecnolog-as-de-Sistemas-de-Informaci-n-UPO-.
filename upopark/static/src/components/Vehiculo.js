/** @odoo-module **/

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class VehiculoComponente extends Component {
    setup() {
        this.state = useState({
            vehiculoList: [],
            colorList: [],
        });
        this.orm = useService("orm");
        this.model = "upopark.vehiculo";
        this.searchInput = useRef("search-input");

        this.opcionesColor = {
            blanco: "Blanco",
            negro: "Negro",
            gris: "Gris",
            azul: "Azul",
            rojo: "Rojo",
            verde: "Verde",
            amarillo: "Amarillo",
            otro: "Otro",
        };

        onWillStart(async () => {
            await this.getAllColores();
            await this.getAllVehiculos();
        });
    }

    getNombreColor(clave) {
        return this.opcionesColor[clave] || clave;
    }

    async getAllColores() {
        this.state.colorList = await this.orm.searchRead(
            "upopark.color_vehiculo",
            [],
            ["name"]
        );
    }

    async getAllVehiculos() {
        this.state.vehiculoList = await this.orm.searchRead(
            this.model,
            [],
            ["name", "pais_matricula", "contacto_id", "tipo_vehiculo_id", "color_vehiculo_id", "nReservas", "nInfracciones"]
        );
    }

    async searchVehiculos() {
        const text = this.searchInput.el ? this.searchInput.el.value : "";
        this.state.vehiculoList = await this.orm.searchRead(
            this.model,
            [['name', 'ilike', text]],
            ["name", "pais_matricula", "contacto_id", "tipo_vehiculo_id", "color_vehiculo_id", "nReservas", "nInfracciones"]
        );
    }

    async updateColor(e, vehiculo) {
        const nuevoColorId = e.target.value ? parseInt(e.target.value) : false;
        await this.orm.call(this.model, "cambiar_color_vehiculo", [vehiculo.id, nuevoColorId]);
        await this.searchVehiculos();
    }
}

VehiculoComponente.template = 'owl.VehiculoComponente';
registry.category('actions').add('owl.action_VehiculoComponente_js', VehiculoComponente);