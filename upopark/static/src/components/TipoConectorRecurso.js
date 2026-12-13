/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class TipoConectorRecursoComponente extends Component {
    static template = "owl.TipoConectorRecursoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.fieldMap = { conector: "name", recurso: "name" };
        this.state = useState({
            tiposConector: [],
            tiposRecurso: [],
            nuevoConector: "",
            nuevoRecurso: "",
        });

        onWillStart(async () => {
            const fc = await this.orm.call("upopark.tipo_conector", "fields_get", [], { attributes: ["string"] });
            if (fc.nombre && !fc.name) this.fieldMap.conector = "nombre";
            const fr = await this.orm.call("upopark.tipo_recurso", "fields_get", [], { attributes: ["string"] });
            if (fr.nombre && !fr.name) this.fieldMap.recurso = "nombre";
            await this.cargarDatos();
        });
    }

    async cargarDatos() {
        this.state.tiposConector = await this.orm.searchRead("upopark.tipo_conector", [], []);
        this.state.tiposRecurso = await this.orm.searchRead("upopark.tipo_recurso", [], []);
    }

    async crearConector() {
        if (!this.state.nuevoConector.trim()) return;
        await this.orm.create("upopark.tipo_conector", [{
            [this.fieldMap.conector]: this.state.nuevoConector.trim(),
        }]);
        this.notification.add("Tipo de conector añadido.", { type: "success" });
        this.state.nuevoConector = "";
        await this.cargarDatos();
    }

    async crearRecurso() {
        if (!this.state.nuevoRecurso.trim()) return;
        await this.orm.create("upopark.tipo_recurso", [{
            [this.fieldMap.recurso]: this.state.nuevoRecurso.trim(),
        }]);
        this.notification.add("Tipo de recurso añadido.", { type: "success" });
        this.state.nuevoRecurso = "";
        await this.cargarDatos();
    }
}

registry.category("actions").add("owl.action_TipoConectorRecursoComponente_js", TipoConectorRecursoComponente);