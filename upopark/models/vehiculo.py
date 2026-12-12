from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re

class Vehiculo(models.Model):
    _name = 'upopark.vehiculo'
    _description = 'Vehiculo'

    name = fields.Char(string='Matricula', required=True)
    pais_matricula = fields.Char(string='País Matricula', required=True)
    numero_puertas = fields.Integer(string='Número de Puertas')
    tiene_remolque = fields.Boolean(string='Tiene Remolque')

    color_vehiculo_id = fields.Many2one('upopark.color_vehiculo', string='Color')
    tipo_vehiculo_id = fields.Many2one('upopark.tipo_vehiculo', string='Tipo de Vehículo', required=True)
    modelo_vehiculo_id = fields.Many2one('upopark.modelo_vehiculo', string='Modelo')
    etiqueta_ambiental_id = fields.Many2one('upopark.etiqueta_ambiental', string='Etiqueta Ambiental')
    tipo_combustible_id = fields.Many2one('upopark.tipo_combustible', string='Tipo de Combustible', required=True)
    contacto_id = fields.Many2one('upopark.contacto', string='Contacto', required=True)
    marca_vehiculo_id = fields.Many2one('upopark.marca_vehiculo', string='Marca')

    conector_ids = fields.Many2many('upopark.conector', string='Conectores Compatibles')

    restriccion_ids = fields.One2many('upopark.restriccion_acceso', 'vehiculo_id', string='Historial de Restricciones')
    reserva_ids = fields.One2many('upopark.reserva', 'vehiculo_id', string='Historial de Reservas')
    infraccion_ids = fields.One2many('upopark.infraccion', 'vehiculo_id', string='Historial de Infracciones')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'La matrícula del vehículo ya está registrada.')]

    nReservas = fields.Integer(string='Numero Reservas', compute='_numeroReservas', store=True)
    nInfracciones = fields.Integer(string='Numero Infracciones', compute='_numeroInfracciones', store=True)

    #Validacion 1

    @api.constrains('name')
    def _check_formato_matricula(self):
        for record in self:
            if record.name and not re.match(r'^[A-Z0-9]{4,10}$', record.name):
                raise ValidationError('El formato de la matricula es incorrecto.')

    #Validacion 2

    @api.constrains('numero_puertas')
    def _check_rango_puertas(self):
        for record in self:
            if record.numero_puertas and not 0 <= record.numero_puertas <= 5:
                raise ValidationError('El vehiculo no puede tener menos de 0 ni mas de 5 puertas.')

    #Validacion 3

    @api.constrains('tipo_combustible_id', 'conector_ids')
    def _check_combustible_conectores(self):
        for record in self:
            if record.tipo_combustible_id and record.conector_ids:
                if record.tipo_combustible_id.name.lower() != 'electrico':
                    raise ValidationError('Solo los vehiculos electricos pueden tener conectores asignados.')

    #Validacion 4

    @api.constrains('pais_matricula')
    def _check_pais_matricula(self):
        for record in self:
            if record.pais_matricula and re.match(r'^[A-Z]{1,3}$', record.pais_matricula) == None:
                raise ValidationError('El pais de la matricula debe ser un codigo de una a tres letras mayusculas.')

    #Validacion 5

    @api.constrains('contacto_id', 'reserva_ids')
    def _check_contacto_reserva(self):
        for record in self:
            for reserva in record.reserva_ids:
                if reserva.contacto_id.id != record.contacto_id.id:
                    raise ValidationError('El contacto del vehiculo debe coincidir con el contacto de todas sus reservas.')

    @api.constrains('tipo_vehiculo_id')
    def _check_tipo_descripcion(self):
        for rec in self:
            if rec.tipo_vehiculo_id and not rec.tipo_vehiculo_id.descripcion:
                raise ValidationError(
                    'El tipo de vehículo debe tener descripción antes de asociarle vehículos.')

    #Regla Negocio 1

    @api.depends('reserva_ids')
    def _numeroReservas(self):
        for record in self:
            record.nReservas = len(record.reserva_ids)

    #Regla Negocio 2

    @api.depends('infraccion_ids')
    def _numeroInfracciones(self):
        for record in self:
            record.nInfracciones = len(record.infraccion_ids)

    #Regla Negocio 3

    @api.model
    def cambiar_contacto_vehiculo(self, vehiculo_id, nuevo_contacto_id):
        vehiculo = self.browse(vehiculo_id)
        if not vehiculo.exists():
            raise ValidationError('El vehiculo no existe.')
        
        for reserva in vehiculo.reserva_ids:
            reserva.write({'contacto_id': nuevo_contacto_id})

        vehiculo.write({'contacto_id': nuevo_contacto_id})

        

    #Regla Negocio 4

    @api.model
    def cambiar_color_vehiculo(self, vehiculo_id, nuevo_color_id):
        vehiculo = self.browse(vehiculo_id)
        if not vehiculo.exists():
            raise ValidationError('El vehiculo no existe.')

        vehiculo.write({'color_vehiculo_id': nuevo_color_id})

    #Regla Negocio 5

    @api.model
    def vincular_conector(self, vehiculo, conector):
        if conector:
            vehiculo.write({'conector_ids': [(6, 0, (vehiculo.conector_ids | conector).ids)]})

    #Informe

    def action_print_vehiculo(self):
            self.ensure_one()
            report = self.env.ref('upopark.action_upopark_vehiculo_report', raise_if_not_found=False)
            if not report:
                report = self.env['ir.actions.report'].search(
                    [('report_name','=','upopark.upopark_vehiculo_template')], limit=1
                )
            
            if not report:
                from odoo.exceptions import UserError
                raise UserError(
                    "No se encontró la accion del informe 'upopark.action_upopark_vehiculo_report' "
                    "ni un reporte con report_name='upopark.upopark_vehiculo_template'."
                )
            
            return report.report_action(self)