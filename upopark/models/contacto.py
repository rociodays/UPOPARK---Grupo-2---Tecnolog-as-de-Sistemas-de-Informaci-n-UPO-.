from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re

class Contacto(models.Model):
    _name = 'upopark.contacto'
    _description = 'Gestión de Contactos'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Nombre', required=True)
    num_doc = fields.Char(string='Número de Documento', required=True)
    telefono = fields.Char(string='Teléfono')
    correo = fields.Char(string='Correo Electrónico')

    tipo_doc_id = fields.Many2one('upopark.tipo_doc', string='Tipo de Documento', required=True, ondelete='restrict')
    usuario_id = fields.Many2one('upopark.usuario', string='Usuario del Sistema', ondelete='set null')
    organizacion_id = fields.Many2one('upopark.organizacion', string='Organización', ondelete='set null')

    cargo_ids = fields.One2many('upopark.cargo', 'contacto_id', string='Cargos')
    sancion_ids = fields.One2many('upopark.sancion', 'contacto_id', string='Sanciones')
    ticket_ids = fields.One2many('upopark.ticket_soporte', 'contacto_id', string='Tickets')
    mensaje_ids = fields.One2many('upopark.mensaje_ticket', 'contacto_id', string='Mensajes')
    vehiculo_ids = fields.One2many('upopark.vehiculo', 'contacto_id', string='Vehículos')
    reserva_ids = fields.One2many('upopark.reserva', 'contacto_id', string='Reservas')

    num_vehiculos = fields.Integer(string='Nº de Vehículos', compute='_compute_num_vehiculos', store=True)

    _sql_constraints = [
        ('num_doc_tipo_uniq', 'UNIQUE(num_doc, tipo_doc_id)', 'Este número de documento ya está registrado para este tipo.'),
    ]

    @api.depends('vehiculo_ids')
    def _compute_num_vehiculos(self):
        for record in self:
            record.num_vehiculos = len(record.vehiculo_ids)

    @api.onchange('tipo_doc_id')
    def _onchange_tipo_doc(self):
        if self.num_doc:
            self.num_doc = self.num_doc.upper().strip()

    @api.constrains('correo')
    def _check_correo(self):
        for record in self:
            if record.correo and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', record.correo):
                raise ValidationError('El formato del correo electrónico no es válido.')

    @api.constrains('num_doc')
    def _check_num_doc(self):
        for record in self:
            if record.num_doc and len(record.num_doc) < 5:
                raise ValidationError('El número de documento debe tener al menos 5 caracteres.')
