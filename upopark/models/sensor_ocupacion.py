from odoo import models, fields, api
from odoo.exceptions import ValidationError

class SensorOcupacion(models.Model):
    _name = 'upopark.sensor_ocupacion'
    _description = 'Sensores de Ocupación'
    _rec_name = 'cod_ext'

    cod_ext = fields.Char(string='Código Externo', required=True)
    ult_conex = fields.Datetime(string='Última Conexión')
    
    estado_sensor_id = fields.Many2one('upopark.estado_sensor', string='Estado', ondelete='restrict')
    estancia_id = fields.Many2one('upopark.estancia', string='Estancia', ondelete='set null')

    dias_inactivo = fields.Integer(string='Días Inactivo', compute='_compute_dias_inactivo', store=True)

    _sql_constraints = [
        ('cod_ext_uniq', 'UNIQUE(cod_ext)', 'El código externo del sensor ya está registrado.'),
    ]

    @api.depends('ult_conex')
    def _compute_dias_inactivo(self):
        ahora = fields.Datetime.now()
        for record in self:
            if record.ult_conex:
                delta = ahora - record.ult_conex
                record.dias_inactivo = delta.days
            else:
                record.dias_inactivo = 0

    @api.onchange('estado_sensor_id')
    def _onchange_estado_sensor(self):
        if self.estado_sensor_id:
            self.ult_conex = fields.Datetime.now()

    @api.constrains('ult_conex')
    def _check_ult_conex(self):
        for record in self:
            if record.ult_conex and record.ult_conex > fields.Datetime.now():
                raise ValidationError('La última conexión no puede ser una fecha futura.')
