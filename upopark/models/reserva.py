from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re

class Reserva(models.Model):
    _name = 'upopark.reserva'
    _description = 'Reserva de Parking'

    name = fields.Char(string='Referencia', required=True, help='Referencia de la reserva.')
    fecha_inicio = fields.Datetime(string='Inicio', required=True)
    fecha_fin = fields.Datetime(string='Fin', required=True)

    vehiculo_id = fields.Many2one('upopark.vehiculo', string='Vehículo', required=True)
    estado_reserva_id = fields.Many2one('upopark.estado_reserva', string='Estado Actual', required=True)
    politica_reserva_id = fields.Many2one('upopark.politica_reserva', string='Política Aplicada', required=True)
    contacto_id = fields.Many2one('upopark.contacto', string='Contacto', required=True)
    plaza_id = fields.Many2one('upopark.plaza', string='Plaza', required=True)

    historial_ids = fields.One2many('upopark.historial_reserva', 'reserva_id', string='Historial de Cambios')
    cancelacion_ids = fields.One2many('upopark.cancelacion_reserva', 'reserva_id', string='Registros de Cancelación')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'La referencia de la reserva ya está registrada.')]

    duracion = fields.Float(string='Duracion', compute='_duracionTotal', store=True)
    vigente = fields.Boolean(string='Esta Vigente', compute='_vigente', store=False)

    #Validacion 1

    @api.constrains('name')
    def _check_formato_referencia(self):
        for record in self:
            if record.name and not re.match(r'^RES-\d{4}-\d{3,6}$', record.name):
                raise ValidationError('La referencia debe seguir el formato RES-YYYY-XXXX.')

    #Validacion 2

    @api.constrains('fecha_inicio')
    def _check_fecha_inicio(self):
        for record in self:
            if record.fecha_inicio:
                ahora = fields.Datetime.now()
                if record.fecha_inicio < ahora:
                    raise ValidationError('No puedes crear una reserva en el pasado.')

    #Validacion 3

    @api.constrains('fecha_inicio', 'fecha_fin', 'politica_reserva_id')
    def _check_logica_fechas_y_politica(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin:
                if record.fecha_fin <= record.fecha_inicio:
                    raise ValidationError('La fecha de fin debe ser posterior a la de inicio.')
                if record.politica_reserva_id and record.politica_reserva_id.duracion_maxima:
                    diferencia = record.fecha_fin - record.fecha_inicio
                    if diferencia.days > record.politica_reserva_id.duracion_maxima:
                        raise ValidationError(
                            f'La reserva de {diferencia.days} días excede el límite de '
                            f'{record.politica_reserva_id.duracion_maxima} días.'
                        )

    #Validacion 4

    @api.constrains('contacto_id', 'vehiculo_id')
    def _check_propietario_vehiculo(self):
        for record in self:
            if record.contacto_id and record.vehiculo_id and record.vehiculo_id.contacto_id.id != record.contacto_id.id:
                raise ValidationError('El contacto debe ser el propietario del vehículo.')

    #Validacion 5

    @api.constrains('fecha_inicio', 'fecha_fin', 'vehiculo_id', 'politica_reserva_id', 'contacto_id')
    def _check_restriccion_modificacion(self):
        for record in self:
            if record.estado_reserva_id and record.estado_reserva_id.name == 'finalizada':
                raise ValidationError('No se puede modificar una reserva que este finalizada.')

    #Regla Negocio 1

    @api.depends('fecha_inicio', 'fecha_fin')
    def _duracionTotal(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin:
                diferencia = record.fecha_fin - record.fecha_inicio
                record.duracion = diferencia.total_seconds() / 3600.0
            else:
                record.duracion = 0.0

    #Regla Negocio 2

    @api.depends('fecha_inicio', 'fecha_fin')
    def _vigente(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin:
                if record.fecha_inicio <= fields.Datetime.now() <= record.fecha_fin:
                    record.vigente = True
                else:
                    record.vigente = False
            else:
                record.vigente = False

    #Regla Negocio 3

    @api.model
    def extender_reserva(self, reserva_id, horas_extra):
        reserva = self.browse(reserva_id)
        reserva.ensure_one()
        if horas_extra and horas_extra > 0 and reserva.fecha_fin:
            nueva_fin = fields.Datetime.add(reserva.fecha_fin, hours=horas_extra)
            reserva.write({'fecha_fin': nueva_fin})

    #Regla Negocio 4

    @api.model
    def cambiar_estado_reserva(self, reserva, nuevo_estado):
        if nuevo_estado:
            ahora = fields.Datetime.now()
            if nuevo_estado and nuevo_estado.name in ('finalizada', 'cancelada'):
                if reserva.fecha_fin and reserva.fecha_fin > ahora:
                    reserva.write({'fecha_fin': ahora})
            reserva.write({'estado_reserva_id': nuevo_estado.id})

    #Regla Negocio 5

    @api.model
    def vincular_historial(self, reserva, historial):
        if historial:
            reserva.write({'historial_ids': [(6, 0, (reserva.historial_ids | historial).ids)]})

    #Informe

    def action_print_reserva(self):
        self.ensure_one()
        report = self.env.ref('upopark.action_upopark_reserva_report', raise_if_not_found=False)
        if not report:
            report = self.env['ir.actions.report'].search(
                [('report_name','=','upopark.upopark_reserva_template')], limit=1
            )
        
        if not report:
            from odoo.exceptions import UserError
            raise UserError(
                "No se encontró la accion del informe 'upopark.action_upopark_reserva_report' "
                "ni un reporte con report_name='upopark.upopark_reserva_template'."
            )
        
        return report.report_action(self)