from odoo import models, fields, api
from odoo.exceptions import ValidationError

class EstadoReserva(models.Model):
    _name = 'upopark.estado_reserva'
    _description = 'Estados de Reserva'

    name = fields.Selection(
        [('borrador', 'Borrador'), ('confirmada', 'Confirmada'), ('activa', 'Activa'),
         ('finalizada', 'Finalizada'), ('cancelada', 'Cancelada')],
        string='Estado Reserva', required=True)
    descripcion = fields.Text(string='Descripcion')

    reserva_ids = fields.One2many('upopark.reserva', 'estado_reserva_id', string='Reservas en este Estado')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'El estado de reserva ya esta registrado.')]

    nReservas = fields.Integer(string='Numero Reservas', compute='_nReservas', store=True)
    bActivo = fields.Boolean(string='Activo', compute='_bActivo', store=True)

    #Validacion 1

    @api.constrains('descripcion')
    def _check_descripcion(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion) <= 250:
                raise ValidationError('La descripción del estado debe tener entre 5 y 250 caracteres.')

    #Validacion 2

    @api.constrains('name')
    def _check_estado_uso(self):
        for record in self:
            if record.name and record.reserva_ids:
                raise ValidationError('El estado de reserva esta en uso.')

    #Validacion 3

    @api.constrains('descripcion')
    def _check_descripcion_uso(self):
        for record in self:
            if record.reserva_ids and not record.descripcion:
                raise ValidationError('La descripcion es obligatoria si hay reservas asociadas.')

    #Validacion 4

    @api.constrains('nReservas')
    def _check_nReservas(self):
        for record in self:
            if record.nReservas < 0:
                raise ValidationError('El numero de reservas no puede ser negativo.')

    #Validacion 5

    @api.constrains('descripcion')
    def _check_descripcion_motivo(self):
        for record in self:
                if record.descripcion and record.descripcion == record.name:
                    raise ValidationError('La descripcion no puede ser identica al estado.')

    #Regla negocio 1

    @api.depends('reserva_ids')
    def _nReservas(self):
        for record in self:
            record.nReservas = len(record.reserva_ids)

    #Regla negocio 2

    @api.depends('nReservas')
    def _bActivo(self):
        for record in self:
            if record.nReservas > 0:
                record.bActivo = True
            else:
                record.bActivo = False

    #Regla negocio 3

    @api.model
    def cambiar_descripcion(self, estado_id, nueva_descripcion):
        estado = self.browse(estado_id)
        if not estado.exists():
            raise ValidationError('El estado no existe.')
        
        estado.write({'descripcion': nueva_descripcion})

    #Regla negocio 4

    @api.model
    def eliminar_estado(self, estado_id):
        estado = self.browse(estado_id)
        if not estado.exists():
            raise ValidationError('El estado no existe.')

        if estado.reserva_ids:
            raise ValidationError('El estado tiene reservas asociadas.')

        estado.unlink()

    #Regla negocio 5

    @api.model
    def eliminar_reservas_asociadas(self, estado_id):
        estado = self.browse(estado_id)
        if not estado.exists():
            raise ValidationError('El estado no existe.')

        estado.reserva_ids.unlink()