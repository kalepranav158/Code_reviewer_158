"""Domain entity and state transition tests."""

import pytest
from app.core.exceptions import InvalidStateTransitionError
from app.domain.entities import Review
from app.domain.enums import ReviewStatus


def test_review_valid_lifecycle_transitions() -> None:
    review = Review(project_name="sample-project")
    assert review.status == ReviewStatus.CREATED

    review.transition_to(ReviewStatus.UPLOADING)
    assert review.status == ReviewStatus.UPLOADING

    review.transition_to(ReviewStatus.QUEUED)
    assert review.status == ReviewStatus.QUEUED

    review.transition_to(ReviewStatus.RUNNING)
    assert review.status == ReviewStatus.RUNNING
    assert review.started_at is not None

    review.transition_to(ReviewStatus.COMPLETED)
    assert review.status == ReviewStatus.COMPLETED
    assert review.completed_at is not None


def test_review_invalid_transition_raises() -> None:
    review = Review(project_name="sample-project")
    with pytest.raises(InvalidStateTransitionError):
        review.transition_to(ReviewStatus.COMPLETED)


def test_review_failed_can_retry() -> None:
    review = Review(project_name="sample-project")
    review.transition_to(ReviewStatus.QUEUED)
    review.transition_to(ReviewStatus.RUNNING)
    review.transition_to(ReviewStatus.FAILED)
    review.transition_to(ReviewStatus.QUEUED)
    assert review.status == ReviewStatus.QUEUED
