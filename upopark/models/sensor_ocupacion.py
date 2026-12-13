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
                raise ValidationError('La última conexión no puede ser futura.')

    @api.constrains('cod_ext')
    def _check_cod_ext_longitud(self):
        for record in self:
            if record.cod_ext and len(record.cod_ext) < 3:
                raise ValidationError('El código externo debe tener al menos 3 caracteres.')

    @api.constrains('cod_ext')
    def _check_cod_ext_alfanumerico(self):
        for record in self:
            if record.cod_ext and not record.cod_ext.replace('-', '').isalnum():
                raise ValidationError('El código solo debe contener letras, números y guiones.')

    @api.constrains('ult_conex')
    def _check_ult_conex_antigua(self):
        from datetime import timedelta
        for record in self:
            if record.ult_conex and record.ult_conex < (fields.Datetime.now() - timedelta(days=365)):
                raise ValidationError('La fecha de conexión es demasiado antigua (más de 1 año).')

    @api.constrains('estado_sensor_id', 'ult_conex')
    def _check_estado_y_conexion(self):
        for record in self:
            if record.estado_sensor_id and not record.ult_conex:
                raise ValidationError('Si el sensor tiene estado, debe registrar última conexión.')

    @api.model
    def cambiar_estado_sensor(self, sensor_id, estado_id):
        sensor = self.browse(sensor_id)
        if sensor.exists():
            sensor.write({'estado_sensor_id': estado_id})

    @api.model
    def eliminar_sensor_seguro(self, sensor_id):
        sensor = self.browse(sensor_id)
        if not sensor.exists():
            raise ValidationError('El sensor no existe.')
        if sensor.estancia_id:
            raise ValidationError('No puedes eliminar un sensor vinculado a una estancia.')
        sensor.unlink()

    @api.model
    def obtener_dias_inactivo(self, sensor_id):
        sensor = self.browse(sensor_id)
        return sensor.dias_inactivo if sensor.exists() else 0

    @api.model
    def desvincular_estancia(self, sensor_id):
        sensor = self.browse(sensor_id)
        if sensor.exists():
            sensor.write({'estancia_id': False})
