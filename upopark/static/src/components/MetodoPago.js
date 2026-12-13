/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class MetodoPagoComponente extends Component {
    static template = "owl.MetodoPagoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({
            metodos: [],
            entidades: [],
            usuarios: [],
            showModal: false,
            form: { name: "", usuario_id: "", entidad_bancaria_id: "" },
        });

        onWillStart(async () => {
            await this.cargarMetodos();
            this.state.entidades = await this.orm.searchRead("upopark.entidad_bancaria", [], []);
            this.state.usuarios = await this.orm.searchRead("upopark.usuario", [], ["name", "dni"]);
        });
    }

    async cargarMetodos(filtro = "") {
        const domain = filtro ? [["name", "ilike", filtro]] : [];
        this.state.metodos = await this.orm.searchRead("upopark.metodo_pago", domain, []);
    }

    async buscar() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        await this.cargarMetodos(texto);
    }

    abrirModal() {
        this.state.form = {
            name: "",
            usuario_id: this.state.usuarios.length ? this.state.usuarios[0].id : "",
            entidad_bancaria_id: this.state.entidades.length ? this.state.entidades[0].id : "",
        };
        this.state.showModal = true;
    }

    async crearMetodo() {
        const { name, usuario_id, entidad_bancaria_id } = this.state.form;
        if (!name || !usuario_id || !entidad_bancaria_id) {
            this.notification.add("Completa alias/IBAN, usuario y entidad bancaria.", { type: "danger" });
            return;
        }
        await this.orm.create("upopark.metodo_pago", [{
            name: name.trim(),
            usuario_id: parseInt(usuario_id),
            entidad_bancaria_id: parseInt(entidad_bancaria_id),
        }]);
        this.notification.add("Método de pago vinculado.", { type: "success" });
        this.state.showModal = false;
        await this.buscar();
    }
}

registry.category("actions").add("owl.action_MetodoPagoComponente_js", MetodoPagoComponente);