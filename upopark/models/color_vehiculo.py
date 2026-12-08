from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ColorVehiculo(models.Model):
    _name = 'upopark.color_vehiculo'
    _description = 'Color del Vehiculo'

    name = fields.Selection(
        [('blanco', 'Blanco'), ('negro', 'Negro'), ('gris', 'Gris'),
         ('azul', 'Azul'), ('rojo', 'Rojo'), ('verde', 'Verde'),
         ('amarillo', 'Amarillo'), ('otro', 'Otro')],
        string='Color Vehiculo', required=True)
    descripcion = fields.Text(string='Descripcion')

    vehiculo_ids = fields.One2many('upopark.vehiculo', 'color_vehiculo_id', string='Vehiculos Registrados')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'El color ya esta registrado.')]

    nVehiculos = fields.Integer(string='Numero Vehiculos', compute='_nVehiculos', store=True)
    bActivo = fields.Boolean(string='Activo', compute='_bActivo', store=True)

    #Validacion 1

    @api.constrains('descripcion')
    def _check_longitud_descripcion_color(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion) <= 250:
                raise ValidationError('La descripción del color debe tener entre 5 y 250 caracteres.')

    #Validacion 2

    @api.constrains('descripcion')
    def _check_descripcion_color(self):
        for record in self:
            if record.descripcion and record.descripcion == record.name:
                raise ValidationError('La descripcion no puede ser identica al color.')

    #Validacion 3

    @api.constrains('descripcion')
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
    def _check_color_uso(self):
        for record in self:
            if record.name and record.vehiculo_ids:
                raise ValidationError('El color de vehiculo esta en uso.')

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
    def cambiar_descripcion(self, color_id, nueva_descripcion):
        color = self.browse(color_id)
        if not color.exists():
            raise ValidationError('El color de vehiculo no existe.')

        color.write({'descripcion': nueva_descripcion})

    #Regla negocio 4

    @api.model
    def eliminar_color(self, color_id):
        color = self.browse(color_id)
        if not color.exists():
            raise ValidationError('El color de vehiculo no existe.')

        if color.vehiculo_ids:
            raise ValidationError('El color de vehiculo tiene vehiculos asociados.')

        color.unlink()

    #Regla negocio 5

    @api.model
    def eliminar_vehiculos_asociados(self, color_id):
        color = self.browse(color_id)
        if not color.exists():
            raise ValidationError('El color de vehiculo no existe.')

        color.vehiculo_ids.unlink()