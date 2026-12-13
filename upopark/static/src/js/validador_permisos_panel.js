/** @odoo-module **/

import { Component, useState, onWillStart } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

export class ValidadorPermisosPanel extends Component {
    static template = "upopark.ValidadorPermisosPanel";

    setup() {
        this.orm = useService("orm");
        this.notification = useService("notification");
        this.state = useState({
            permisos: [],
            loading: true,
        });

        onWillStart(async () => {
            await this.cargarPermisos();
        });
    }

    async cargarPermisos() {
        this.state.loading = true;
        this.state.permisos = await this.orm.searchRead(
            "upopark.estado_permiso",
            [],
            ["permiso_acceso_id", "estado", "descripcion"],
            { order: "id desc" }
        );
        this.state.loading = false;
    }

    async aprobar(id) {
        await this.orm.call("upopark.estado_permiso", "action_aprobar", [[id]]);
        this.notification.add("Permiso aprobado.", { type: "success" });
        await this.cargarPermisos();
    }

    async denegar(id) {
        await this.orm.call("upopark.estado_permiso", "action_denegar", [[id]]);
        this.notification.add("Permiso denegado.", { type: "warning" });
        await this.cargarPermisos();
    }
}

registry.category("actions").add("upopark.validador_permisos_panel", ValidadorPermisosPanel);