from odoo import models, fields, api
from odoo.exceptions import ValidationError

class HistorialReserva(models.Model):
    _name = 'upopark.historial_reserva'
    _description = 'Historial de Cambios de Reserva'

    fecha_cambio = fields.Datetime(string='Fecha de Cambio', required=True)
    nota = fields.Text(string='Nota', help='Observaciones sobre el motivo del cambio de estado.')

    reserva_id = fields.Many2one('upopark.reserva', string='Reserva', required=True)
    estado_anterior_id = fields.Many2one('upopark.estado_reserva', string='Estado Anterior', required=True)
    estado_nuevo_id = fields.Many2one('upopark.estado_reserva', string='Estado Nuevo', required=True)

    tiempoInicio = fields.Float(string='Tiempo desde Inicio', compute='_tiempoInicio', store=True)

    #Validacion 1

    @api.constrains('fecha_cambio')
    def _check_fecha_cambio(self):
        for record in self:
            if record.fecha_cambio and record.fecha_cambio > fields.Datetime.now():
                raise ValidationError('El cambio de estado no puede ocurrir en el futuro.')

    #Validacion 2

    @api.constrains('estado_anterior_id', 'estado_nuevo_id')
    def _check_cambio_estado_real(self):
        for record in self:
            if record.estado_anterior_id and record.estado_nuevo_id and record.estado_anterior_id.id == record.estado_nuevo_id.id:
                raise ValidationError('El estado nuevo debe ser diferente al estado anterior.')

    #Validacion 3

    @api.constrains('nota')
    def _check_longitud_nota(self):
        for record in self:
            if record.nota and len(record.nota) > 500:
                raise ValidationError('La nota no puede superar los 500 caracteres.')

    #Validacion 4

    @api.constrains('reserva_id')
    def _check_reserva_existente(self):
        for record in self:
            if record.reserva_id and not record.reserva_id.exists():
                raise ValidationError('La reserva asociada no existe.')

    #Validacion 5

    @api.constrains('estado_anterior_id', 'estado_nuevo_id')
    def _check_estados_existentes(self):
        for record in self:
            if (record.estado_anterior_id and not record.estado_anterior_id.exists()) or (record.estado_nuevo_id and not record.estado_nuevo_id.exists()):
                raise ValidationError('El estado anterior o el estado nuevo no existen.')

    #Regla Negocio 1

    @api.depends('fecha_cambio', 'reserva_id.fecha_inicio')
    def _tiempoInicio(self):
        for record in self:
            if record.fecha_cambio and record.reserva_id and record.reserva_id.fecha_inicio:
                diferencia = record.fecha_cambio - record.reserva_id.fecha_inicio
                record.tiempoInicio = diferencia.total_seconds() / 3600.0
            else:
                record.tiempoInicio = 0.0

    #Regla Negocio 2

    @api.model
    def cambiar_nota(self, historial_id, nueva_nota):
        historial = self.browse(historial_id)
        if not historial.exists():
            raise ValidationError('El historial de reserva no existe.')
        historial.write({'nota': nueva_nota})

    #Regla Negocio 3

    @api.model
    def cambiar_fecha_cambio(self, historial_id, nueva_fecha):
        historial = self.browse(historial_id)
        if not historial.exists():
            raise ValidationError('El historial de reserva no existe.')
        historial.write({'fecha_cambio': nueva_fecha})

    #Regla Negocio 4

    @api.model
    def sincronizar_estado_reserva(self, historial_id):
        historial = self.browse(historial_id)
        if not historial.exists():
            raise ValidationError('El registro historico no existe.')
        historial.reserva_id.write({'estado_reserva_id': historial.estado_nuevo_id.id})

    #Regla Negocio 5

    @api.model
    def eliminar_historial(self, historial_id):
        historial = self.browse(historial_id)
        if not historial.exists():
            raise ValidationError('El historial de reserva no existe.')

        if historial.reserva_id:
            raise ValidationError('El historial esta asociado a una reserva.')
        
        historial.unlink()