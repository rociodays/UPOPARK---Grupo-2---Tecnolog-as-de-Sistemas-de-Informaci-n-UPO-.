from odoo import api, models, fields

class Infraccion(models.Model):
    _name = 'upopark.infraccion'
    _description = 'Infracción'

    fecha = fields.Datetime(string='Fecha', required=True, default=fields.Datetime.now)
    descripcion = fields.Char(string='Descripción')
    importe = fields.Monetary(string='Importe', required=True, currency_field='currency_id')

    currency_id = fields.Many2one('res.currency', string='Moneda', required=True, default=lambda self: self.env.company.currency_id)
    tipo_infraccion_id = fields.Many2one('upopark.tipo_infraccion', string='Tipo de Infracción', required=True, ondelete='restrict')
    aparcamiento_id = fields.Many2one('upopark.aparcamiento', string='Aparcamiento', required=True, ondelete='restrict')
    vehiculo_id = fields.Many2one('upopark.vehiculo', string='Vehículo', ondelete='restrict')
    alegacion_id = fields.Many2one('upopark.alegacion', string='Alegación', ondelete='set null')
    sancion_id = fields.Many2one('upopark.sancion', string='Sanción', ondelete='set null')

    @api.constrains('importe')
    def _check_importe(self):
        for rec in self:
            if rec.importe < 0:
                raise ValidationError('El importe de la infracción no puede ser negativo.')