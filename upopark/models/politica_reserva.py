from odoo import models, fields, api
from odoo.exceptions import ValidationError


class PoliticaReserva(models.Model):
    _name = 'upopark.politica_reserva'
    _description = 'Politica de Reserva'

    name = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre')
    dias_antelacion = fields.Integer(string='Dias de antelación', required=True)
    duracion_maxima = fields.Integer(string='Duración maxima', required=True)
    antelacion_cancelacion = fields.Integer(string='Antelación de cancelacion', required=True)

    reserva_ids = fields.One2many('upopark.reserva', 'politica_reserva_id', string='Reservas vinculadas')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'El código de la política ya está registrado.')]

    numeroReservas = fields.Integer(string='Numero de Reservas', compute='_compute_numeroReservas', store=True)

    #Validacion 1

    @api.constrains('nombre')
    def _check_longitud_nombre(self):
        for record in self:
            if record.nombre and not 3 <= len(record.nombre) <= 100:
                raise ValidationError('El nombre de la política debe tener entre 3 y 100 caracteres.')

    #Validacion 2

    @api.constrains('duracion_maxima', 'dias_antelacion', 'antelacion_cancelacion')
    def _check_valores_numericos(self):
        for record in self:
            if record.duracion_maxima < 1:
                raise ValidationError('La duración maxima debe ser al menos 1 día.')
            if record.dias_antelacion < 0:
                raise ValidationError('Los días de antelación no pueden ser negativos.')
            if record.antelacion_cancelacion < 0:
                raise ValidationError('La antelación de cancelación no puede ser negativa.')

    #Validacion 3

    @api.constrains('duracion_maxima')
    def _check_duracion_maxima(self):
        for record in self:
            if record.duracion_maxima > 365:
                raise ValidationError('La politica no puede durar mas de un año.')

    #Validacion 4

    @api.constrains('antelacion_cancelacion','duracion_maxima')
    def _check_dias_antelacion_duracion(self):
        for record in self:
            if record.antelacion_cancelacion > record.duracion_maxima:
                raise ValidationError('La antelacion de cancelacion no puede ser mayor que la duracion maxima de la politica.')

    #Validacion 5

    @api.constrains('dias_antelacion')
    def _check_dias_antelacion(self):
        for record in self:
            if record.dias_antelacion > 365:
                raise ValidationError('La politica no puede tener mas de 365 dias de antelacion.')

    #Regla Negocio 1

    @api.depends('reserva_ids')
    def _compute_numeroReservas(self):
        for record in self:
            record.numeroReservas = len(record.reserva_ids)

    #Regla Negocio 2

    @api.model
    def cambiar_duracion_maxima(self, politica_id, nueva_duracion):
        politica = self.browse(politica_id)
        if not politica.exists():
            raise ValidationError('La politica de reserva no existe.')
        
        politica.write({'duracion_maxima': nueva_duracion})

    #Regla Negocio 3

    @api.model
    def cambiar_dias_antelacion(self, politica_id, nuevos_dias):
        politica = self.browse(politica_id)
        if not politica.exists():
            raise ValidationError('La politica de reserva no existe.')
        
        politica.write({'dias_antelacion': nuevos_dias})

    #Regla Negocio 4

    @api.model
    def cambiar_antelacion_cancelacion(self, politica_id, nueva_antelacion):
        politica = self.browse(politica_id)
        if not politica.exists():
            raise ValidationError('La politica de reserva no existe.')
        
        politica.write({'antelacion_cancelacion': nueva_antelacion})

    #Regla Negocio 5

    @api.model
    def eliminar_politica(self, politica_id):
        politica = self.browse(politica_id)
        if not politica.exists():
            raise ValidationError('La politica no existe.')

        if politica.reserva_ids:
            raise ValidationError('La politica tiene reservas asociadas.')
        politica.unlink()