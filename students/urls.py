from django.urls import path

from config.config.urls import urlpatterns
from . import views
urlpatterns =[path('',views.student_list, name='student_list'),
              path('create/',views.student_create, name='student_create'),
              path('update/<int:id>/',views.student_update,name='student_update'),
              path('delete/<int:id>/',views.student_delete,name='student_delete'),
              path('profile/', views.profile, name='profile'),
              path('activate/<uidb64>/<token>/',views.activate,name='activate')
              ]