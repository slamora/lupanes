import csv

from django.contrib import admin
from django.contrib.admin.utils import (
    display_for_field,
    display_for_value,
    label_for_field,
    lookup_field,
)
from django.http import HttpResponse
from django.utils.formats import date_format

from lupanes.models import DeliveryNote, Producer, Product, ProductPrice


@admin.register(DeliveryNote)
class DeliveryNoteAdmin(admin.ModelAdmin):
    list_display = [
        "date_short",
        "customer",
        "product",
        "producer",
        "quantity",
        "unit",
    ]
    list_filter = ["customer", "product__producer"]
    date_hierarchy = "date"
    search_fields = ["customer__username", "product__name", "product__producer__name"]
    ordering = ["date"]
    actions = ["export_as_csv"]

    def date_short(self, obj):
        return date_format(obj.date, format="SHORT_DATE_FORMAT", use_l10n=True)

    date_short.admin_order_field = "date"
    date_short.short_description = "Date"

    def producer(self, obj):
        return obj.product.producer

    producer.short_description = "Producer"

    def unit(self, obj):
        return obj.product.get_unit_display()

    unit.short_description = "Unit"

    @admin.action(description="Export selected delivery notes as CSV")
    def export_as_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="delivery-notes.csv"'
        writer = csv.writer(response)
        empty_value_display = self.get_empty_value_display()
        writer.writerow(
            label_for_field(field_name, self.model, model_admin=self)
            for field_name in self.list_display
        )

        for obj in queryset:
            row = []
            for field_name in self.list_display:
                field, _, value = lookup_field(field_name, obj, self)
                if field is not None:
                    value = display_for_field(value, field, empty_value_display)
                else:
                    value = display_for_value(value, empty_value_display)
                row.append(value)
            writer.writerow(row)

        return response


class ProductPriceInline(admin.TabularInline):
    model = ProductPrice


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "producer", "unit", "is_active"]
    list_filter = ["producer", "is_active"]
    search_fields = ["name", "producer__name"]
    inlines = [ProductPriceInline]
    ordering = ["name"]


admin.site.register(Producer)
