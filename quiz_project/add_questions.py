#!/usr/bin/env python
import os
import django

# Django settings-ni sozlash
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from quiz.models import Category, Question

# Kategoriya yaratish
try:
    category = Category.objects.create(
        name="Football Players",
        icon="⚽",
        color="#3b82f6"
    )
    print(f"✅ Kategoriya yaratildi: {category.name}")
except Exception as e:
    print(f"❌ Kategoriya yaratishda xatolik: {e}")
    category = Category.objects.get(name="Football Players")
    print(f"✅ Kategoriya allaqachon mavjud")

# Savollar yaratish
questions_data = [
    {
        'text': "Qaysi futbolchi eng ko'p Ballon d'Or mukofotini olgan?",
        'points': 100,
        'answer_a': 'Cristiano Ronaldo',
        'answer_b': 'Lionel Messi',
        'answer_c': 'Pele',
        'answer_d': 'Diego Maradona',
        'correct_answer': 'B'
    },
    {
        'text': 'Cristiano Ronaldo qaysi davlatda tug\'ilgan?',
        'points': 100,
        'answer_a': 'Ispaniya',
        'answer_b': 'Braziliya',
        'answer_c': 'Portugaliya',
        'answer_d': 'Argentina',
        'correct_answer': 'C'
    },
    {
        'text': 'Pele qaysi jamoa bilan eng ko\'p golni urgan?',
        'points': 200,
        'answer_a': 'AC Milan',
        'answer_b': 'Santos',
        'answer_c': 'Real Madrid',
        'answer_d': 'Barcelona',
        'correct_answer': 'B'
    },
    {
        'text': 'Zinedine Zidane qaysi davlatning futbolchisi edi?',
        'points': 200,
        'answer_a': 'Braziliya',
        'answer_b': 'Italiya',
        'answer_c': 'Frantsiya',
        'answer_d': 'Islandiya',
        'correct_answer': 'C'
    },
    {
        'text': 'Diego Maradona qaysi davlatning futbolchisi edi?',
        'points': 300,
        'answer_a': 'Braziliya',
        'answer_b': 'Argentina',
        'answer_c': 'Urugvay',
        'answer_d': 'Xile',
        'correct_answer': 'B'
    },
]

created_count = 0
for q_data in questions_data:
    try:
        question = Question.objects.create(
            category=category,
            text=q_data['text'],
            points=q_data['points'],
            answer_a=q_data['answer_a'],
            answer_b=q_data['answer_b'],
            answer_c=q_data['answer_c'],
            answer_d=q_data['answer_d'],
            correct_answer=q_data['correct_answer']
        )
        created_count += 1
        print(f"✅ Savol qo'shildi: {q_data['text'][:50]}...")
    except Exception as e:
        print(f"❌ Savolda xatolik: {e}")

print(f"\n🎉 Jami {created_count}ta Football Players savoli qo'shildi!")
print(f"📊 Football Players kategoriyasida {Question.objects.filter(category=category).count()}ta savol bor")
