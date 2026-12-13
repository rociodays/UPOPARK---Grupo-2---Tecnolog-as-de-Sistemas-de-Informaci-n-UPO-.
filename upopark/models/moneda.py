from math import isfinite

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

    @api.constrains('nombre')
    def _check_nombre_no_vacio(self):
        for record in self:
            if not (record.nombre or "").strip():
                raise ValidationError('El campo nombre no puede estar vacío.')

    @api.constrains('simbolo')
    def _check_simbolo_no_vacio(self):
        for record in self:
            if not (record.simbolo or "").strip():
                raise ValidationError('El campo símbolo no puede estar vacío.')

    @api.constrains('tasa_cambio')
    def _check_tasa_cambio_valida(self):
        for record in self:
            if not isfinite(record.tasa_cambio) or record.tasa_cambio < 0:
                raise ValidationError('La tasa de cambio debe ser finita y no negativa.')

    @api.constrains('redondeo')
    def _check_redondeo_valido(self):
        for record in self:
            if not isfinite(record.redondeo) or record.redondeo <= 0:
                raise ValidationError('El redondeo debe ser finito y positivo.')

    @api.model
    def actualizar_tasa_cambio(self, registro_id, nuevo_valor):
        registro = self.browse(registro_id).exists()
        if not registro:
            raise ValidationError('El registro de moneda no existe.')
        registro.ensure_one()
        return registro.write({'tasa_cambio': nuevo_valor})

    @api.ondelete(at_uninstall=False)
    def _unlink_if_en_uso(self):
        for record in self:
            if record.sudo().with_context(active_test=False).tarifa_ids:
                raise ValidationError('No se puede eliminar el registro de moneda porque tiene registros asociados.')

    @api.model
    def obtener_sin_uso(self):
        return self.with_context(active_test=False).search_read(
            [('tarifa_ids', '=', False)], ['name', 'total_tarifas']
        )
