"""
This reroutes from an URL to a python view-function/class.

The main web/urls.py includes these routes for all urls starting with `webclient/`
(the `webclient/` part should not be included again here).

"""

from django.urls import path

from evennia.web.webclient.urls import urlpatterns as evennia_webclient_urlpatterns

from web.webclient.views import webclient

# add patterns here
#
# Il client nella lingua del sito (web/webclient/views.py): stesso
# indirizzo della vista di Evennia, che resta dietro. Il nome e' diverso
# apposta: "index" qui, senza namespace, si confonderebbe con la homepage
# (i collegamenti usano 'webclient:index', che da' lo stesso indirizzo).
urlpatterns = [
    path("", webclient, name="webclient-bilingue"),
]

# read by Django
urlpatterns = urlpatterns + evennia_webclient_urlpatterns
