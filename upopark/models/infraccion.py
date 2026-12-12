from odoo import api, models, fields
from odoo.exceptions import ValidationError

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

    _sql_constraints = [
        ('importe_no_negativo', 'CHECK(importe >= 0)', 'El importe de la infracción no puede ser negativo.'),
    ]

    @api.constrains('importe')
    def _check_importe(self):
        for rec in self:
            if rec.importe < 0:
                raise ValidationError('El importe de la infracción no puede ser negativo.')

    @api.constrains('fecha')
    def _check_fecha_infraccion(self):
        for rec in self:
            if rec.fecha and rec.fecha > fields.Datetime.now():
                raise ValidationError('La fecha de la infracción no puede ser futura.')

    @api.constrains('descripcion')
    def _check_descripcion_infraccion(self):
        for rec in self:
            if not rec.descripcion or len(rec.descripcion.strip()) < 10:
                raise ValidationError('La descripción de la infracción debe tener al menos 10 caracteres.')

    @api.constrains('aparcamiento_id')
    def _check_aparcamiento_activo(self):
        for rec in self:
            if rec.aparcamiento_id and not rec.aparcamiento_id.activo:
                raise ValidationError('No se puede registrar una infracción en un aparcamiento inactivo.')

    @api.onchange('tipo_infraccion_id')
    def _onchange_tipo_infraccion(self):
        if self.tipo_infraccion_id:
            self.importe = self.tipo_infraccion_id.importe_sugerido

    @api.onchange('vehiculo_id')
    def _onchange_vehiculo_id(self):
        if self.vehiculo_id and not self.descripcion:
            self.descripcion = f'Infracción detectada al vehículo {self.vehiculo_id.name}: '

    def action_aplicar_importe_sugerido(self):
        for rec in self:
            if rec.tipo_infraccion_id:
                rec.importe = rec.tipo_infraccion_id.importe_sugerido

    def action_generar_sancion(self):
        for rec in self:
            if rec.sancion_id:
                raise ValidationError('Esta infracción ya tiene una sanción generada.')
            if not rec.vehiculo_id or not rec.vehiculo_id.contacto_id:
                raise ValidationError('La infracción debe tener un vehículo con titular asignado para generar sanción.')
            tipo_sancion = self.env['upopark.tipo_sancion'].search([], limit=1)
            if not tipo_sancion:
                raise ValidationError('Configura al menos un Tipo de Sanción antes de sancionar.')
            sancion = self.env['upopark.sancion'].create({
                'fecha_inicio': fields.Date.today(),
                'motivos': rec.descripcion or 'Sanción derivada de infracción en campus',
                'tipo_sancion_id': tipo_sancion.id,
                'contacto_id': rec.vehiculo_id.contacto_id.id,
            })
            rec.sancion_id = sancion.id

    def action_anular_importe_por_alegacion(self):
        for rec in self:
            if rec.alegacion_id and rec.alegacion_id.estado == 'resuelta':
                rec.importe = 0.0