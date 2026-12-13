/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CampusZonaComponente extends Component {
    static template = "owl.CampusZonaComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");

        this.state = useState({
            campusList: [],
            zonaList: [],
            organizacionList: [],
            nivelAccesoList: [],
            campusForm: { nombre: "", codigo: "", direccion: "", latitud: "37.35560", longitud: "-5.93220", campus_organizacion: "" },
            zonaForm: { nombre: "", codigo: "", zona_nivel_acceso: "" },
        });

        onWillStart(async () => {
            await this.cargarTodo();
        });
    }

    async cargarTodo() {
        const [campus, zonas, orgs, niveles] = await Promise.all([
            this.orm.searchRead("upopark.campus", [], ["nombre", "codigo", "direccion", "latitud", "longitud", "campus_organizacion", "num_aparcamientos"]),
            this.orm.searchRead("upopark.zona", [], ["nombre", "codigo", "zona_nivel_acceso", "num_aparcamientos"]),
            this.orm.searchRead("upopark.organizacion", [], ["id", "name"]),
            this.orm.searchRead("upopark.nivel_acceso", [], ["id", "nivel", "descripcion"]),
        ]);
        this.state.campusList = campus;
        this.state.zonaList = zonas;
        this.state.organizacionList = orgs;
        this.state.nivelAccesoList = niveles;
    }

    async crearCampus() {
        try {
            await this.orm.create("upopark.campus", [{
                nombre: this.state.campusForm.nombre,
                codigo: this.state.campusForm.codigo,
                direccion: this.state.campusForm.direccion,
                latitud: this.state.campusForm.latitud,
                longitud: this.state.campusForm.longitud,
                campus_organizacion: Number(this.state.campusForm.campus_organizacion) || false,
            }]);
            this.state.campusForm = { nombre: "", codigo: "", direccion: "", latitud: "37.35560", longitud: "-5.93220", campus_organizacion: "" };
            this.notification.add("Campus registrado.", { type: "success" });
            await this.cargarTodo();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al crear campus.", { type: "danger" });
        }
    }

    async crearZona() {
        try {
            await this.orm.create("upopark.zona", [{
                nombre: this.state.zonaForm.nombre,
                codigo: this.state.zonaForm.codigo,
                zona_nivel_acceso: Number(this.state.zonaForm.zona_nivel_acceso) || false,
            }]);
            this.state.zonaForm = { nombre: "", codigo: "", zona_nivel_acceso: "" };
            this.notification.add("Zona registrada.", { type: "success" });
            await this.cargarTodo();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al crear zona.", { type: "danger" });
        }
    }
}

registry.category("actions").add("owl.action_CampusZonaComponente_js", CampusZonaComponente);
