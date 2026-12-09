from odoo import models, fields, api
from odoo.exceptions import ValidationError

class TipoDoc(models.Model):
    _name = 'upopark.tipo_doc'
    _description = 'Tipos de Documento'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Tipo de Documento', required=True)
    descripcion = fields.Char(string='Descripción')
    
    contacto_ids = fields.One2many('upopark.contacto', 'tipo_doc_id', string='Contactos')
    
    num_contactos = fields.Integer(string='Nº de Contactos', compute='_compute_num_contactos', store=True)

    _sql_constraints = [
        ('nombre_uniq', 'UNIQUE(nombre)', 'El tipo de documento ya está registrado.'),
    ]

    @api.depends('contacto_ids')
    def _compute_num_contactos(self):
        for record in self:
            record.num_contactos = len(record.contacto_ids)

    @api.onchange('nombre')
    def _onchange_nombre(self):
        if self.nombre:
            self.nombre = self.nombre.strip().title()

    @api.constrains('descripcion')
    def _check_descripcion(self):
        for record in self:
            if record.descripcion and len(record.descripcion) > 250:
                raise ValidationError('La descripción no puede superar los 250 caracteres.')
