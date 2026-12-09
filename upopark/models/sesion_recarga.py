from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SesionRecarga(models.Model):
    _name = 'upopark.sesion_recarga'
    _description = 'Sesión de Recarga'

    name = fields.Char(string='Referencia de Sesión', required=True)
    fecha = fields.Datetime(string='Fecha y Hora', required=True, default=fields.Datetime.now)
    kw_consumidos = fields.Float(string='kW Consumidos', required=True)

    usuario_id = fields.Many2one('upopark.usuario', string='Usuario', required=True)
    conector_id = fields.Many2one('upopark.conector', string='Conector Usado', required=True)
    linea_cargo_ids = fields.One2many('upopark.linea_cargo', 'sesion_id', string='Líneas de Facturación')

    duracion_estimada_min = fields.Float(string='Duración Estimada (min)', compute='_compute_duracion_estimada', store=True)
    importe_facturado = fields.Float(string='Total Facturado (€)', compute='_compute_importe_facturado', store=True)

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'La referencia de la sesión de recarga ya está registrada.'),
        ('kw_consumidos_check', 'CHECK(kw_consumidos > 0)', 'Los kW consumidos deben ser mayores que 0.'),
    ]

    @api.depends('kw_consumidos', 'conector_id.potencia_kw')
    def _compute_duracion_estimada(self):
        for record in self:
            if record.kw_consumidos > 0 and record.conector_id and record.conector_id.potencia_kw > 0:
                record.duracion_estimada_min = (record.kw_consumidos / record.conector_id.potencia_kw) * 60.0
            else:
                record.duracion_estimada_min = 0.0

    @api.depends('linea_cargo_ids', 'linea_cargo_ids.importe_total')
    def _compute_importe_facturado(self):
        for record in self:
            record.importe_facturado = sum(record.linea_cargo_ids.mapped('importe_total'))

    @api.onchange('usuario_id', 'conector_id')
    def _onchange_referencia_sesion(self):
        if self.usuario_id and self.conector_id and not self.name:
            self.name = f"SES-{self.conector_id.name}-{self.usuario_id.dni}"

    @api.constrains('kw_consumidos')
    def _check_kw_consumidos(self):
        for record in self:
            if record.kw_consumidos <= 0:
                raise ValidationError('El consumo energético (kW) de la sesión debe ser mayor que 0.')

    @api.constrains('conector_id')
    def _check_estacion_operativa(self):
        for record in self:
            if record.conector_id and record.conector_id.estacion_id.estado == 'mantenimiento':
                raise ValidationError('No se puede registrar una sesión en una estación que está en mantenimiento.')

    @api.constrains('fecha')
    def _check_fecha_no_futura(self):
        for record in self:
            if record.fecha and record.fecha > fields.Datetime.now():
                raise ValidationError('La fecha de la sesión de recarga no puede ser futura.')