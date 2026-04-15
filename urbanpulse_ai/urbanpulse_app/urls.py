from django.urls import path
from . import views

urlpatterns = [
    path('stress/<str:city>/', views.StressScoreView.as_view(), name='stress-score'),
    path('simulate/', views.SimulationView.as_view(), name='simulation'),
    path('anomalies/', views.AnomalyView.as_view(), name='anomalies'),
    path('datasets/', views.DatasetListView.as_view(), name='datasets'),
    path('dataset-summary/', views.DatasetSummaryView.as_view(), name='dataset-summary'),
    path('dataset-fields/', views.DatasetFieldsView.as_view(), name='dataset-fields'),
    path('visualize/', views.VisualizationView.as_view(), name='visualize'),
    path('chat/', views.ChatbotView.as_view(), name='chatbot'),
    path('top-stressed-cities/', views.TopStressedCitiesView.as_view(), name='top-stressed'),
    path('compare/', views.CompareCitiesView.as_view(), name='compare-cities'),
]