from django.urls import path
from . import views, crawling

urlpatterns = [
    path('crawler_k', crawling.crawler_k, name='crawler_k'),
    path('crawler_itx', crawling.crawler_itx, name='crawler_itx'),
    path('timeTable', crawling.timeTable, name='timeTable'),
    path('match-request/', views.match_request_view, name='match_request'),
]
