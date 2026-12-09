from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ResumenDiario(models.Model):
    _name = 'upopark.resumen_diario'
    _description = 'Resumen Diario de Ocupación'
    _rec_name = 'dia'

    dia = fields.Date(string='Día', required=True)
    min_ocup = fields.Integer(string='Ocupación Mínima')
    pico_ocup = fields.Integer(string='Pico de Ocupación')
    ratio_med = fields.Float(string='Ratio Medio')
    
    estancia_id = fields.Many2one('upopark.estancia', string='Estancia', ondelete='cascade')

    rango_ocupacion = fields.Integer(string='Rango de Ocupación', compute='_compute_rango_ocupacion', store=True)

    _sql_constraints = [
        ('dia_estancia_uniq', 'UNIQUE(dia, estancia_id)', 'Ya existe un resumen para esta estancia en este día.'),
    ]

    @api.depends('pico_ocup', 'min_ocup')
    def _compute_rango_ocupacion(self):
        for record in self:
            record.rango_ocupacion = (record.pico_ocup or 0) - (record.min_ocup or 0)

    @api.onchange('dia')
    def _onchange_dia(self):
        if self.dia and self.dia > fields.Date.today():
            self.dia = fields.Date.today()
            raise ValidationError('No puedes crear un resumen diario para una fecha futura.')

    @api.constrains('pico_ocup', 'min_ocup')
    def _check_ocupacion(self):
        for record in self:
            if record.pico_ocup and record.min_ocup and record.pico_ocup < record.min_ocup:
                raise ValidationError('El pico de ocupación no puede ser menor que la ocupación mínima.')
