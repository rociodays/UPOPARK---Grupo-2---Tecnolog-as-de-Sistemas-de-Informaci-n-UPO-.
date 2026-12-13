/** @odoo-module **/

import { Component, useState, onWillStart, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class PlazaComponente extends Component {
    static template = "owl.PlazaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.searchInput = useRef("search-input");

        this.state = useState({
            plazaList: [],
            aparcamientoList: [],
            estadoPlazaList: [],
            conservacionList: [],
            tipoPlazaList: [],
            filtroAparcamiento: "",
            isEdit: false,
            form: this._emptyForm(),
        });

        onWillStart(async () => {
            await this._cargarCatalogos();
            await this.cargarPlazas();
        });
    }

    _emptyForm() {
        return {
            id: null,
            codigo: "",
            longitud: 5,
            anchura: 2,
            plaza_aparcamiento: false,
            plaza_estado_plaza: false,
            plaza_estado_conservacion: false,
            tipo_plaza_id: false,
        };
    }

    async _cargarCatalogos() {
        const [apks, estados, conservaciones, tipos] = await Promise.all([
            this.orm.searchRead("upopark.aparcamiento", [], ["id", "nombre"]),
            this.orm.searchRead("upopark.estado_plaza", [], ["id", "estado"]),
            this.orm.searchRead("upopark.estado_conservacion_plaza", [], ["id", "estado"]),
            this.orm.searchRead("upopark.tipo_plaza", [], ["id", "nombre"]),
        ]);
        this.state.aparcamientoList = apks;
        this.state.estadoPlazaList = estados;
        this.state.conservacionList = conservaciones;
        this.state.tipoPlazaList = tipos;
    }

    async cargarPlazas(query = "") {
        const domain = [];
        if (this.state.filtroAparcamiento) {
            domain.push(["plaza_aparcamiento", "=", Number(this.state.filtroAparcamiento)]);
        }
        if (query && query.trim()) {
            domain.push(["codigo", "ilike", query.trim()]);
        }

        this.state.plazaList = await this.orm.searchRead(
            "upopark.plaza",
            domain,
            [
                "codigo",
                "longitud",
                "anchura",
                "plaza_aparcamiento",
                "plaza_estado_plaza",
                "plaza_estado_conservacion",
                "tipo_plaza_id",
                "plaza_bloqueo_plaza",
                "plaza_conector",
            ]
        );
    }

    async searchPlazas() {
        const q = this.searchInput.el ? this.searchInput.el.value : "";
        await this.cargarPlazas(q);
    }

    async onChangeFiltroApk(ev) {
        this.state.filtroAparcamiento = ev.target.value;
        await this.searchPlazas();
    }

    async cambiarEstadoRapido(ev, plaza) {
        const nuevoEstadoId = Number(ev.target.value) || false;
        try {
            await this.orm.write("upopark.plaza", [plaza.id], { plaza_estado_plaza: nuevoEstadoId });
            this.notification.add(`Estado actualizado en plaza ${plaza.codigo}.`, { type: "success" });
            await this.searchPlazas();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al cambiar estado.", {
                type: "danger",
            });
        }
    }

    async quitarBloqueo(plaza) {
        try {
            await this.orm.call("upopark.plaza", "btn_eliminarBloqueo", [[plaza.id]]);
            this.notification.add(`Bloqueo eliminado de ${plaza.codigo}.`, { type: "success" });
            await this.searchPlazas();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al quitar bloqueo.", {
                type: "danger",
            });
        }
    }

    async quitarConector(plaza) {
        try {
            await this.orm.call("upopark.plaza", "btn_eliminarConector", [[plaza.id]]);
            this.notification.add(`Conector desvinculado de ${plaza.codigo}.`, { type: "success" });
            await this.searchPlazas();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al quitar conector.", {
                type: "danger",
            });
        }
    }

    addPlaza() {
        this.state.isEdit = false;
        this.state.form = this._emptyForm();
        if (this.state.aparcamientoList.length) {
            this.state.form.plaza_aparcamiento = this.state.aparcamientoList[0].id;
        }
    }

    editPlaza(plaza) {
        this.state.isEdit = true;
        this.state.form = {
            id: plaza.id,
            codigo: plaza.codigo || "",
            longitud: plaza.longitud || 5,
            anchura: plaza.anchura || 2,
            plaza_aparcamiento: plaza.plaza_aparcamiento ? plaza.plaza_aparcamiento[0] : false,
            plaza_estado_plaza: plaza.plaza_estado_plaza ? plaza.plaza_estado_plaza[0] : false,
            plaza_estado_conservacion: plaza.plaza_estado_conservacion ? plaza.plaza_estado_conservacion[0] : false,
            tipo_plaza_id: plaza.tipo_plaza_id ? plaza.tipo_plaza_id[0] : false,
        };
    }

    async savePlaza() {
        try {
            const vals = {
                codigo: this.state.form.codigo,
                longitud: Number(this.state.form.longitud),
                anchura: Number(this.state.form.anchura),
                plaza_aparcamiento: Number(this.state.form.plaza_aparcamiento) || false,
                plaza_estado_plaza: Number(this.state.form.plaza_estado_plaza) || false,
                plaza_estado_conservacion: Number(this.state.form.plaza_estado_conservacion) || false,
                tipo_plaza_id: Number(this.state.form.tipo_plaza_id) || false,
            };
            if (this.state.isEdit && this.state.form.id) {
                await this.orm.write("upopark.plaza", [this.state.form.id], vals);
                this.notification.add("Plaza actualizada.", { type: "success" });
            } else {
                await this.orm.create("upopark.plaza", [vals]);
                this.notification.add("Plaza creada.", { type: "success" });
            }
            await this.searchPlazas();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al guardar plaza.", {
                type: "danger",
            });
        }
    }
}

registry.category("actions").add("owl.action_PlazaComponente_js", PlazaComponente);
