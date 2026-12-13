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

    @api.constrains('nombre')
    def _check_nombre_longitud(self):
        for record in self:
            if record.nombre and len(record.nombre) < 3:
                raise ValidationError('El nombre debe tener al menos 3 caracteres.')

    @api.constrains('nombre')
    def _check_nombre_none(self):
        for record in self:
            if record.nombre and record.nombre.lower() in ['none', 'null', 'undefined']:
                raise ValidationError('El nombre no es válido.')

    @api.constrains('nombre', 'descripcion')
    def _check_descripcion_igual_nombre(self):
        for record in self:
            if record.descripcion and record.nombre and record.descripcion.lower() == record.nombre.lower():
                raise ValidationError('La descripción no puede ser idéntica al nombre.')

    @api.constrains('nombre')
    def _check_nombre_duplicado_case_insensitive(self):
        for record in self:
            if record.nombre:
                others = self.search([('id', '!=', record.id), ('nombre', '=ilike', record.nombre)])
                if others:
                    raise ValidationError('Ya existe un estado con un nombre similar.')

    @api.model
    def cambiar_nombre_estado(self, estado_id, nuevo_nombre):
        estado = self.browse(estado_id)
        if estado.exists():
            estado.write({'nombre': nuevo_nombre})

    @api.model
    def eliminar_estado_seguro(self, estado_id):
        estado = self.browse(estado_id)
        if not estado.exists():
            raise ValidationError('El estado no existe.')
        if estado.sensor_ids:
            raise ValidationError('No puedes eliminar un estado con sensores asignados.')
        estado.unlink()

    @api.model
    def obtener_total_sensores(self):
        return sum(self.search([]).mapped('num_sensores'))

    @api.model
    def cambiar_descripcion_estado(self, estado_id, nueva_descripcion):
        estado = self.browse(estado_id)
        if estado.exists():
            estado.write({'descripcion': nueva_descripcion})
