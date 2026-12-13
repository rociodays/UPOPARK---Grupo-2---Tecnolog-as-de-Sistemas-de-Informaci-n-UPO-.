/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CatalogoVehiculoComponente extends Component {
    static template = "owl.CatalogoVehiculoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.fieldMap = {
            marca: "name",
            combustible: "name",
            etiqueta: "name",
        };
        this.state = useState({
            marcas: [],
            combustibles: [],
            etiquetas: [],
            nuevaMarca: "",
            nuevoCombustible: "",
            nuevaEtiqueta: "",
        });

        onWillStart(async () => {
            await this.detectarCampos();
            await this.cargarCatalogos();
        });
    }

    async detectarCampos() {
        const models = [
            ["marca", "upopark.marca_vehiculo"],
            ["combustible", "upopark.tipo_combustible"],
            ["etiqueta", "upopark.etiqueta_ambiental"],
        ];
        for (const [key, model] of models) {
            const f = await this.orm.call(model, "fields_get", [], { attributes: ["string"] });
            if (f.nombre && !f.name) this.fieldMap[key] = "nombre";
        }
    }

    async cargarCatalogos() {
        this.state.marcas = await this.orm.searchRead("upopark.marca_vehiculo", [], []);
        this.state.combustibles = await this.orm.searchRead("upopark.tipo_combustible", [], []);
        this.state.etiquetas = await this.orm.searchRead("upopark.etiqueta_ambiental", [], []);
    }

    async anadirRegistro(tipo) {
        if (tipo === "marca" && this.state.nuevaMarca.trim()) {
            await this.orm.create("upopark.marca_vehiculo", [{ [this.fieldMap.marca]: this.state.nuevaMarca.trim() }]);
            this.state.nuevaMarca = "";
        } else if (tipo === "combustible" && this.state.nuevoCombustible.trim()) {
            await this.orm.create("upopark.tipo_combustible", [{ [this.fieldMap.combustible]: this.state.nuevoCombustible.trim() }]);
            this.state.nuevoCombustible = "";
        } else if (tipo === "etiqueta" && this.state.nuevaEtiqueta.trim()) {
            await this.orm.create("upopark.etiqueta_ambiental", [{ [this.fieldMap.etiqueta]: this.state.nuevaEtiqueta.trim() }]);
            this.state.nuevaEtiqueta = "";
        } else {
            this.notification.add("Escribe un nombre antes de añadir.", { type: "warning" });
            return;
        }
        this.notification.add("Catálogo actualizado correctamente.", { type: "success" });
        await this.cargarCatalogos();
    }
}

registry.category("actions").add("owl.action_CatalogoVehiculoComponente_js", CatalogoVehiculoComponente);