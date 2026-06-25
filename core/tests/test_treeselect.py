from enum import auto

from django import forms
from django.db.models import TextChoices
from django.template import Context, Template
from django.utils.functional import classproperty
from dsfr.forms import DsfrBaseForm
from playwright.sync_api import Page, expect
import pytest

from core.mixins import GroupedChoicesMixin
from core.tests.pages import TreeselectPage
from core.widgets import TreeselectCheckbox, TreeselectGroup, TreeselectRadio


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


class TestForm(DsfrBaseForm):
    animal_radio = forms.ChoiceField(
        required=False, choices=TestChoices, widget=TreeselectRadio(choices=TestChoices.treeselect_choices)
    )

    animal_checkbox = forms.ChoiceField(
        required=False, choices=TestChoices, widget=TreeselectCheckbox(choices=TestChoices.treeselect_choices)
    )


@pytest.fixture
def navigate_to_form(live_server, page: Page):
    def _navigate_to_form(form):
        # language=html
        template = """
            {% extends "core/base.html" %}
            {% load dsfr_tags %}

            {% block content %}
                <div class='fr-container fr-py-4v'>
                    <div class='fr-grid-row fr-grid-row--center'>
                        <div class='fr-col-12 fr-col-sm-6'>
                            {% for field in form %}
                                <div data-testid="{{ field.name }}">
                                    {% dsfr_form_field field %}
                                </div>
                            {% endfor %}
                        </div>
                    </div>
                </div>
            {% endblock %}
        """

        def resolve(route):
            body = Template(template).render(Context({"form": form, "media": form.media}))
            route.fulfill(status=200, body=body, content_type="text/html")

        page.route("**/test-treeselect/", resolve)
        page.goto(f"{live_server.url}/test-treeselect/")

    yield _navigate_to_form
    page.unroute("**/test-treeselect/")


def test_treeselect_all_radio_with_same_value_are_selected(navigate_to_form, page: Page):
    navigate_to_form(TestForm())
    treeselect_animal_radio = TreeselectPage(page, page.get_by_test_id("animal_radio"))

    # First case: select result inside accordion
    treeselect_animal_radio.check_option(*TestChoices.BERGER_ALLEMAND.splitted_label, exact=True)
    options = treeselect_animal_radio.container.get_by_label(
        TestChoices.BERGER_ALLEMAND.uncategorized_label, exact=True
    )
    assert options.count() == 2
    for option in options.all():
        expect(option).to_be_checked()

    # Unselect result
    treeselect_animal_radio.uncheck_by_tag(TestChoices.BERGER_ALLEMAND.uncategorized_label)
    options = treeselect_animal_radio.container.get_by_label(
        TestChoices.BERGER_ALLEMAND.uncategorized_label, exact=True
    )
    assert options.count() == 2
    for option in options.all():
        expect(option).not_to_be_checked()

    # Select by shortcut
    with treeselect_animal_radio.opened_treeselect():
        treeselect_animal_radio.container.locator(
            f"[name^='shortcut'][value='{TestChoices.BERGER_ALLEMAND.value}']"
        ).set_checked(True, force=True)
    options = treeselect_animal_radio.container.get_by_label(
        TestChoices.BERGER_ALLEMAND.uncategorized_label, exact=True
    )
    assert options.count() == 2
    for option in options.all():
        expect(option).to_be_checked()


def test_search(navigate_to_form, page: Page):
    navigate_to_form(TestForm())
    treeselect_animal_radio = TreeselectPage(page, page.get_by_test_id("animal_radio"))

    with treeselect_animal_radio.opened_treeselect():
        expect(treeselect_animal_radio.container.get_by_text("Chats", exact=True)).to_be_visible()
        expect(treeselect_animal_radio.container.get_by_text("Chiens", exact=True)).to_be_visible()
        expect(
            treeselect_animal_radio.container.get_by_text(TestChoices.AKITA.uncategorized_label, exact=True)
        ).not_to_be_visible()

        treeselect_animal_radio.search(TestChoices.AKITA.uncategorized_label)

        search_results = treeselect_animal_radio.container.get_by_text(TestChoices.AKITA.uncategorized_label).all()
        expect(treeselect_animal_radio.container.get_by_text("Chats", exact=True)).not_to_be_visible()
        expect(treeselect_animal_radio.container.get_by_text("Chiens", exact=True)).to_be_visible()

        for it in treeselect_animal_radio.container.get_by_text(TestChoices.BERGER_ALLEMAND.uncategorized_label).all():
            expect(it).not_to_be_visible()

        assert set(it.inner_text() for it in search_results) == {
            "Akita",  # Group input text
            "Ouvrir la catégorie\nAkita",  # Group button text
            "Akita américain",  # Group's first element input text
            "Akita inu",  # Group's second element input text
        }


def test_treeselect_button_label(navigate_to_form, page: Page):
    navigate_to_form(TestForm())
    treeselect_animal_radio = TreeselectPage(page, page.get_by_test_id("animal_checkbox"))

    treeselect_animal_radio.check_option(*TestChoices.BERGER_SUISSE.splitted_label, exact=True)
    assert treeselect_animal_radio.main_button.inner_text() == TestChoices.BERGER_SUISSE.label
    treeselect_animal_radio.check_option(*TestChoices.BERGER_ALLEMAND.splitted_label, exact=True)
    assert treeselect_animal_radio.main_button.inner_text() == "2 éléments"
    treeselect_animal_radio.uncheck_all()
    assert treeselect_animal_radio.main_button.inner_text() == "Choisir dans la liste"


def test_checkbox_options_and_parent_behavior(navigate_to_form, page: Page):
    navigate_to_form(TestForm())
    treeselect_animal_radio = TreeselectPage(page, page.get_by_test_id("animal_checkbox"))

    # Test that checking group's input auto-checks children
    treeselect_animal_radio.check_option(*TestChoices.AKITA.splitted_label, exact=True)

    for it in (TestChoices.AKITA_AMERICAIN, TestChoices.AKITA_INU):
        expect(treeselect_animal_radio.get_option(it)).to_be_checked()

    assert set(it.text_content().strip() for it in treeselect_animal_radio.selected_tags.all()) == {
        TestChoices.AKITA.uncategorized_label,
        TestChoices.AKITA_AMERICAIN.uncategorized_label,
        TestChoices.AKITA_INU.uncategorized_label,
    }

    # Test that unchecking on children unchecks parent without unchecking other children
    treeselect_animal_radio.uncheck_option(*TestChoices.AKITA_INU.splitted_label, exact=True)
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA)).not_to_be_checked()
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA_AMERICAIN)).to_be_checked()

    assert set(it.text_content().strip() for it in treeselect_animal_radio.selected_tags.all()) == {
        TestChoices.AKITA_AMERICAIN.uncategorized_label
    }

    # Test that checking all children auto-checks parent
    for it in (TestChoices.AKITA_AMERICAIN, TestChoices.AKITA_INU):
        treeselect_animal_radio.check_option(*it.splitted_label, exact=True)

    expect(treeselect_animal_radio.get_option(TestChoices.AKITA)).to_be_checked()

    assert set(it.text_content().strip() for it in treeselect_animal_radio.selected_tags.all()) == {
        TestChoices.AKITA.uncategorized_label,
        TestChoices.AKITA_AMERICAIN.uncategorized_label,
        TestChoices.AKITA_INU.uncategorized_label,
    }

    # Test that unchecking group's input auto-unchecks children
    treeselect_animal_radio.uncheck_option(*TestChoices.AKITA.splitted_label, exact=True)

    for it in (TestChoices.AKITA_AMERICAIN, TestChoices.AKITA_INU):
        expect(treeselect_animal_radio.get_option(it)).not_to_be_checked()

    assert treeselect_animal_radio.selected_tags.count() == 0

    # Test that unchecking one child from selected tag auto-unchecks parent
    for it in (TestChoices.AKITA_AMERICAIN, TestChoices.AKITA_INU):
        treeselect_animal_radio.check_option(*it.splitted_label, exact=True)

    expect(treeselect_animal_radio.get_option(TestChoices.AKITA)).to_be_checked()

    assert set(it.text_content().strip() for it in treeselect_animal_radio.selected_tags.all()) == {
        TestChoices.AKITA.uncategorized_label,
        TestChoices.AKITA_AMERICAIN.uncategorized_label,
        TestChoices.AKITA_INU.uncategorized_label,
    }

    treeselect_animal_radio.uncheck_by_tag(TestChoices.AKITA_INU.uncategorized_label)
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA)).not_to_be_checked()
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA_AMERICAIN)).to_be_checked()

    assert set(it.text_content().strip() for it in treeselect_animal_radio.selected_tags.all()) == {
        TestChoices.AKITA_AMERICAIN.uncategorized_label
    }

    # Test that unchecking parent from selected tag auto-unchecks all children
    for it in (TestChoices.AKITA_AMERICAIN, TestChoices.AKITA_INU):
        treeselect_animal_radio.check_option(*it.splitted_label, exact=True)

    expect(treeselect_animal_radio.get_option(TestChoices.AKITA)).to_be_checked()

    assert set(it.text_content().strip() for it in treeselect_animal_radio.selected_tags.all()) == {
        TestChoices.AKITA.uncategorized_label,
        TestChoices.AKITA_AMERICAIN.uncategorized_label,
        TestChoices.AKITA_INU.uncategorized_label,
    }

    treeselect_animal_radio.uncheck_by_tag(TestChoices.AKITA.uncategorized_label)
    for it in (TestChoices.AKITA, TestChoices.AKITA_AMERICAIN, TestChoices.AKITA_INU):
        expect(treeselect_animal_radio.get_option(it)).not_to_be_checked()

    assert treeselect_animal_radio.selected_tags.count() == 0


def test_checking_group_input_opens_group_dropdown(navigate_to_form, page: Page):
    navigate_to_form(TestForm())
    treeselect_animal_radio = TreeselectPage(page, page.get_by_test_id("animal_checkbox"))

    treeselect_animal_radio.open_treeselect()
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA_AMERICAIN)).not_to_be_visible()
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA_INU)).not_to_be_visible()
    treeselect_animal_radio.check_option(*TestChoices.AKITA.splitted_label, close_after=False)
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA_AMERICAIN)).to_be_visible()
    expect(treeselect_animal_radio.get_option(TestChoices.AKITA_INU)).to_be_visible()
