# Copyright 2021 Tecnativa - Sergio Teruel
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import api, fields, models


class SecondaryUnitFake(models.Model):
    _name = "secondary.unit.fake"
    _inherit = "product.secondary.unit.mixin"
    _description = "Secondary unit fake model for tests"
    _secondary_unit_fields = {
        "qty_field": "product_uom_qty",
        "uom_field": "product_uom_id",
    }

    name = fields.Char()
    product_id = fields.Many2one("product.product", "Product", readonly=True)
    product_uom_qty = fields.Float(
        store=True, readonly=False, compute="_compute_product_uom_qty", precompute=True
    )
    product_uom_id = fields.Many2one("uom.uom", string="Product Unit of Measure")

    @api.depends("secondary_uom_qty", "secondary_uom_id")
    def _compute_product_uom_qty(self):
        self._compute_helper_target_field_qty()

    @api.onchange("product_uom_id")
    def _onchange_product_uom(self):
        self._onchange_helper_product_uom_for_secondary()


class SecondaryUnitFakeDiscount(models.Model):
    """Like a sale order line: the unit comes from the product through a
    precomputed compute that calls the helper, and a discount computed from the
    quantity is reset by its compute unless given."""

    _name = "secondary.unit.fake.discount"
    _inherit = "product.secondary.unit.mixin"
    _description = "Secondary unit fake model with a discount for tests"
    _secondary_unit_fields = {
        "qty_field": "product_uom_qty",
        "uom_field": "product_uom_id",
    }

    product_id = fields.Many2one("product.product", "Product")
    product_uom_id = fields.Many2one(
        "uom.uom",
        compute="_compute_product_uom_id",
        store=True,
        readonly=False,
        precompute=True,
    )
    product_uom_qty = fields.Float(
        store=True, readonly=False, compute="_compute_product_uom_qty", precompute=True
    )
    discount = fields.Float(
        compute="_compute_discount", store=True, readonly=False, precompute=True
    )
    amount = fields.Float(compute="_compute_amount", store=True, precompute=True)

    @api.depends("product_id")
    def _compute_product_uom_id(self):
        for rec in self:
            rec.product_uom_id = rec.product_id.uom_id
            rec._onchange_helper_product_uom_for_secondary()

    @api.depends("secondary_uom_qty", "secondary_uom_id")
    def _compute_product_uom_qty(self):
        self._compute_helper_target_field_qty()

    @api.depends("product_id", "product_uom_id", "product_uom_qty")
    def _compute_discount(self):
        # as a sale order line with a pricelist and no discount rule
        self.discount = 0.0

    @api.depends("product_uom_qty", "discount")
    def _compute_amount(self):
        for rec in self:
            rec.amount = rec.product_uom_qty * 10.0 * (1 - rec.discount / 100)
