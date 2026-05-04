from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
import random
from .models import Category, Question, GameSession, LeaderboardEntry

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'quiz/login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if password != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        else:
            user = User.objects.create_user(username=username, password=password)
            LeaderboardEntry.objects.create(user=user)
            login(request, user)
            return redirect('home')
    return render(request, 'quiz/register.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def home_view(request):
    categories = Category.objects.all()
    entry, _ = LeaderboardEntry.objects.get_or_create(user=request.user)
    is_admin = request.user.is_superuser
    return render(request, 'quiz/home.html', {
        'categories': categories,
        'entry': entry,
        'is_admin': is_admin
    })

@login_required
def game_view(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    session = GameSession.objects.create(
        user=request.user,
        category=category,
        current_level=100,
        current_points=0
    )
    return redirect('question', session_id=session.id)

@login_required
def question_view(request, session_id):
    session = get_object_or_404(GameSession, id=session_id, user=request.user)

    if session.is_completed or session.is_failed:
        return redirect('result', session_id=session.id)

    level = session.current_level
    questions = Question.objects.filter(category=session.category, points=level)
    if not questions.exists():
        session.is_completed = True
        session.finished_at = timezone.now()
        session.save()
        _update_leaderboard(request.user, session.current_points, won=True)
        return redirect('result', session_id=session.id)

    question = random.choice(list(questions))
    answers = [
        ('A', question.answer_a),
        ('B', question.answer_b),
        ('C', question.answer_c),
        ('D', question.answer_d),
    ]

    if request.method == 'POST':
        chosen = request.POST.get('answer')
        if chosen == question.correct_answer:
            session.current_points += level
            if level < 500:
                session.current_level = level + 100
                session.save()
                messages.success(request, f'✅ Correct! +{level} points!')
                return redirect('question', session_id=session.id)
            else:
                session.is_completed = True
                session.finished_at = timezone.now()
                session.save()
                _update_leaderboard(request.user, session.current_points, won=True)
                return redirect('result', session_id=session.id)
        else:
            session.is_failed = True
            session.finished_at = timezone.now()
            session.save()
            _update_leaderboard(request.user, session.current_points, won=False)
            correct_text = dict([
                ('A', question.answer_a),
                ('B', question.answer_b),
                ('C', question.answer_c),
                ('D', question.answer_d)
            ])[question.correct_answer]
            return render(request, 'quiz/question.html', {
                'session': session,
                'question': question,
                'answers': answers,
                'chosen': chosen,
                'correct': question.correct_answer,
                'correct_text': correct_text,
                'failed': True,
                'level': level,
                'levels': [100, 200, 300, 400, 500],
            })

    return render(request, 'quiz/question.html', {
        'session': session,
        'question': question,
        'answers': answers,
        'level': level,
        'levels': [100, 200, 300, 400, 500],
        'failed': False,
    })

def _update_leaderboard(user, points, won):
    entry, _ = LeaderboardEntry.objects.get_or_create(user=user)
    entry.total_score += points
    entry.games_played += 1
    if won:
        entry.games_won += 1
    entry.save()

@login_required
def result_view(request, session_id):
    session = get_object_or_404(GameSession, id=session_id, user=request.user)
    entry = LeaderboardEntry.objects.get(user=request.user)
    return render(request, 'quiz/result.html', {'session': session, 'entry': entry})

@login_required
def edit_category_view(request, category_id):
    """Allow admins to edit categories"""
    if not request.user.is_superuser:
        messages.error(request, 'Only admins can access this page.')
        return redirect('home')
    
    category = get_object_or_404(Category, id=category_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        icon = request.POST.get('icon')
        color = request.POST.get('color')
        
        try:
            # Tekshir kategoriya nomi boshqa kategoriya tomon yo'qligini
            if Category.objects.filter(name=name).exclude(id=category_id).exists():
                messages.error(request, '❌ Bu nom bilan boshqa kategoriya allaqachon mavjud!')
            else:
                category.name = name
                category.icon = icon
                category.color = color
                category.save()
                messages.success(request, f'✅ "{name}" kategoriyasi muvaffaqiyatli o\'zgartirildi!')
                return redirect('add_category')
        except Exception as e:
            messages.error(request, f'❌ Xatolik: {str(e)}')
    
    categories = Category.objects.all()
    
    return render(request, 'quiz/edit_category.html', {
        'category': category,
        'emoji_list': ['🎬', '🎵', '🐾', '🎮', '🌍', '⚽', '📚', '🍕', '🚗', '💻', '🎨', '🎭'],
        'categories': categories
    })

@login_required
def add_category_view(request):
    """Allow admins to add new categories"""
    if not request.user.is_superuser:
        messages.error(request, 'Only admins can access this page.')
        return redirect('home')
    
    categories = Category.objects.all()
    
    if request.method == 'POST':
        name = request.POST.get('name')
        icon = request.POST.get('icon')
        color = request.POST.get('color')
        
        try:
            if Category.objects.filter(name=name).exists():
                messages.error(request, '❌ Bu kategoriya allaqachon mavjud!')
            else:
                Category.objects.create(
                    name=name,
                    icon=icon,
                    color=color
                )
                messages.success(request, f'✅ "{name}" kategoriyasi muvaffaqiyatli qo\'shildi!')
                return redirect('add_category')
        except Exception as e:
            messages.error(request, f'❌ Xatolik: {str(e)}')
    
    return render(request, 'quiz/add_category.html', {
        'emoji_list': ['🎬', '🎵', '🐾', '🎮', '🌍', '⚽', '📚', '🍕', '🚗', '💻', '🎨', '🎭'],
        'categories': categories
    })

@login_required
def add_question_view(request):
    """Allow admins to add new questions"""
    if not request.user.is_superuser:
        messages.error(request, 'Only admins can access this page.')
        return redirect('home')
    
    categories = Category.objects.all()
    
    if request.method == 'POST':
        category_id = request.POST.get('category')
        text = request.POST.get('text')
        points = request.POST.get('points')
        answer_a = request.POST.get('answer_a')
        answer_b = request.POST.get('answer_b')
        answer_c = request.POST.get('answer_c')
        answer_d = request.POST.get('answer_d')
        correct_answer = request.POST.get('correct_answer')
        
        try:
            category = Category.objects.get(id=category_id)
            Question.objects.create(
                category=category,
                text=text,
                points=int(points),
                answer_a=answer_a,
                answer_b=answer_b,
                answer_c=answer_c,
                answer_d=answer_d,
                correct_answer=correct_answer
            )
            messages.success(request, '✅ Savol muvaffaqiyatli qo\'shildi!')
            return redirect('add_question')
        except Exception as e:
            messages.error(request, f'❌ Xatolik: {str(e)}')
    
    return render(request, 'quiz/add_question.html', {
        'categories': categories,
        'points_choices': [100, 200, 300, 400, 500],
        'answers_letters': ['A', 'B', 'C', 'D']
    })

@login_required
def my_results_view(request):
    """Show only the current user's game sessions"""
    sessions = GameSession.objects.filter(user=request.user).order_by('-started_at')
    entry = LeaderboardEntry.objects.get_or_create(user=request.user)[0]
    
    # Calculate win rate
    win_rate = 0
    if entry.games_played > 0:
        win_rate = (entry.games_won / entry.games_played) * 100
    
    return render(request, 'quiz/my_results.html', {
        'sessions': sessions,
        'entry': entry,
        'win_rate': win_rate
    })

@login_required
def leaderboard_view(request):
    entries = LeaderboardEntry.objects.select_related('user').order_by('-total_score')[:20]
    user_entry = LeaderboardEntry.objects.get_or_create(user=request.user)[0]
    user_rank = LeaderboardEntry.objects.filter(total_score__gt=user_entry.total_score).count() + 1
    return render(request, 'quiz/leaderboard.html', {
        'entries': entries,
        'user_entry': user_entry,
        'user_rank': user_rank
    })