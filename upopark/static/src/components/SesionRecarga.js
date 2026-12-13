/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class SesionRecargaComponente extends Component {
    static template = "owl.SesionRecargaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");
        this.state = useState({
            sesiones: [],
            usuarios: [],
            conectores: [],
            showModal: false,
            form: { name: "", usuario_id: "", conector_id: "", kw_consumidos: 15.0 },
        });

        onWillStart(async () => {
            await this.cargarSesiones();
            this.state.usuarios = await this.orm.searchRead("upopark.usuario", [], ["name", "dni"]);
            this.state.conectores = await this.orm.searchRead("upopark.conector", [], ["name", "estacion_id"]);
        });
    }

    async cargarSesiones(filtro = "") {
        const domain = filtro ? [["name", "ilike", filtro]] : [];
        this.state.sesiones = await this.orm.searchRead(
            "upopark.sesion_recarga",
            domain,
            ["name", "fecha", "usuario_id", "conector_id", "kw_consumidos", "duracion_estimada_min", "importe_facturado"]
        );
    }

    get totalKwh() {
        return this.state.sesiones.reduce((acc, s) => acc + (s.kw_consumidos || 0), 0).toFixed(2);
    }

    async buscar() {
        const texto = this.searchInput.el ? this.searchInput.el.value.trim() : "";
        await this.cargarSesiones(texto);
    }

    abrirModal() {
        this.state.form = {
            name: `SES-${Date.now().toString().slice(-5)}`,
            usuario_id: this.state.usuarios.length ? this.state.usuarios[0].id : "",
            conector_id: this.state.conectores.length ? this.state.conectores[0].id : "",
            kw_consumidos: 18.5,
        };
        this.state.showModal = true;
    }

    async registrarSesion() {
        const { name, usuario_id, conector_id, kw_consumidos } = this.state.form;
        if (!name || !usuario_id || !conector_id || parseFloat(kw_consumidos) <= 0) {
            this.notification.add("Completa todos los campos con kW > 0.", { type: "danger" });
            return;
        }
        await this.orm.create("upopark.sesion_recarga", [{
            name: name.trim().toUpperCase(),
            usuario_id: parseInt(usuario_id),
            conector_id: parseInt(conector_id),
            kw_consumidos: parseFloat(kw_consumidos),
        }]);
        this.notification.add("Sesión de recarga registrada.", { type: "success" });
        this.state.showModal = false;
        await this.buscar();
    }
}

registry.category("actions").add("owl.action_SesionRecargaComponente_js", SesionRecargaComponente);