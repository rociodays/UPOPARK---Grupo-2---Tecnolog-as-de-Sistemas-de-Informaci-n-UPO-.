from odoo import models, fields, api
from odoo.exceptions import ValidationError

class TipoVehiculo(models.Model):
    _name = 'upopark.tipo_vehiculo'
    _description = 'Tipo de Vehiculo'

    name = fields.Selection(
        [('coche', 'Coche'), ('moto', 'Moto'), ('furgoneta', 'Furgoneta'),
         ('camion', 'Camion'), ('autobus', 'Autobus')],
        string='Tipo de Vehiculo', required=True)
    descripcion = fields.Text(string='Descripcion')

    vehiculo_ids = fields.One2many('upopark.vehiculo', 'tipo_vehiculo_id', string='Vehiculos Registrados')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'El tipo de vehiculo ya esta registrado.')]

    nVehiculos = fields.Integer(string='Numero Vehiculos', compute='_nVehiculos', store=True)
    bActivo = fields.Boolean(string='Activo', compute='_bActivo', store=True)

    #Validacion 1

    @api.constrains('descripcion')
    def _check_descripcion(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion) <= 250:
                raise ValidationError('La descripción del tipo de vehículo debe tener entre 5 y 250 caracteres.')

    #Validacion 2

    @api.constrains('descripcion')
    def _check_descripcion_tipo(self):
        for record in self:
            if record.descripcion and record.descripcion == dict(record._fields['name'].selection).get(record.name):
                raise ValidationError('La descripcion no puede ser idéntica al tipo.')

    #Validacion 3

    @api.constrains('descripcion', 'vehiculo_ids')
    def _check_descripcion_uso(self):
        for record in self:
            if record.vehiculo_ids and not record.descripcion:
                raise ValidationError('La descripcion es obligatoria si hay vehiculos asociados.')

    #Validacion 4

    @api.constrains('nVehiculos')
    def _check_nVehiculos(self):
        for record in self:
            if record.nVehiculos < 0:
                raise ValidationError('El numero de vehiculos no puede ser negativo.')

    #Validacion 5

    @api.constrains('name')
    def _check_tipo_uso(self):
        for record in self:
            if record.name and record.vehiculo_ids:
                raise ValidationError('El tipo de vehiculo esta en uso.')

    #Regla negocio 1

    @api.depends('vehiculo_ids')
    def _nVehiculos(self):
        for record in self:
            record.nVehiculos = len(record.vehiculo_ids)

    #Regla negocio 2

    @api.depends('nVehiculos')
    def _bActivo(self):
        for record in self:
            if record.nVehiculos > 0:
                record.bActivo = True
            else:
                record.bActivo = False

    #Regla negocio 3

    @api.model
    def cambiar_descripcion(self, tipo_id, nueva_descripcion):
        tipo = self.browse(tipo_id)
        if not tipo.exists():
            raise ValidationError('El tipo de vehiculo no existe.')

        tipo.write({'descripcion': nueva_descripcion})

    #Regla negocio 4

    @api.model
    def eliminar_tipo(self, tipo_id):
        tipo = self.browse(tipo_id)
        if not tipo.exists():
            raise ValidationError('El tipo de vehiculo no existe.')

        if tipo.vehiculo_ids:
            raise ValidationError('El tipo de vehiculo tiene vehiculos asociados.')

        tipo.unlink()

    #Regla negocio 5

    @api.model
    def eliminar_vehiculos_asociados(self, tipo_id):
        tipo = self.browse(tipo_id)
        if not tipo.exists():
            raise ValidationError('El tipo de vehiculo no existe.')

        tipo.vehiculo_ids.unlink()