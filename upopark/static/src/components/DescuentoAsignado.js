/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class DescuentoAsignadoComponente extends Component {
    static template = "owl.DescuentoAsignadoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            asignados: [],
            tipos: [],
            usuarios: [],
            showModal: false,
            form: { name: "", usuario_id: "", tipo_descuento_id: "" },
        });

        onWillStart(async () => {
            await this.cargarDatos();
        });
    }

    async cargarDatos() {
        this.state.asignados = await this.orm.searchRead("upopark.descuento_asignado", [], []);
        this.state.tipos = await this.orm.searchRead("upopark.tipo_descuento", [], []);
        this.state.usuarios = await this.orm.searchRead("upopark.usuario", [], ["name", "dni"]);
    }

    abrirModal() {
        this.state.form = {
            name: `DESC-${Date.now().toString().slice(-5)}`,
            usuario_id: this.state.usuarios.length ? this.state.usuarios[0].id : "",
            tipo_descuento_id: this.state.tipos.length ? this.state.tipos[0].id : "",
        };
        this.state.showModal = true;
    }

    async asignarDescuento() {
        const { name, usuario_id, tipo_descuento_id } = this.state.form;
        if (!name || !usuario_id || !tipo_descuento_id) {
            this.notification.add("Selecciona usuario, tipo de descuento y referencia.", { type: "danger" });
            return;
        }
        await this.orm.create("upopark.descuento_asignado", [{
            name: name.trim().toUpperCase(),
            usuario_id: parseInt(usuario_id),
            tipo_descuento_id: parseInt(tipo_descuento_id),
        }]);
        this.notification.add("Descuento asignado correctamente.", { type: "success" });
        this.state.showModal = false;
        await this.cargarDatos();
    }
}

registry.category("actions").add("owl.action_DescuentoAsignadoComponente_js", DescuentoAsignadoComponente);