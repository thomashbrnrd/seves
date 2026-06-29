from django.views.generic import TemplateView

from core.mixins import MediaDefiningMixin
from core.tests.backends.forms import TestForm


class TestTreeselect(MediaDefiningMixin, TemplateView):
    template_name = "test/test-treeselect.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(form=TestForm(), **kwargs)
