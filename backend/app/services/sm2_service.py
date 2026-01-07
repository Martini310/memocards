"""
SM-2 Spaced Repetition Algorithm Service

This is a pure, isolated implementation of the SM-2 algorithm.
No database logic - only algorithm calculations.
"""
from datetime import date, timedelta
from typing import Dict, Any
from enum import IntEnum

from ..core.config import settings


class ReviewGrade(IntEnum):
    """SM-2 quality grades (0-5)"""
    COMPLETE_BLACKOUT = 0  # Complete failure
    INCORRECT_REMEMBERED = 1  # Incorrect but remembered after seeing
    INCORRECT_EASY_RECALL = 2  # Incorrect but easy to recall
    CORRECT_DIFFICULT = 3  # Correct with serious difficulty
    CORRECT_HESITATION = 4  # Correct with some hesitation
    PERFECT = 5  # Perfect response


class SM2Service:
    """
    SM-2 Algorithm Implementation
    
    Pure algorithm logic - no database dependencies. The algorithm will respect
    a maximum interval configured in settings to avoid very long next-review dates
    when users repeat a deck many times in one sitting.
    """
    
    @staticmethod
    def calculate(
        repetition_count: int,
        ease_factor: float,
        interval: int,
        grade: int,
    ) -> Dict[str, Any]:
        """
        Calculate new SM-2 values based on review grade.
        
        Args:
            repetition_count: Current repetition count (n)
            ease_factor: Current ease factor (EF)
            interval: Current interval in days (I)
            grade: Review grade (0-5)
        
        Returns:
            Dictionary with updated values:
            - repetition_count: Updated n
            - ease_factor: Updated EF
            - interval: Updated I in days
            - next_review_at: Next review date
        """
        # Validate grade
        if not 0 <= grade <= 5:
            raise ValueError("Grade must be between 0 and 5")
        
        # Update ease factor (EF)
        # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        new_ef = ease_factor + (0.1 - (5 - grade) * (0.08 + (5 - grade) * 0.02))
        new_ef = max(1.3, new_ef)  # EF should never go below 1.3
        
        # Determine if successful recall (grade >= 3)
        is_successful = grade >= 3
        
        if is_successful:
            # Successful recall
            if repetition_count == 0:
                new_interval = 1
            elif repetition_count == 1:
                new_interval = 6
            else:
                new_interval = round(interval * new_ef)
            
            new_repetition = repetition_count + 1
        else:
            # Failed recall - reset
            new_repetition = 0
            new_interval = 1
        
        # Enforce a maximum interval so repeated immediate reviews can't
        # escalate next-review dates to many months. This cap comes from settings.
        max_interval = getattr(settings, "LEARNING_MAX_INTERVAL_DAYS", 90)
        if new_interval > max_interval:
            new_interval = max_interval

        # Calculate next review date
        next_review_at = date.today() + timedelta(days=new_interval)
        
        return {
            "repetition_count": new_repetition,
            "ease_factor": round(new_ef, 2),
            "interval": new_interval,
            "next_review_at": next_review_at,
        }
    
    @staticmethod
    def get_initial_progress() -> Dict[str, Any]:
        """Get initial progress values for a new card"""
        return {
            "repetition_count": 0,
            "ease_factor": 2.5,
            "interval": 0,
            "next_review_at": date.today(),
        }

