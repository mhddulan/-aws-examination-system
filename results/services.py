
from decimal import Decimal
from django.db import transaction

from examinations.models import ExamAttempt, ExamAnswer
from .models import Result


@transaction.atomic

def calculate_result(attempt_id):

    attempt = ExamAttempt.objects.select_for_update().get(
        id=attempt_id
    )

    if attempt.status != 'SUBMITTED':
        raise ValueError("Examination has not been submitted.")

    exam = attempt.examination
    questions = exam.questions.all()

    answers = {
        answer.question_id: answer.selected_option
        for answer in ExamAnswer.objects.filter(attempt=attempt)
    }

    total_questions = questions.count()
    attempted_questions = 0
    correct_answers = 0
    incorrect_answers = 0
    unanswered_questions = 0

    total_marks = Decimal('0.00')
    obtained_marks = Decimal('0.00')

    for question in questions:

        marks = Decimal(str(question.marks))
        negative_marks = Decimal(str(question.negative_marks))

        total_marks += marks

        selected_option = answers.get(question.id)

        if not selected_option:
            unanswered_questions += 1
            continue

        attempted_questions += 1

        if selected_option == question.correct_option:
            correct_answers += 1
            obtained_marks += marks

        else:
            incorrect_answers += 1
            obtained_marks -= negative_marks

    # Prevent negative marks
    obtained_marks = max(
        Decimal('0.00'),
        obtained_marks
    )

    # Calculate percentage
    if total_marks > 0:
        percentage = (
            obtained_marks / total_marks
        ) * Decimal('100')
    else:
        percentage = Decimal('0.00')

    percentage = percentage.quantize(Decimal('0.01'))

    # Get existing passing percentage or use default 40%
    existing_result = Result.objects.filter(
        attempt=attempt
    ).first()

    passing_percentage = (
        existing_result.passing_percentage
        if existing_result
        else Decimal('40.00')
    )

    result_status = (
        'PASS'
        if percentage >= passing_percentage
        else 'FAIL'
    )

    # Save result
    result, created = Result.objects.update_or_create(
        attempt=attempt,
        defaults={
            'total_questions': total_questions,
            'attempted_questions': attempted_questions,
            'correct_answers': correct_answers,
            'incorrect_answers': incorrect_answers,
            'unanswered_questions': unanswered_questions,
            'total_marks': total_marks,
            'obtained_marks': obtained_marks,
            'percentage': percentage,
            'status': result_status,
        }
    )

    # Update ExamAttempt score
    attempt.score = obtained_marks
    attempt.save(update_fields=['score'])

    return result