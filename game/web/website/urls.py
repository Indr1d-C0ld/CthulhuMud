"""
This reroutes from an URL to a python view-function/class.

The main web/urls.py includes these routes for all urls (the root of the url)
so it can reroute to all website pages.

"""

from django.urls import path

from evennia.web.website.urls import urlpatterns as evennia_website_urlpatterns

from web.lingua_web import cambia_lingua
from web.website.views.bilingue import (
    AiutoDettaglioView,
    AiutoIndiceView,
    CanaleDettaglioView,
    RegistrazioneView,
)
from web.website.views.osservatore import OsservatoreView

# add patterns here
#
# Le due lingue (web/lingua_web.py): il selettore Italiano/English, e due
# viste di Evennia sostituite da sottoclassi bilingui sugli STESSI
# indirizzi e con gli STESSI nomi (vince la prima rotta che corrisponde,
# cioe' questa; reverse() da' lo stesso indirizzo in tutti e due i casi).
urlpatterns = [
    path("lingua/<str:codice>/", cambia_lingua, name="cambia-lingua"),
    path("auth/register", RegistrazioneView.as_view(), name="register"),
    # Audit del 15 dicembre 2026 (DOC-17): l'indice con le categorie unite
    path("help/", AiutoIndiceView.as_view(), name="help"),
    path(
        "help/<str:category>/<str:topic>/",
        AiutoDettaglioView.as_view(),
        name="help-entry-detail",
    ),
    # Audit del 15 dicembre 2026 (DOC-21): un canale non accessibile dava 500
    path("channels/<str:slug>/", CanaleDettaglioView.as_view(), name="channel-detail"),
    # Il giornale del gioco, pubblico (23 dicembre 2026)
    path("osservatore/", OsservatoreView.as_view(), name="osservatore"),
    path("osservatore/<slug:data>/", OsservatoreView.as_view(), name="osservatore-numero"),
]

# read by Django
urlpatterns = urlpatterns + evennia_website_urlpatterns
