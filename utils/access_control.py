
from utils.database import (
    register_student,
    submit_payment,
    has_approved_payment,
    get_pending_payments,
    review_payment,
)


def student_has_access(mobile):
    """Check whether the student has lifetime MCQ access."""
    return has_approved_payment(mobile)


def create_student(mobile):
    register_student(mobile)


def send_payment_request(mobile, utr):
    submit_payment(mobile, utr)


def get_author_payment_requests():
    return get_pending_payments()


def approve_student_payment(payment_id):
    return review_payment(payment_id, approve=True)


def reject_student_payment(payment_id):
    return review_payment(payment_id, approve=False)
