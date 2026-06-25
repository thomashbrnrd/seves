from enum import auto
from unittest.mock import ANY

from django.db.models import TextChoices

from core.mixins import GroupedChoicesMixin
from core.widgets import TreeselectGroup, TreeselectItem


class TestChoices(GroupedChoicesMixin, TextChoices):
    AKITA_AMERICAIN = auto(), "Chiens > Akita > Akita américain"
    AKITA_AMERIICAIN = auto(), "Chiens > Akita > Akita inu"
    AKITA = auto(), "Chiens > Akita"
    BERGER_ALLEMAND = auto(), "Chiens > Berger > Berger allemand"
    BERGER_AUSTRALIEN = auto(), "Chiens > Berger > Berger australien"
    BERGER_AUSTRALIEN_MINI = auto(), "Chiens > Berger > Berger australien > Berger australien miniature"
    BERGER_SUISSE = auto(), "Chiens > Berger > Berger suisse"
    SIAMOIS = auto(), "Chats > Poils courts > Siamois"
    BRITISH_SHORTHAIR = auto(), "Chats > Poils courts > British shorthair"
    ANGORA = auto(), "Chats > Poils longs > Angora"
    MAIN_COON = auto(), "Chats > Poils longs > Maine coon"
    EUROPEEN = auto(), "Chats > Poils courts > Européen"
    ECAILLE_DE_TORTUE = auto(), "Chats > Poils courts > Européen > Écaille de tortue"


def test_treeselect_groups():
    assert TestChoices.treeselect_groups == [
        TreeselectGroup(
            value=ANY,
            label="Chiens",
            choices=[
                TreeselectGroup(
                    value="AKITA",
                    label="Akita",
                    choices=[
                        TreeselectItem(
                            value="AKITA_AMERICAIN",
                            label="Akita américain",
                            categorised_label="Chiens > Akita > Akita américain",
                            html_name_prefix=None,
                        ),
                        TreeselectItem(
                            value="AKITA_AMERIICAIN",
                            label="Akita inu",
                            categorised_label="Chiens > Akita > Akita inu",
                            html_name_prefix=None,
                        ),
                    ],
                    categorised_label="Chiens > Akita",
                    can_expand=True,
                ),
                TreeselectGroup(
                    value=ANY,
                    label="Berger",
                    choices=[
                        TreeselectItem(
                            value="BERGER_ALLEMAND",
                            label="Berger allemand",
                            categorised_label="Chiens > Berger > Berger allemand",
                            html_name_prefix=None,
                        ),
                        TreeselectGroup(
                            value="BERGER_AUSTRALIEN",
                            label="Berger australien",
                            choices=[
                                TreeselectItem(
                                    value="BERGER_AUSTRALIEN_MINI",
                                    label="Berger australien miniature",
                                    categorised_label="Chiens > Berger > Berger australien > Berger australien miniature",
                                    html_name_prefix=None,
                                ),
                            ],
                            categorised_label="Chiens > Berger > Berger australien",
                            can_expand=True,
                        ),
                        TreeselectItem(
                            value="BERGER_SUISSE",
                            label="Berger suisse",
                            categorised_label="Chiens > Berger > Berger suisse",
                            html_name_prefix=None,
                        ),
                    ],
                    categorised_label=None,
                    can_expand=True,
                ),
            ],
            categorised_label=None,
            can_expand=True,
        ),
        TreeselectGroup(
            value=ANY,
            label="Chats",
            choices=[
                TreeselectGroup(
                    value=ANY,
                    label="Poils courts",
                    choices=[
                        TreeselectItem(
                            value="SIAMOIS",
                            label="Siamois",
                            categorised_label="Chats > Poils courts > Siamois",
                            html_name_prefix=None,
                        ),
                        TreeselectItem(
                            value="BRITISH_SHORTHAIR",
                            label="British shorthair",
                            categorised_label="Chats > Poils courts > British shorthair",
                            html_name_prefix=None,
                        ),
                        TreeselectGroup(
                            value="EUROPEEN",
                            label="Européen",
                            choices=[
                                TreeselectItem(
                                    value="ECAILLE_DE_TORTUE",
                                    label="Écaille de tortue",
                                    categorised_label="Chats > Poils courts > Européen > Écaille de tortue",
                                    html_name_prefix=None,
                                ),
                            ],
                            categorised_label="Chats > Poils courts > Européen",
                            can_expand=True,
                        ),
                    ],
                    categorised_label=None,
                    can_expand=True,
                ),
                TreeselectGroup(
                    value=ANY,
                    label="Poils longs",
                    choices=[
                        TreeselectItem(
                            value="ANGORA",
                            label="Angora",
                            categorised_label="Chats > Poils longs > Angora",
                            html_name_prefix=None,
                        ),
                        TreeselectItem(
                            value="MAIN_COON",
                            label="Maine coon",
                            categorised_label="Chats > Poils longs > Maine coon",
                            html_name_prefix=None,
                        ),
                    ],
                    categorised_label=None,
                    can_expand=True,
                ),
            ],
            categorised_label=None,
            can_expand=True,
        ),
    ]
