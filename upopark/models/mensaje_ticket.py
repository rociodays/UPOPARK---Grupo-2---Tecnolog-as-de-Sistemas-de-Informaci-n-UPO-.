from odoo import models, fields, api
from odoo.exceptions import ValidationError

class MensajeTicket(models.Model):
    _name = 'upopark.mensaje_ticket'
    _description = 'Mensajes de los Tickets'
    _rec_name = 'texto'

    fecha_hora = fields.Datetime(string='Fecha y Hora', default=fields.Datetime.now)
    texto = fields.Text(string='Texto', required=True)
    comentario = fields.Char(string='Comentario')
    
    ticket_id = fields.Many2one('upopark.ticket_soporte', string='Ticket', required=True, ondelete='cascade')
    contacto_id = fields.Many2one('upopark.contacto', string='Entregado a', ondelete='restrict')

    _sql_constraints = [
        ('ticket_fecha_uniq', 'UNIQUE(ticket_id, fecha_hora)', 'Ya existe un mensaje en este ticket con esta misma fecha y hora.'),
    ]

    @api.onchange('ticket_id')
    def _onchange_ticket_id(self):
        if self.ticket_id and self.ticket_id.contacto_id:
            self.contacto_id = self.ticket_id.contacto_id

    @api.constrains('fecha_hora')
    def _check_fecha_hora(self):
        for record in self:
            if record.fecha_hora and record.fecha_hora > fields.Datetime.now():
                raise ValidationError('La fecha del mensaje no puede ser futura.')
