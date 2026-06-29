from django import forms
from dsfr.forms import DsfrBaseForm

from core.tests.backends.constants import TestChoices
from core.widgets import TreeselectCheckbox, TreeselectRadio


class TestForm(DsfrBaseForm):
    animal_radio = forms.ChoiceField(
        required=False, choices=TestChoices, widget=TreeselectRadio(choices=TestChoices.treeselect_choices)
    )

    animal_checkbox = forms.ChoiceField(
        required=False, choices=TestChoices, widget=TreeselectCheckbox(choices=TestChoices.treeselect_choices)
    )
