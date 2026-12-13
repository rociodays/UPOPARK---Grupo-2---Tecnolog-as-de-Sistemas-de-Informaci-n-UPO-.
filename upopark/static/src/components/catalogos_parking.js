/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class CatalogosParkingComponente extends Component {
    static template = "owl.CatalogosParkingComponente";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");

        this.state = useState({
            tab: "tipo_plaza",
            tiposPlaza: [],
            estadosPlaza: [],
            conservaciones: [],
            pavimentos: [],
            motivosBloqueo: [],
            nivelesAcceso: [],
            nuevo: {
                tp_codigo: "", tp_nombre: "", tp_ev: false, tp_pmr: false,
                ep_estado: "",
                ec_estado: "", ec_activo: true,
                mp_material: "", mp_descripcion: "",
                mb_motivo: "", mb_descripcion: "",
                na_nivel: 1, na_descripcion: "",
            },
        });

        onWillStart(async () => {
            await this.cargarCatalogos();
        });
    }

    async cargarCatalogos() {
        const [tp, ep, ec, mp, mb, na] = await Promise.all([
            this.orm.searchRead("upopark.tipo_plaza", [], ["codigo", "nombre", "requiere_vehiculo_electrico", "accesible"]),
            this.orm.searchRead("upopark.estado_plaza", [], ["estado"]),
            this.orm.searchRead("upopark.estado_conservacion_plaza", [], ["estado", "activo"]),
            this.orm.searchRead("upopark.material_pavimento", [], ["material", "descripcion"]),
            this.orm.searchRead("upopark.motivo_bloqueo", [], ["motivo", "descripcion"]),
            this.orm.searchRead("upopark.nivel_acceso", [], ["nivel", "descripcion"]),
        ]);
        this.state.tiposPlaza = tp;
        this.state.estadosPlaza = ep;
        this.state.conservaciones = ec;
        this.state.pavimentos = mp;
        this.state.motivosBloqueo = mb;
        this.state.nivelesAcceso = na;
    }

    async crearRegistro(modelo, valores) {
        try {
            await this.orm.create(modelo, [valores]);
            this.notification.add("Registro creado correctamente.", { type: "success" });
            await this.cargarCatalogos();
        } catch (err) {
            this.notification.add(err.data?.message || err.message || "Error al crear registro.", { type: "danger" });
        }
    }
}

registry.category("actions").add("owl.action_CatalogosParkingComponente_js", CatalogosParkingComponente);
