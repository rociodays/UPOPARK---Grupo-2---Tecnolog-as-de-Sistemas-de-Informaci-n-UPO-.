from odoo import models, fields, api
from odoo.exceptions import ValidationError

class EstadoSensor(models.Model):
    _name = 'upopark.estado_sensor'
    _description = 'Estados del Sensor de Ocupación'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Estado', required=True)
    descripcion = fields.Char(string='Descripción')
    
    sensor_ids = fields.One2many('upopark.sensor_ocupacion', 'estado_sensor_id', string='Sensores')

    num_sensores = fields.Integer(string='Nº de Sensores', compute='_compute_num_sensores', store=True)

    _sql_constraints = [
        ('nombre_uniq', 'UNIQUE(nombre)', 'El estado del sensor ya está registrado.'),
    ]

    @api.depends('sensor_ids')
    def _compute_num_sensores(self):
        for record in self:
            record.num_sensores = len(record.sensor_ids)

    @api.onchange('nombre')
    def _onchange_nombre(self):
        if self.nombre:
            self.nombre = self.nombre.strip().capitalize()

    @api.constrains('descripcion')
    def _check_descripcion(self):
        for record in self:
            if record.descripcion and len(record.descripcion) > 250:
                raise ValidationError('La descripción no puede superar los 250 caracteres.')
