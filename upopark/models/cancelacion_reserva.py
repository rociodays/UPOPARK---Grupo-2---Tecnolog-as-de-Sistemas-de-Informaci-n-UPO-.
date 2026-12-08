from odoo import models, fields, api
from odoo.exceptions import ValidationError

class CancelacionReserva(models.Model):
    _name = 'upopark.cancelacion_reserva'
    _description = 'Cancelación de Reserva'

    fecha_cancelacion = fields.Datetime(string='Fecha de Cancelacion', required=True)
    nota = fields.Text(string='Nota', help='Observaciones sobre el motivo de la cancelación.')

    reserva_id = fields.Many2one('upopark.reserva', string='Referencia Reserva', required=True)
    usuario_id = fields.Many2one('upopark.usuario', string='Usuario', required=True)

    _sql_constraints = [('reserva_uniq', 'UNIQUE(reserva_id)', 'Esta reserva ya ha sido cancelada.')]

    tiempoAntelacion = fields.Float(string='Tiempo Antelacion', compute='_tiempoAntelacion', store=True)

    #Validacion 1

    @api.constrains('fecha_cancelacion')
    def _check_fecha_cancelacion(self):
        for record in self:
            if record.fecha_cancelacion and record.fecha_cancelacion > fields.Datetime.now():
                raise ValidationError('No puedes registrar una cancelación en el futuro.')

    #Validacion 2

    @api.constrains('nota')
    def _check_nota_cancelacion(self):
        for record in self:
            if not record.nota or len(record.nota) < 10:
                raise ValidationError('La nota debe tener al menos 10 caracteres.')

    #Validacion 3

    @api.constrains('reserva_id')
    def _check_reserva_cancelada(self):
        for record in self:
            if record.reserva_id and record.reserva_id.estado_reserva_id.name in ['cancelada', 'finalizada']:
                raise ValidationError('La reserva ya ha esta cancelada.')

    #Validacion 4

    @api.constrains('usuario_id')
    def _check_usuario(self):
        for record in self:
            if record.usuario_id and not record.usuario_id.exists():
                raise ValidationError('El usuario asociado no existe.')

    #Validacion 5

    @api.constrains('reserva_id')
    def _check_reserva(self):
        for record in self:
            if record.reserva_id and not record.reserva_id.exists():
                raise ValidationError('La reserva asociada no existe.')

    #Regla Negocio 1

    @api.depends('fecha_cancelacion', 'reserva_id.fecha_inicio')
    def _tiempoAntelacion(self):
        for record in self:
            if record.fecha_cancelacion and record.reserva_id and record.reserva_id.fecha_inicio:
                diferencia = record.reserva_id.fecha_inicio - record.fecha_cancelacion
                record.tiempoAntelacion = diferencia.total_seconds() / 3600.0 
            else:
                record.tiempoAntelacion = 0.0

    #Regla Negocio 2

    @api.model
    def cambiar_nota(self, cancelacion_id, nueva_nota):
        cancelacion = self.browse(cancelacion_id)
        if not cancelacion.exists():
            raise ValidationError('La cancelación no existe.')
        else:
            cancelacion.write({'nota': nueva_nota})

    #Regla Negocio 3

    @api.model
    def cambiar_usuario(self, cancelacion_id, nuevo_usuario_id):
        cancelacion = self.browse(cancelacion_id)
        if not cancelacion.exists():
            raise ValidationError('La cancelación no existe.')
        else:
            cancelacion.write({'usuario_id': nuevo_usuario_id})

    #Regla Negocio 4

    @api.model
    def actualizar_estado_reserva(self, cancelacion_id, estado_id):
        cancelacion = self.browse(cancelacion_id)
        if not cancelacion.exists():
            raise ValidationError('La cancelacion no existe.')
        
        cancelacion.reserva_id.write({'estado_reserva_id': estado_id})

    #Regla Negocio 5

    @api.model
    def eliminar_cancelacion(self, cancelacion_id):
        cancelacion = self.browse(cancelacion_id)
        if not cancelacion.exists():
            raise ValidationError('La cancelacion no existe.')

        if cancelacion.reserva_id:
            raise ValidationError('La cancelacion esta asociada a una reserva.')

        cancelacion.unlink()
                    