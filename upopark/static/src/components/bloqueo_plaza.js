/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class BloqueoPlazaComponente extends Component {
    static template = "owl.BloqueoPlazaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");

        this.state = useState({
            bloqueoList: [],
            plazaList: [],
            motivoList: [],
            form: this._emptyForm(),
        });

        onWillStart(async () => {
            const [plazas, motivos] = await Promise.all([
                this.orm.searchRead("upopark.plaza", [], ["id", "codigo"]),
                this.orm.searchRead("upopark.motivo_bloqueo", [], ["id", "motivo"]),
            ]);
            this.state.plazaList = plazas;
            this.state.motivoList = motivos;
            await this.cargarBloqueos();
        });
    }

    _emptyForm() {
        return {
            referencia: "",
            inicio: "",
            fin: "",
            activo: true,
            bloqueo_plaza_plaza: "",
            bloqueo_plaza_motivo_bloqueo: "",
        };
    }

    async cargarBloqueos(query = "") {
        const domain = query && query.trim() ? [["referencia", "ilike", query.trim()]] : [];
        this.state.bloqueoList = await this.orm.searchRead(
            "upopark.bloqueo_plaza",
            domain,
            ["referencia", "inicio", "fin", "activo", "bloqueo_plaza_plaza", "bloqueo_plaza_motivo_bloqueo"]
        );
    }

    async searchBloqueos() {
        await this.cargarBloqueos(this.searchInput.el ? this.searchInput.el.value : "");
    }

    async crearBloqueo() {
        try {
            const fmtDt = (val) => val ? val.replace("T", " ") + (val.length === 16 ? ":00" : "") : false;
            await this.orm.create("upopark.bloqueo_plaza", [{
                referencia: this.state.form.referencia,
                inicio: fmtDt(this.state.form.inicio),
                fin: fmtDt(this.state.form.fin),
                activo: Boolean(this.state.form.activo),
                bloqueo_plaza_plaza: Number(this.state.form.bloqueo_plaza_plaza) || false,
                bloqueo_plaza_motivo_bloqueo: Number(this.state.form.bloqueo_plaza_motivo_bloqueo) || false,
            }]);
            this.state.form = this._emptyForm();
            this.notification.add("Bloqueo creado.", { type: "success" });
            await this.searchBloqueos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al crear bloqueo.", { type: "danger" });
        }
    }

    async alternarActivo(bloq) {
        try {
            await this.orm.write("upopark.bloqueo_plaza", [bloq.id], { activo: !bloq.activo });
            await this.searchBloqueos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al cambiar estado.", { type: "danger" });
        }
    }

    async deleteBloqueo(bloq) {
        try {
            await this.orm.unlink("upopark.bloqueo_plaza", [bloq.id]);
            this.notification.add("Bloqueo eliminado.", { type: "success" });
            await this.searchBloqueos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al borrar bloqueo.", { type: "danger" });
        }
    }
}

registry.category("actions").add("owl.action_BloqueoPlazaComponente_js", BloqueoPlazaComponente);
