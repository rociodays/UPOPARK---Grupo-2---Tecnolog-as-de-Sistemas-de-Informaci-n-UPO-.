from odoo import api, fields, models
from odoo.exceptions import ValidationError

class DescuentoAsignado(models.Model):
    _name = 'upopark.descuento_asignado'
    _description = 'Descuento Asignado'
    _rec_name = 'num_doc'

    codigo_tipo_descuento = fields.Char(
        string='Cód. Tipo Descuento', related='tipo_descuento_id.codigo',
        store=True, readonly=True,
    )
    tipo_doc = fields.Char(string='Tipo Doc.', required=True)
    num_doc = fields.Char(string='Núm. Doc.', required=True)
    fecha_inicio = fields.Date(string='Fecha Inicio', required=True)
    fecha_fin = fields.Date(string='Fecha Fin')
    activo = fields.Boolean(string='Activo', default=True)
    tipo_descuento_id = fields.Many2one(
        'upopark.tipo_descuento', string='Tipo de Descuento',
        required=True, ondelete='restrict', index=True,
    )
    porcentaje_aplicado = fields.Float(
        string='Porcentaje aplicado', compute='_compute_porcentaje_aplicado',
        store=True, readonly=True,
    )

    @api.depends('tipo_descuento_id', 'tipo_descuento_id.porcentaje')
    def _compute_porcentaje_aplicado(self):
        for record in self:
            record.porcentaje_aplicado = record.tipo_descuento_id.porcentaje or 0.0

    @api.onchange('fecha_inicio')
    def _onchange_fecha_inicio(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_fin < record.fecha_inicio:
                record.fecha_fin = False
                return {'warning': {
                    'title': 'Fechas del descuento',
                    'message': 'La fecha fin anterior al inicio se ha borrado.',
                }}

    @api.constrains('fecha_inicio', 'fecha_fin')
    def _check_fechas_descuento(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_fin < record.fecha_inicio:
                raise ValidationError('La fecha de fin del descuento no puede ser anterior a la de inicio.')

    def btn_activar(self):
        self.write({'activo': True})

    def btn_desactivar(self):
        self.write({'activo': False})
