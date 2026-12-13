/** @odoo-module **/    

import { registry } from '@web/core/registry';
import { Component, useState, onWillStart, useRef } from '@odoo/owl';
import { useService } from "@web/core/utils/hooks";

class MotivoRestriccionComponente extends Component {
    setup() {
        this.state = useState({
            motivo: { name: "impago", descripcion: "" },
            motivoList: [],
            isEdit: false,
            activeId: false,
        })
        this.orm = useService("orm")
        this.model = "upopark.motivo_restriccion"
        this.searchInput = useRef("search-input")

        this.opcionesMotivo = {
            impago: "Impago",
            sancion: "Sanción",
            no_autorizado: "Vehículo no autorizado",
            otro: "Otro motivo",
        };

        onWillStart(async () => {
            await this.getAllMotivos();
        });
    }

    getNombreMotivo(clave) {
        return this.opcionesMotivo[clave] || clave;
    }

    async getAllMotivos() {
        this.state.motivoList = await this.orm.searchRead(
            this.model,
            [],
            ["name", "descripcion", "nRestricciones", "bActivo"]
        );
    }

    addMotivo() {
        this.resetForm();
        this.state.activeId = false;
        this.state.isEdit = false;
    }

    editMotivo(motivo) {
        this.state.activeId = motivo.id;
        this.state.isEdit = true;
        this.state.motivo = {
            name: motivo.name,
            descripcion: motivo.descripcion || "",
        };
    }

    async saveMotivo() {
        const datos = {
            name: this.state.motivo.name,
            descripcion: this.state.motivo.descripcion || false,
        };

        if (!this.state.isEdit) {
            await this.orm.create(this.model, [datos]);
        } else {
            await this.orm.write(this.model, [this.state.activeId], datos);
        }

        const closeBtn = document.querySelector('#modalMotivoRestriccion [data-bs-dismiss="modal"]');
        if (closeBtn) closeBtn.click();

        this.resetForm();
        await this.getAllMotivos();
    }


    resetForm() {
        this.state.motivo = { name: "impago", descripcion: "" };
    }

    async deleteMotivo(motivo) {
        await this.orm.unlink(this.model, [motivo.id]);
        await this.getAllMotivos();
    }

    async searchMotivos() {
        const text = this.searchInput.el.value;
        this.state.motivoList = await this.orm.searchRead(
            this.model,
            ['|', ['name', 'ilike', text], ['descripcion', 'ilike', text]],
            ["name", "descripcion", "nRestricciones", "bActivo"]
        );
    }

    async updateDescripcion(e, motivo) {
        await this.orm.call(this.model, "cambiar_descripcion", [motivo.id, e.target.value || false]);
        await this.getAllMotivos();
    }    
}
    
MotivoRestriccionComponente.template = 'owl.MotivoRestriccionComponente';
registry.category('actions').add('owl.action_MotivoRestriccionComponente_js', MotivoRestriccionComponente);