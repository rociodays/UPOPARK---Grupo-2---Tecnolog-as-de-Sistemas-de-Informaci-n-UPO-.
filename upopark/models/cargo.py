from odoo import api, models, fields
from odoo.exceptions import ValidationError

class Cargo(models.Model):
    _name = 'upopark.cargo'
    _description = 'Cargo'
    _rec_name = 'referencia'

    referencia = fields.Char(string='Referencia', required=True)
    emision = fields.Datetime(string='Emisión', required=True, default=fields.Datetime.now)
    importe = fields.Monetary(string='Importe Total', required=True, currency_field='currency_id')

    currency_id = fields.Many2one('res.currency', string='Moneda', required=True, default=lambda self: self.env.company.currency_id)
    tipo_servicio_cargo_id = fields.Many2one('upopark.tipo_servicio_cargo', string='Tipo de Servicio', required=True)
    linea_cargo_id = fields.Many2one('upopark.linea_cargo', string='Línea', required=True)
    estado_cargo_id = fields.Many2one('upopark.estado_cargo', string='Estado', required=True)
    contacto_id = fields.Many2one('upopark.contacto', string='Contacto', required=True)
    plazo_pago_id = fields.Many2one('upopark.plazo_pago', string='Plazo de Pago', ondelete="restrict")
    sesion_carga_id = fields.Many2one('upopark.sesion_recarga', string='Sesión de recarga', ondelete="set null")
    estancia_ids = fields.One2many('upopark.estancia', 'cargo_id', string='Estancias')
    metodo_pago_ids = fields.Many2many('upopark.metodo_pago', string='Métodos de Pago')

    _sql_constraints = [('referencia_uniq', 'unique(referencia)', 'La referencia del cargo debe ser única.')]

    @api.constrains('importe')
    def _check_importe(self):
        for rec in self:
            if rec.importe < 0:
                raise ValidationError('El importe del cargo no puede ser negativo.')

    @api.constrains('referencia')
    def _check_referencia_cargo(self):
        for rec in self:
            if rec.referencia and len(rec.referencia.strip()) < 4:
                raise ValidationError('La referencia del cargo debe tener al menos 4 caracteres.')

    @api.constrains('emision')
    def _check_emision_no_futura(self):
        for rec in self:
            if rec.emision and rec.emision > fields.Datetime.now():
                raise ValidationError('La fecha de emisión del cargo no puede ser futura.')

    @api.constrains('importe', 'linea_cargo_id')
    def _check_importe_con_linea(self):
        for rec in self:
            if rec.linea_cargo_id and rec.importe == 0 and rec.linea_cargo_id.importe_total > 0:
                raise ValidationError('El importe del cargo no puede ser 0 si la línea asociada tiene coste.')

    @api.onchange('linea_cargo_id')
    def _onchange_linea_cargo_id(self):
        if self.linea_cargo_id:
            self.importe = self.linea_cargo_id.importe_total

    @api.onchange('referencia')
    def _onchange_referencia(self):
        if self.referencia:
            self.referencia = self.referencia.strip().upper()

    def action_marcar_pagado(self):
        estado_pagado = self.env['upopark.estado_cargo'].search([('estado', '=', 'pagado')], limit=1)
        if not estado_pagado:
            raise ValidationError('No existe el estado "pagado" configurado en Estado de Cargo.')
        self.write({'estado_cargo_id': estado_pagado.id})

    def action_marcar_pendiente(self):
        estado_pend = self.env['upopark.estado_cargo'].search([('estado', '=', 'pendiente')], limit=1)
        if not estado_pend:
            raise ValidationError('No existe el estado "pendiente" configurado en Estado de Cargo.')
        self.write({'estado_cargo_id': estado_pend.id})

    def action_sincronizar_importe(self):
        for rec in self:
            if rec.linea_cargo_id:
                rec.importe = rec.linea_cargo_id.importe_total