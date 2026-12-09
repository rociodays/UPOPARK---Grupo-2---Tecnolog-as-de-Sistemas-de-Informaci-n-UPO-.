from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Moneda(models.Model):
    _name = 'upopark.moneda'
    _description = 'Moneda'

    name = fields.Char(string='Código ISO (Ej. EUR)', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    simbolo = fields.Char(string='Símbolo', required=True)
    tasa_cambio = fields.Float(string='Tasa de Cambio')
    redondeo = fields.Float(string='Redondeo', required=True, default=0.01)

    tarifa_ids = fields.One2many('upopark.tarifa', 'moneda_id', string='Tarifas')

    total_tarifas = fields.Integer(string='Total de tarifas', compute='_compute_total_tarifas', store=True)

    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(name)', 'El código de moneda debe ser único.'),
        ('redondeo_positivo', 'CHECK(redondeo > 0)', 'El redondeo debe ser positivo.')
    ]

    @api.constrains('name')
    def _check_codigo(self):
        for record in self:
            if len(record.name) != 3 or not record.name.isascii() or not record.name.isalpha() or not record.name.isupper():
                raise ValidationError('El código ISO debe tener tres letras mayúsculas.')

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('tarifa_ids')
    def _compute_total_tarifas(self):
        for record in self:
            record.total_tarifas = len(record.tarifa_ids)