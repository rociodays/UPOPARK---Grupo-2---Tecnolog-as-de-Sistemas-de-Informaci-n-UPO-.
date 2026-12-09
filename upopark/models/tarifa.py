from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Tarifa(models.Model):
    _name = 'upopark.tarifa'
    _description = 'Tarifa de Precios'

    name = fields.Char(string='Nombre Tarifa', required=True)
    precio_kw = fields.Float(string='Precio por kW (€)', required=True)
    precio_minuto = fields.Float(string='Precio por Minuto (€)', required=True)

    moneda_id = fields.Many2one('upopark.moneda', string='Moneda')
    tipo_servicio_tarifa_id = fields.Many2one('upopark.tipo_servicio_tarifa', string='Tipo de servicio')

    linea_cargo_ids = fields.One2many('upopark.linea_cargo', 'tarifa_id', string='Cargos Aplicados')

    num_cargos_aplicados = fields.Integer(string='Nº Cargos Aplicados', compute='_compute_estadisticas_tarifa', store=True)
    total_facturado = fields.Float(string='Total Facturado (€)', compute='_compute_estadisticas_tarifa', store=True)

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'Ya existe una tarifa registrada con ese nombre.'),
        ('precios_no_negativos_check', 'CHECK(precio_kw >= 0 AND precio_minuto >= 0)', 'Los precios por kW y por minuto no pueden ser negativos.'),
    ]

    @api.depends('linea_cargo_ids', 'linea_cargo_ids.importe_total')
    def _compute_estadisticas_tarifa(self):
        for record in self:
            record.num_cargos_aplicados = len(record.linea_cargo_ids)
            record.total_facturado = sum(record.linea_cargo_ids.mapped('importe_total'))

    @api.onchange('precio_kw', 'precio_minuto')
    def _onchange_precios(self):
        if self.precio_kw < 0:
            self.precio_kw = 0.0
        if self.precio_minuto < 0:
            self.precio_minuto = 0.0

    @api.constrains('precio_kw', 'precio_minuto')
    def _check_precios_tarifa(self):
        for record in self:
            if record.precio_kw < 0 or record.precio_minuto < 0:
                raise ValidationError('Los precios de la tarifa no pueden ser negativos.')
            if record.precio_kw == 0 and record.precio_minuto == 0:
                raise ValidationError('La tarifa debe tener un precio mayor que 0 por kW o por minuto.')