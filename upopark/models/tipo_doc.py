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

    @api.constrains('nombre')
    def _check_nombre_longitud(self):
        for record in self:
            if record.nombre and len(record.nombre.strip()) < 3:
                raise ValidationError('El nombre del documento debe tener al menos 3 caracteres.')

    @api.constrains('nombre')
    def _check_nombre_numerico(self):
        for record in self:
            if record.nombre and record.nombre.isdigit():
                raise ValidationError('El nombre del documento no puede ser solo números.')

    @api.constrains('nombre', 'descripcion')
    def _check_descripcion_igual_nombre(self):
        for record in self:
            if record.descripcion and record.nombre and record.descripcion.lower() == record.nombre.lower():
                raise ValidationError('La descripción no puede ser idéntica al nombre.')

    @api.constrains('contacto_ids')
    def _check_contactos_duplicados(self):
        for record in self:
            if len(record.contacto_ids) > 0 and not record.nombre:
                raise ValidationError('No puedes tener contactos sin un nombre de documento.')

    @api.model
    def cambiar_descripcion(self, tipo_doc_id, nueva_descripcion):
        tipo_doc = self.browse(tipo_doc_id)
        if not tipo_doc.exists():
            raise ValidationError('El tipo de documento no existe.')
        tipo_doc.write({'descripcion': nueva_descripcion})

    @api.model
    def eliminar_tipo_doc_seguro(self, tipo_doc_id):
        tipo_doc = self.browse(tipo_doc_id)
        if not tipo_doc.exists():
            raise ValidationError('El tipo de documento no existe.')
        if tipo_doc.contacto_ids:
            raise ValidationError('No se puede eliminar: hay contactos usando este documento.')
        tipo_doc.unlink()

    @api.model
    def duplicar_tipo_doc(self, tipo_doc_id):
        tipo_doc = self.browse(tipo_doc_id)
        if tipo_doc.exists():
            tipo_doc.copy({'nombre': f"{tipo_doc.nombre} (Copia)"})

    @api.model
    def obtener_total_contactos(self):
        total = 0
        for record in self.search([]):
            total += len(record.contacto_ids)
        return total
