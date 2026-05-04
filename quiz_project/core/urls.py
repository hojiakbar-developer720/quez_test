from django.contrib import admin
from django.urls import path
from quiz import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('manage/add-category/', views.add_category_view, name='add_category'),
    path('manage/edit-category/<int:category_id>/', views.edit_category_view, name='edit_category'),
    path('manage/add-question/', views.add_question_view, name='add_question'),
    path('my-results/', views.my_results_view, name='my_results'),
    path('game/<int:category_id>/', views.game_view, name='game'),
    path('question/<int:session_id>/', views.question_view, name='question'),
    path('result/<int:session_id>/', views.result_view, name='result'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
]