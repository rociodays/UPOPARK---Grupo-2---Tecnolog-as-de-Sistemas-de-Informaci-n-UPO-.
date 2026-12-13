/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CatalogoVehiculoComponente extends Component {
    static template = "owl.CatalogoVehiculoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");

        this.state = useState({
            marcas: [],
            combustibles: [],
            etiquetas: [],
            nuevaMarca: "",
            nuevoCodigoMarca: "",
            nuevoCombustible: "",
            nuevoNombreCombustible: "",
            nuevaEtiqueta: "",
            nuevoColorEtiqueta: "",
        });

        onWillStart(async () => {
            await this.cargarCatalogos();
        });
    }

    async cargarCatalogos() {
        this.state.marcas = await this.orm.searchRead(
            "upopark.marca_vehiculo", [], ["name", "codigo"]
        );

        this.state.combustibles = await this.orm.searchRead(
            "upopark.tipo_combustible", [], ["name", "nombre"]
        );

        this.state.etiquetas = await this.orm.searchRead(
            "upopark.etiqueta_ambiental", [], ["name", "color_distintivo"]
        );
    }

    async anadirRegistro(tipo) {
        if (tipo === "marca" && this.state.nuevaMarca.trim()
            && this.state.nuevoCodigoMarca.trim()) {

            await this.orm.create("upopark.marca_vehiculo", [{
                name: this.state.nuevaMarca.trim(),
                codigo: this.state.nuevoCodigoMarca.trim().toUpperCase(),
            }]);

            this.state.nuevaMarca = "";
            this.state.nuevoCodigoMarca = "";

        } else if (tipo === "combustible" && this.state.nuevoCombustible.trim()
            && this.state.nuevoNombreCombustible.trim()) {

            await this.orm.create("upopark.tipo_combustible", [{
                name: this.state.nuevoCombustible.trim().toUpperCase(),
                nombre: this.state.nuevoNombreCombustible.trim(),
            }]);

            this.state.nuevoCombustible = "";
            this.state.nuevoNombreCombustible = "";

        } else if (tipo === "etiqueta" && this.state.nuevaEtiqueta.trim()
            && this.state.nuevoColorEtiqueta.trim()) {

            await this.orm.create("upopark.etiqueta_ambiental", [{
                name: this.state.nuevaEtiqueta.trim().toUpperCase(),
                color_distintivo: this.state.nuevoColorEtiqueta.trim(),
            }]);

            this.state.nuevaEtiqueta = "";
            this.state.nuevoColorEtiqueta = "";

        } else {
            this.notification.add(
                "Rellena todos los campos obligatorios.",
                { type: "warning" }
            );
            return;
        }

        this.notification.add(
            "Catálogo actualizado correctamente.",
            { type: "success" }
        );

        await this.cargarCatalogos();
    }
}

registry.category("actions").add("owl.action_CatalogoVehiculoComponente_js", CatalogoVehiculoComponente);