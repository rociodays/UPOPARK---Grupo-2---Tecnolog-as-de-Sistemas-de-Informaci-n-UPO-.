/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class AparcamientoComponente extends Component {
    static template = "owl.AparcamientoComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");

        this.state = useState({
            aparcamientoList: [],
            campusList: [],
            zonaList: [],
            pavimentoList: [],
            filtroActivo: "todos", // todos | activos | inactivos
            isEdit: false,
            form: this._emptyForm(),
        });

        onWillStart(async () => {
            await this._cargarCatalogos();
            await this.cargarAparcamientos();
        });
    }

    _emptyForm() {
        return {
            id: null,
            nombre: "",
            codigo: "",
            capacidad: 10,
            activo: true,
            aparcamiento_campus: false,
            aparcamiento_zona: false,
            material_pavimento_id: false,
        };
    }

    async _cargarCatalogos() {
        const [campus, zonas, pavimentos] = await Promise.all([
            this.orm.searchRead("upopark.campus", [], ["id", "nombre"]),
            this.orm.searchRead("upopark.zona", [], ["id", "nombre"]),
            this.orm.searchRead("upopark.material_pavimento", [], ["id", "material"]),
        ]);
        this.state.campusList = campus;
        this.state.zonaList = zonas;
        this.state.pavimentoList = pavimentos;
    }

    async cargarAparcamientos(query = "") {
        const domain = [];
        if (this.state.filtroActivo === "activos") {
            domain.push(["activo", "=", true]);
        } else if (this.state.filtroActivo === "inactivos") {
            domain.push(["activo", "=", false]);
        }
        if (query && query.trim()) {
            const q = query.trim();
            domain.push("|", ["nombre", "ilike", q], ["codigo", "ilike", q]);
        }

        this.state.aparcamientoList = await this.orm.searchRead(
            "upopark.aparcamiento",
            domain,
            [
                "nombre",
                "codigo",
                "capacidad",
                "activo",
                "aparcamiento_campus",
                "aparcamiento_zona",
                "material_pavimento_id",
                "aparcamiento_plaza",
            ]
        );
    }

    async searchAparcamientos() {
        const q = this.searchInput.el ? this.searchInput.el.value : "";
        await this.cargarAparcamientos(q);
    }

    async cambiarFiltro(filtro) {
        this.state.filtroActivo = filtro;
        await this.searchAparcamientos();
    }

    addAparcamiento() {
        this.state.isEdit = false;
        this.state.form = this._emptyForm();
        if (this.state.pavimentoList.length) {
            this.state.form.material_pavimento_id = this.state.pavimentoList[0].id;
        }
    }

    editAparcamiento(apk) {
        this.state.isEdit = true;
        this.state.form = {
            id: apk.id,
            nombre: apk.nombre || "",
            codigo: apk.codigo || "",
            capacidad: apk.capacidad || 1,
            activo: Boolean(apk.activo),
            aparcamiento_campus: apk.aparcamiento_campus ? apk.aparcamiento_campus[0] : false,
            aparcamiento_zona: apk.aparcamiento_zona ? apk.aparcamiento_zona[0] : false,
            material_pavimento_id: apk.material_pavimento_id ? apk.material_pavimento_id[0] : false,
        };
    }

    async saveAparcamiento() {
        try {
            const vals = {
                nombre: this.state.form.nombre,
                codigo: this.state.form.codigo,
                capacidad: Number(this.state.form.capacidad),
                activo: Boolean(this.state.form.activo),
                aparcamiento_campus: Number(this.state.form.aparcamiento_campus) || false,
                aparcamiento_zona: Number(this.state.form.aparcamiento_zona) || false,
                material_pavimento_id: Number(this.state.form.material_pavimento_id) || false,
            };

            if (this.state.isEdit && this.state.form.id) {
                await this.orm.write("upopark.aparcamiento", [this.state.form.id], vals);
                this.notification.add("Aparcamiento actualizado.", { type: "success" });
            } else {
                await this.orm.create("upopark.aparcamiento", [vals]);
                this.notification.add("Aparcamiento creado.", { type: "success" });
            }
            await this.searchAparcamientos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al guardar aparcamiento.", {
                type: "danger",
            });
        }
    }

    async toggleActivo(apk) {
        try {
            await this.orm.call("upopark.aparcamiento", "action_alternar_activo", [[apk.id]]);
            await this.searchAparcamientos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "No se pudo cambiar el estado.", {
                type: "danger",
            });
        }
    }

    async deleteAparcamiento(apk) {
        try {
            await this.orm.unlink("upopark.aparcamiento", [apk.id]);
            this.notification.add("Aparcamiento eliminado.", { type: "success" });
            await this.searchAparcamientos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "No se pudo eliminar el aparcamiento.", {
                type: "danger",
            });
        }
    }
}

registry.category("actions").add("owl.action_AparcamientoComponente_js", AparcamientoComponente);
