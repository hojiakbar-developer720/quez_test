from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='🎯')
    color = models.CharField(max_length=20, default='#6366f1')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"

class Question(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    points = models.IntegerField(choices=[(100,'100'),(200,'200'),(300,'300'),(400,'400'),(500,'500')])
    answer_a = models.CharField(max_length=300)
    answer_b = models.CharField(max_length=300)
    answer_c = models.CharField(max_length=300)
    answer_d = models.CharField(max_length=300)
    correct_answer = models.CharField(max_length=1, choices=[('A','A'),('B','B'),('C','C'),('D','D')])

    def __str__(self):
        return f"[{self.category.name} - {self.points}pts] {self.text[:50]}"

class GameSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    current_points = models.IntegerField(default=0)
    current_level = models.IntegerField(default=100)
    is_completed = models.BooleanField(default=False)
    is_failed = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.category.name} - {self.current_points}pts"

class LeaderboardEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    total_score = models.IntegerField(default=0)
    games_played = models.IntegerField(default=0)
    games_won = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-total_score']

    def __str__(self):
        return f"{self.user.username} - {self.total_score}pts"