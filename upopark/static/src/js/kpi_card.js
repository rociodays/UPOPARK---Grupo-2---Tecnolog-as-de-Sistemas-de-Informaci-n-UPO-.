/** @odoo-module **/

import { Component } from "@odoo/owl";

export class KpiCard extends Component {
    static template = "upopark.KpiCard";
    static props = {
        title: String,
        value: [String, Number],
        subtitle: String,
        colorClass: { type: String, optional: true },
        icon: { type: String, optional: true },
        onSelect: { type: Function, optional: true },
    };

    handleClick() {
        if (this.props.onSelect) {
            this.props.onSelect();
        }
    }
}