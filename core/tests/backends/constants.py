from enum import auto

from django.db.models import TextChoices
from django.utils.functional import classproperty

from core.mixins import GroupedChoicesMixin
from core.widgets import TreeselectGroup


class TestChoices(GroupedChoicesMixin, TextChoices):
    AKITA_AMERICAIN = auto(), "Chiens > Akita > Akita américain"
    AKITA_INU = auto(), "Chiens > Akita > Akita inu"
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

    @classproperty
    def les_plus_courants(cls):
        return cls.BERGER_ALLEMAND, cls.BERGER_AUSTRALIEN, cls.SIAMOIS, cls.EUROPEEN, cls.ECAILLE_DE_TORTUE

    @classproperty
    def treeselect_choices(cls):
        return (
            TreeselectGroup(
                label="Les plus choisis",
                choices=tuple(it.get_treeselect_item(html_name_prefix="shortcut") for it in cls.les_plus_courants),
                can_expand=False,
                categorised_label=None,
            ),
            TreeselectGroup(
                label="Liste complète",
                choices=cls.treeselect_groups,
                can_expand=False,
                categorised_label=None,
            ),
        )
