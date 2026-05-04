from django.contrib import admin
from .models import Category, Question, GameSession, LeaderboardEntry

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'color']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['category', 'points', 'text', 'correct_answer']
    list_filter = ['category', 'points']

@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'category', 'current_points', 'is_completed', 'is_failed']

@admin.register(LeaderboardEntry)
class LeaderboardAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_score', 'games_played', 'games_won']