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

    @api.constrains('texto')
    def _check_texto_longitud(self):
        for record in self:
            if record.texto and len(record.texto.strip()) < 2:
                raise ValidationError('El texto del mensaje es demasiado corto.')

    @api.constrains('comentario')
    def _check_comentario_longitud(self):
        for record in self:
            if record.comentario and len(record.comentario) > 250:
                raise ValidationError('El comentario no puede superar los 250 caracteres.')

    @api.constrains('fecha_hora', 'ticket_id')
    def _check_fecha_mensaje_vs_ticket(self):
        for record in self:
            if record.fecha_hora and record.ticket_id and record.ticket_id.fecha_creacion:
                if record.fecha_hora < record.ticket_id.fecha_creacion:
                    raise ValidationError('El mensaje no puede ser anterior a la creación del ticket.')

    @api.constrains('ticket_id')
    def _check_ticket_no_cerrado(self):
        for record in self:
            if record.ticket_id and record.ticket_id.descripcion and "[Ticket Cerrado" in record.ticket_id.descripcion:
                raise ValidationError('No puedes añadir mensajes a un ticket cerrado.')

    @api.model
    def cambiar_texto_mensaje(self, mensaje_id, nuevo_texto):
        mensaje = self.browse(mensaje_id)
        if mensaje.exists():
            mensaje.write({'texto': nuevo_texto})

    @api.model
    def eliminar_mensaje_seguro(self, mensaje_id):
        mensaje = self.browse(mensaje_id)
        if mensaje.exists():
            mensaje.unlink()

    @api.model
    def obtener_mensajes_por_ticket(self, ticket_id):
        return self.search([('ticket_id', '=', ticket_id)], order='fecha_hora asc')

    @api.model
    def cambiar_contacto_mensaje(self, mensaje_id, contacto_id):
        mensaje = self.browse(mensaje_id)
        if mensaje.exists():
            mensaje.write({'contacto_id': contacto_id})

    @api.model
    def contar_mensajes_ticket(self, ticket_id):
        return len(self.search([('ticket_id', '=', ticket_id)]))
