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

    @api.constrains('telefono')
    def _check_telefono(self):
        for record in self:
            if record.telefono and not record.telefono.isdigit():
                raise ValidationError('El teléfono solo debe contener números.')

    @api.constrains('nombre')
    def _check_nombre_vacio(self):
        for record in self:
            if record.nombre and not record.nombre.strip():
                raise ValidationError('El nombre no puede estar en blanco.')

    @api.constrains('correo')
    def _check_correo_minusculas(self):
        for record in self:
            if record.correo and record.correo != record.correo.lower():
                raise ValidationError('El correo debe estar en minúsculas.')

    @api.model
    def cambiar_correo(self, contacto_id, nuevo_correo):
        contacto = self.browse(contacto_id)
        if not contacto.exists():
            raise ValidationError('El contacto no existe.')
        contacto.write({'correo': nuevo_correo})

    @api.model
    def eliminar_contacto_seguro(self, contacto_id):
        contacto = self.browse(contacto_id)
        if not contacto.exists():
            raise ValidationError('El contacto no existe.')
        if contacto.reserva_ids or contacto.vehiculo_ids:
            raise ValidationError('No se puede eliminar: tiene vehículos o reservas asociadas.')
        contacto.unlink()

    @api.model
    def obtener_matriculas_contacto(self, contacto_id):
        contacto = self.browse(contacto_id)
        if contacto.exists():
            return contacto.vehiculo_ids.mapped('name')
        return []

    @api.model
    def cambiar_nombre_contacto(self, contacto_id, nuevo_nombre):
        contacto = self.browse(contacto_id)
        if contacto.exists():
            contacto.write({'nombre': nuevo_nombre})
