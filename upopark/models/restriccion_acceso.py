from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re

class RestriccionAcceso(models.Model):
    _name = 'upopark.restriccion_acceso'
    _description = 'Restriccion de Acceso'

    name = fields.Char(string='Matricula', required=True)
    fecha_inicio = fields.Datetime(string='Inicio', required=True)
    fecha_fin = fields.Datetime(string='Fin', required=True)  

    vehiculo_id = fields.Many2one('upopark.vehiculo', string='Vehiculo', required=True)
    motivo_restriccion_id = fields.Many2one('upopark.motivo_restriccion', string='Motivo', required=True)

    duracion = fields.Float(string='Duracion', compute='_duracionTotal', store=True)
    activo = fields.Boolean(string='Activa', compute='_activo',store=False)

    #Validacion 1

    @api.constrains('fecha_inicio')
    def _check_fecha_inicio(self):
        for record in self:
            if record.fecha_inicio and record.fecha_inicio < fields.Datetime.now():
                raise ValidationError('La restriccion no puede empezar en el pasado.')

    #Validacion 2

    @api.constrains('fecha_inicio', 'fecha_fin')
    def _check_rango_fechas(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_fin <= record.fecha_inicio:
                raise ValidationError('La fecha de fin no puede ser anterior a la de inicio.')

    #Validacion 3

    @api.constrains('name','vehiculo_id')

    def _check_matricula_vehiculo(self):
        for record in self:
            if record.name and record.vehiculo_id and record.name != record.vehiculo_id.name:
                raise ValidationError('La matricula de la restriccion debe coincidir con la del vehiculo asociado.')

    #Validacion 4

    @api.constrains('name')
    def _check_formato_matricula(self):
        for record in self:
            if record.name and not re.match(r'^[A-Z0-9]{4,10}$', record.name):
                raise ValidationError('El formato de la matricula es incorrecto.')

    #Validacion 5

    @api.constrains('vehiculo_id')
    def _check_vehiculo_existente(self):
        for record in self:
            if record.vehiculo_id and not record.vehiculo_id.exists():
                raise ValidationError('El vehiculo asociado no existe.')

    #Regla Negocio 1

    @api.depends('fecha_inicio', 'fecha_fin')
    def _activo(self):
        ahora = fields.Datetime.now()
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_inicio <= ahora <= record.fecha_fin:
                record.activo = True
            else:
                record.activo = False

    #Regla Negocio 2

    @api.depends('fecha_inicio', 'fecha_fin')
    def _duracionTotal(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin:
                duracion = record.fecha_fin - record.fecha_inicio
                record.duracion = duracion.total_seconds() / 3600.0
            else:
                record.duracion = 0.0

    #Regla Negocio 3

    @api.model
    def modificar_restriccion(self, restriccion_id, nueva_fecha_fin):
        restriccion = self.browse(restriccion_id)
        if not restriccion.exists():
            raise ValidationError('La restriccion no existe.')
        else:
            restriccion.write({'fecha_fin': nueva_fecha_fin})

    #Regla Negocio 4

    @api.model
    def eliminar_restriccion(self, restriccion_id):
        restriccion = self.browse(restriccion_id)
        if not restriccion.exists():
            raise ValidationError('La restriccion no existe.')

        if restriccion.activo:
            raise ValidationError('La restriccion esta activa.')
        
        restriccion.unlink()

    #Regla Negocio 5

    @api.model
    def cambiar_motivo_restriccion(self, restriccion_id, nuevo_motivo_id):
        restriccion = self.browse(restriccion_id)
        if not restriccion.exists():
            raise ValidationError('La restriccion no existe.')
        
        restriccion.write({'motivo_restriccion_id': nuevo_motivo_id})